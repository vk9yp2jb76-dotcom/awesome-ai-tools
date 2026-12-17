"""Run contact intelligence requests in an ephemeral GitHub Actions runner.

No paid provider keys, no email sending. Real requests require a private repo.
Results are artifacts, not committed files. Review privacy and retention before use.
"""
import csv
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path
from urllib.request import Request, urlopen

out = Path("contact-result")
out.mkdir(exist_ok=True)

def run(args, timeout=60):
    try:
        r = subprocess.run(args, capture_output=True, text=True, timeout=timeout)
        return {"exit_code": r.returncode, "stdout": r.stdout[:30000],
                "stderr": r.stderr[:1500]}
    except (OSError, subprocess.TimeoutExpired) as e:
        return {"error": type(e).__name__}

def domain(value):
    if not isinstance(value, str) or len(value) > 253 or not re.fullmatch(
        r"(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)+[a-zA-Z]{2,63}", value
    ):
        raise ValueError("Provide a company domain only.")
    return value.lower()

def name(value):
    if not isinstance(value, str) or not value.strip() or len(value) > 100 or value.startswith("-") or any(ord(x) < 32 for x in value):
        raise ValueError("Invalid contact name.")
    return value.strip()

def email(value):
    if not isinstance(value, str) or len(value) > 254 or not re.fullmatch(r"[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[^@\s]+", value):
        raise ValueError("Provide one business email address.")
    domain(value.split("@")[1])
    return value

def reacher(address):
    try:
        req = Request("http://127.0.0.1:8080/v0/check_email",
            data=json.dumps({"to_email": address}).encode(),
            headers={"Content-Type": "application/json"})
        with urlopen(req, timeout=45) as response:
            return json.load(response)
    except Exception as e:
        return {"error": type(e).__name__, "status": "unknown"}

def smoke():
    return {"mode": "smoke", "openenrich": run(["openenrich", "--help"]),
        "open_hunter": run(["open-hunter", "--help"]),
        "network_check": run(["open-hunter", "env", "check"], 30),
        "reacher": reacher("test@example.invalid"),
        "note": "Synthetic test only; not evidence of real mailbox verification."}

def lookup(req):
    mode = req.get("mode")
    if mode == "domain":
        return {"mode": mode, "open_hunter": run(["open-hunter", "domain", "search", "--domain", domain(req.get("domain"))], 90)}
    if mode == "find":
        d, first, last = domain(req.get("domain")), name(req.get("first")), name(req.get("last"))
        hunter = run(["open-hunter", "email", "find", "--domain", d, "--first", first, "--last", last, "--no-smtp"], 90)
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "input.csv"
            result = Path(tmp) / "result.csv"
            with p.open("w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=["name", "domain"])
                w.writeheader()
                w.writerow({"name": first + " " + last, "domain": d})
            enr = run(["openenrich", "run", str(p), "--providers", "scrape,local", "--no-smtp", "--max-cost", "0", "--out", str(result)], 90)
            if result.exists():
                enr["rows"] = list(csv.DictReader(result.open(encoding="utf-8")))
        return {"mode": mode, "open_hunter": hunter, "openenrich": enr,
                "note": "Inferred email addresses are not verified identity or delivery."}
    if mode == "verify":
        e = email(req.get("email"))
        return {"mode": mode, "open_hunter": run(["open-hunter", "email", "verify", "--email", e, "--no-smtp"], 60),
                "openenrich": run(["openenrich", "verify", e, "--no-smtp"], 60),
                "reacher": reacher(e),
                "note": "SMTP restrictions and catch-all domains may make results inconclusive."}
    raise ValueError("Unsupported mode.")

def main():
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
    if os.environ["GITHUB_EVENT_NAME"] == "push":
        req = {"mode": "smoke"}
    elif os.environ["GITHUB_EVENT_NAME"] == "issues":
        req = json.loads(event["issue"]["body"] or "{}")
    else:
        req = json.loads(event["inputs"]["request"])
    if not isinstance(req, dict):
        raise ValueError("Request must be a JSON object.")
    if req.get("mode") == "smoke":
        result = smoke()
    else:
        if event.get("repository", {}).get("private") is not True:
            raise ValueError("Real customer requests are disabled for public repositories.")
        result = lookup(req)
    (out / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Result generated. See the short-retention artifact.")

if __name__ == "__main__":
    main()
