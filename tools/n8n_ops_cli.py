#!/usr/bin/env python3
"""Zero-dependency n8n workflow validator, graph exporter & HMAC webhook simulator."""

from __future__ import annotations

import argparse
import hashlib
import hmac
import json
from pathlib import Path
import re
import sys
import time
import urllib.request

SECRET_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("OpenAI Key", re.compile(r"sk-[A-Za-z0-9]{20,}")),
    ("Telegram Bot Token", re.compile(r"\b\d{8,10}:AA[A-Za-z0-9_-]{25,}\b")),
)


def validate_workflow_file(path: Path) -> list[str]:
    """Checks n8n JSON structure, node connectivity, and hardcoded secret leaks."""
    errors: list[str] = []
    raw = path.read_text(encoding="utf-8")
    for label, pat in SECRET_PATTERNS:
        if pat.search(raw):
            errors.append(f"{path.name}: contains hardcoded {label} (use $env instead)")

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        return [f"{path.name}: invalid JSON ({exc})"]

    nodes = data.get("nodes")
    conns = data.get("connections")
    if not isinstance(nodes, list) or not nodes:
        errors.append(f"{path.name}: missing non-empty 'nodes' list")
        return errors
    if not isinstance(conns, dict):
        errors.append(f"{path.name}: missing 'connections' object")
        return errors

    node_names: set[str] = set()
    for n in nodes:
        name = n.get("name")
        if not name:
            errors.append(f"{path.name}: node missing 'name'")
        else:
            node_names.add(name)

    for src, cfg in conns.items():
        if src not in node_names:
            errors.append(f"{path.name}: connection source '{src}' not in nodes")
        for branch in (cfg.get("main") or []):
            for edge in branch:
                dst = edge.get("node", "")
                if dst not in node_names:
                    errors.append(f"{path.name}: connection target '{dst}' not in nodes")

    return errors


def sign_hmac(secret: str, payload: bytes) -> str:
    """Computes sha256=<hex> header compatible with n8n-go-webhook-relay."""
    digest = hmac.new(secret.encode("utf-8"), payload, hashlib.sha256).hexdigest()
    return f"sha256={digest}"


def workflow_mermaid(path: Path) -> str:
    """Generates a Mermaid flowchart snippet directly from an n8n workflow JSON file."""
    data = json.loads(path.read_text(encoding="utf-8"))
    conns = data.get("connections", {})
    lines = ["flowchart LR"]
    for src, cfg in conns.items():
        s_id = re.sub(r"[^A-Za-z0-9]", "_", src)
        for branch in (cfg.get("main") or []):
            for edge in branch:
                dst = edge.get("node", "")
                d_id = re.sub(r"[^A-Za-z0-9]", "_", dst)
                lines.append(f'    {s_id}["{src}"] --> {d_id}["{dst}"]')
    return "\n".join(lines)


def send_signed_webhook(url: str, secret: str, payload: dict[str, object], idem_key: str) -> tuple[int, str]:
    """Dispatches a signed test event against a live relay or n8n endpoint."""
    body = json.dumps(payload).encode("utf-8")
    headers = {
        "Content-Type": "application/json",
        "X-Idempotency-Key": idem_key,
    }
    if secret:
        headers["X-Relay-Signature"] = sign_hmac(secret, body)
    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=10) as resp:
        return resp.status, resp.read().decode("utf-8", errors="replace")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="n8n AI Ops Pack CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_val = sub.add_parser("validate", help="Validate all workflow JSON schemas & secret hygiene")
    p_val.add_argument("dir", nargs="?", default="workflows")

    p_graph = sub.add_parser("graph", help="Render Mermaid graph from workflow JSON")
    p_graph.add_argument("file")

    p_sim = sub.add_parser("simulate", help="Send HMAC-signed test event to relay / n8n")
    p_sim.add_argument("--url", default="http://localhost:8088/webhook/ai-lead-triage")
    p_sim.add_argument("--secret", default="")
    p_sim.add_argument("--payload", default='{"name":"Acme Corp","budget":"$8k","priority":"high"}')
    p_sim.add_argument("--key", default="")

    args = parser.parse_args(argv)
    if args.cmd == "validate":
        wf_dir = Path(args.dir)
        files = sorted(wf_dir.glob("*.json"))
        if not files:
            print(f"No JSON workflows found in {wf_dir}", file=sys.stderr)
            return 1
        all_errs: list[str] = []
        for f in files:
            errs = validate_workflow_file(f)
            all_errs.extend(errs)
            print(f"[{'PASS' if not errs else 'FAIL'}] {f.name}")
        if all_errs:
            for e in all_errs:
                print(f" - {e}", file=sys.stderr)
            return 1
        print(f"All {len(files)} n8n workflows validated cleanly.")
        return 0

    if args.cmd == "graph":
        print(workflow_mermaid(Path(args.file)))
        return 0

    if args.cmd == "simulate":
        key = args.key or f"sim-{int(time.time() * 1000)}"
        status, text = send_signed_webhook(args.url, args.secret, json.loads(args.payload), key)
        print(f"HTTP {status}: {text}")
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
