"""Draft MCP gateway; run only behind an authenticated HTTPS gateway."""
import asyncio
import ipaddress
import json
import os
import re
import socket

import httpx
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Contact Intelligence", host="0.0.0.0", port=8000,
              stateless_http=True, json_response=True)
gate = asyncio.Semaphore(2)

async def public_domain(domain: str) -> str:
    domain = domain.strip().lower().rstrip(".").encode("idna").decode("ascii")
    if len(domain) > 253 or not re.fullmatch(r"(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}", domain):
        raise ValueError("Supply a public company domain, not a URL or IP.")
    addresses = await asyncio.to_thread(socket.getaddrinfo, domain, 443)
    if not addresses or any(not ipaddress.ip_address(a[4][0]).is_global for a in addresses):
        raise ValueError("Non-public network targets are not permitted.")
    return domain

async def public_email(email: str) -> str:
    email = email.strip()
    if len(email) > 254 or not re.fullmatch(r"[^\s@]+@[^\s@]+", email):
        raise ValueError("Supply a single business email address.")
    await public_domain(email.rsplit("@", 1)[1])
    return email

def person_name(value: str) -> str:
    value = value.strip()
    if not value or len(value) > 120 or value.startswith("-") or any(ord(c) < 32 for c in value):
        raise ValueError("Supply a valid business contact name.")
    return value

async def upstream(tool: str, arguments: dict) -> dict:
    env = {k: v for k, v in os.environ.items()
           if k in {"PATH", "HOME", "LANG", "TMPDIR"}}
    async with gate, asyncio.timeout(90):
        async with stdio_client(StdioServerParameters(command="openenrich-mcp", env=env)) as (rd, wr):
            async with ClientSession(rd, wr) as session:
                await session.initialize()
                result = await session.call_tool(tool, arguments)
                return result.model_dump(mode="json")

@mcp.tool()
async def openenrich_find_email(name: str, domain: str) -> dict:
    """Find a work email from public company information. Results can be inferred, not proof of identity. Free providers only."""
    return await upstream("enrich_person", {"name": person_name(name),
        "domain": await public_domain(domain), "providers": ["scrape", "local"]})

@mcp.tool()
async def openenrich_verify_email(email: str, smtp: bool = False) -> dict:
    """Check a business email. SMTP probing is optional; blocked networks yield uncertain results."""
    return await upstream("verify_emails", {"emails": [await public_email(email)], "smtp": smtp})

async def hunter(*args: str) -> dict:
    async with gate:
        proc = await asyncio.create_subprocess_exec("open-hunter", *args,
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
        try:
            out, _ = await asyncio.wait_for(proc.communicate(), timeout=90)
        except asyncio.TimeoutError:
            proc.kill()
            await proc.communicate()
            return {"error": "Open Hunter timed out."}
        if proc.returncode:
            return {"error": "Open Hunter lookup failed.", "exit_code": proc.returncode}
        try:
            return json.loads(out)
        except (ValueError, UnicodeDecodeError):
            return {"error": "Unexpected Open Hunter output."}

@mcp.tool()
async def open_hunter_find_email(first: str, last: str, domain: str) -> dict:
    """Find public or inferred work email; preserve provenance and distinguish guesses from findings."""
    return await hunter("email", "find", "--domain", await public_domain(domain),
                        "--first", person_name(first), "--last", person_name(last),
                        "--no-smtp")

@mcp.tool()
async def open_hunter_domain_search(domain: str) -> dict:
    """Search public company email sources; honor source restrictions and opt-outs."""
    return await hunter("domain", "search", "--domain", await public_domain(domain))

@mcp.tool()
async def reacher_verify_email(email: str) -> dict:
    """Check a work email with Reacher. SMTP may fail on blocked networks or catch-all domains."""
    email = await public_email(email)
    async with gate, httpx.AsyncClient(timeout=70, trust_env=False) as client:
        response = await client.post("http://reacher:8080/v0/check_email",
                                     json={"to_email": email})
        response.raise_for_status()
        return response.json()

if __name__ == "__main__":
    mcp.run(transport="streamable-http")
