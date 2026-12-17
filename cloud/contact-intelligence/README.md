# Contact Intelligence — cloud deployment draft

Status: source prepared only. No cloud instance, public endpoint, ChatGPT authorization, or live runtime test has been completed.

The Python MCP gateway exposes five read-only lookup tools that use the actual upstream OpenEnrich MCP process, Open Hunter CLI, and Reacher HTTP API. No Apollo credits, paid provider credentials, outreach, or customer datasets are configured.

## Deployment requirements

- A container hosting environment with Node 20+, Python 3.10+ support via the included Dockerfile, and Docker Compose or equivalent service networking.
- Authenticated HTTPS ingress compatible with ChatGPT's remote MCP authorization. The draft binds host port 8000 to loopback only. Never publish the gateway or Reacher directly without authentication, rate limits and tenant/data-access controls.
- Egress restrictions blocking private, loopback, link-local and metadata destinations, including redirects and DNS rebinding. Input validation in server.py is defense-in-depth, not a replacement for network isolation.
- SMTP TCP 25 availability for Reacher and optional SMTP checks; many hosts block it. Do not evade provider restrictions.
- Before production, pin audited dependency versions and upstream commit/image digests; review AGPL/MIT license obligations and privacy controls. Disable personal data logging, minimize retention and honor opt-outs.

## Verification before connecting ChatGPT

Build the containers, run locally on the cloud host, validate MCP initialization and list_tools, then test using synthetic/public company data. Compare provenance, unknown and catch-all classifications. Validate access control and abuse protections before exposing /mcp. Only create a ChatGPT connection after an authenticated HTTPS endpoint exists. This source is not yet a working hosted service.

## Upstream

- https://github.com/openenrich/openenrich — src/mcp.ts and src/core/providers.ts; free provider list explicitly restricted to scrape/local.
- https://github.com/Sebastianrodaaa/open-hunter — official CLI commands; inferred addresses are not verified identity.
- https://github.com/reacherhq/check-if-email-exists — backend POST /v0/check_email.

No global business direct-dial phone database is provided by these tools. Server fees and network limitations may apply.
