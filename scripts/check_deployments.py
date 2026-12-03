#!/usr/bin/env python3
"""Seam deployment-registry: validate deployments.yaml; with --live, check each active deployment answers.

An active deployment needs web_url and api_url. --live GETs web_url (expects 2xx) and api_url + /healthz (expects 2xx).
Exit 1 on any failure. Needs PyYAML.
"""
from __future__ import annotations

import argparse
import sys
import urllib.request
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent.parent
KINDS = {"tenant", "entrypoint", "shared"}
STATUSES = {"active", "provisioning", "suspended", "retired"}


def get(url: str) -> int:
    req = urllib.request.Request(url, headers={"User-Agent": "lgd-harness-check"})
    with urllib.request.urlopen(req, timeout=20) as r:  # noqa: S310 (URLs come from our own registry)
        return r.status


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--live", action="store_true", help="also GET each active deployment")
    args = ap.parse_args()
    data = yaml.safe_load((HERE / "deployments.yaml").read_text(encoding="utf-8"))
    envs = set(data.get("environments") or [])
    errors: list[str] = []
    seen: set[str] = set()
    for d in data.get("deployments") or []:
        did = d.get("deployment_id")
        where = f"deployment {did}"
        if not did or did in seen:
            errors.append(f"{where}: missing or duplicate deployment_id")
        seen.add(did)
        if d.get("environment") not in envs:
            errors.append(f"{where}: environment {d.get('environment')!r} not in environments")
        if d.get("deployment_kind") not in KINDS:
            errors.append(f"{where}: deployment_kind must be one of {sorted(KINDS)}")
        if d.get("deployment_kind") != "tenant" and d.get("tenant_id"):
            errors.append(f"{where}: only a tenant deployment carries tenant_id")
        if d.get("status") not in STATUSES:
            errors.append(f"{where}: status must be one of {sorted(STATUSES)}")
        if d.get("status") == "active":
            for key in ("web_url", "api_url"):
                if not d.get(key):
                    errors.append(f"{where}: active but {key} is empty")
            if args.live and d.get("web_url") and d.get("api_url"):
                for url in (d["web_url"], d["api_url"].rstrip("/") + "/healthz"):
                    try:
                        code = get(url)
                        if not 200 <= code < 300:
                            errors.append(f"{where}: GET {url} -> {code}")
                        else:
                            print(f"ok   GET {url} -> {code}")
                    except Exception as e:  # noqa: BLE001
                        errors.append(f"{where}: GET {url} failed: {e}")
    for e in errors:
        print(f"FAIL {e}")
    if not errors:
        print(f"ok   {len(seen)} deployment(s) valid")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
