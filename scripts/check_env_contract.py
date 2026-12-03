#!/usr/bin/env python3
"""Seam runtime-env: the env table in docs/deploy.md must match .env.example files of the app repo.

The table sits between <!-- env-contract:start --> and <!-- env-contract:end -->; its first column is the variable
in backticks, its second the service (agent or web). Each service's .env.example is read from
<app>/<service>/.env.example, falling back to <app>/.env.example for both. Exit 1 on any mismatch.
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent


def contract(doc: Path) -> dict[str, set[str]]:
    text = doc.read_text(encoding="utf-8")
    m = re.search(r"<!-- env-contract:start -->(.*?)<!-- env-contract:end -->", text, re.S)
    if not m:
        sys.exit(f"{doc}: env-contract markers not found")
    out: dict[str, set[str]] = {}
    for line in m.group(1).splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 2 or not cells[0].startswith("`"):
            continue
        out.setdefault(cells[1], set()).add(cells[0].strip("`"))
    return out


def example_keys(path: Path) -> set[str]:
    keys = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            keys.add(line.split("=", 1)[0].removeprefix("export ").strip())
    return keys


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--app",
        default=os.environ.get("LGD_APP_DIR") or str(HERE.parent / "langgraph-agent-demo"),
        help="app repo checkout (default: $LGD_APP_DIR, else ../langgraph-agent-demo)",
    )
    args = ap.parse_args()
    app = Path(args.app)
    want = contract(HERE / "docs" / "deploy.md")
    failed = False
    for service, keys in sorted(want.items()):
        candidates = [app / service / ".env.example", app / ".env.example"]
        found = next((p for p in candidates if p.exists()), None)
        if not found:
            print(f"FAIL {service}: no .env.example at {' or '.join(str(p) for p in candidates)}")
            failed = True
            continue
        have = example_keys(found)
        if found == app / ".env.example":
            have &= set().union(*want.values())
        missing, extra = keys - have, (have - keys) if found != app / ".env.example" else set()
        for k in sorted(missing):
            print(f"FAIL {service}: {k} is in docs/deploy.md but not in {found}")
        for k in sorted(extra):
            print(f"FAIL {service}: {k} is in {found} but not in docs/deploy.md")
        failed |= bool(missing or extra)
        if not (missing or extra):
            print(f"ok   {service}: {len(keys)} variable(s) match {found}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
