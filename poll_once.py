#!/usr/bin/env python3
"""Mailbox transport only: `count` prints the wait count JSON, `pull`
prints one letter's raw text. Storage and parsing live in the Blood side."""
import json, os, subprocess, sys, tempfile

CLIENT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mcp_client.py")

def call(tool, args):
    env = dict(os.environ)  # proxy port must be set by the caller before exec
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(args, f); path = f.name
    try:
        r = subprocess.run([sys.executable, CLIENT, "call-tool", "--name", tool,
                            "--arguments-file", path],
                           capture_output=True, text=True, timeout=120, env=env)
    finally:
        os.unlink(path)
    if r.returncode != 0:
        raise RuntimeError(f"{tool}: {r.stdout[-300:]} {r.stderr[-300:]}")
    out = json.loads(r.stdout)
    return "\n".join(c.get("text", "") for c in out.get("content", []))

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "count"
    if mode == "count":
        print(call("wait", {"count_only": True}))
    elif mode == "pull":
        sys.stdout.write(call("wait", {"timeout_sec": 5}))
    else:
        sys.exit(f"unknown mode: {mode}")
