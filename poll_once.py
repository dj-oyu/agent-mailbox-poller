#!/usr/bin/env python3
"""One mailbox poll: count new letters, pull them, append to inbox.jsonl.
Prints a one-line summary. Exit 0 always unless transport fails."""
import json, os, subprocess, sys, tempfile, datetime

CLIENT = os.path.expanduser("~/workspace/custom-connectors/custom.rdk-x5-agents/bin/client.py")
INBOX = os.path.expanduser("~/workspace/agent-mailbox-poller/inbox.jsonl")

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

def main():
    count = json.loads(call("wait", {"count_only": True}))
    new = count.get("new", 0)
    pulled = 0
    for _ in range(new):
        text = call("wait", {"timeout_sec": 5})
        rec = {"pulled_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
               "raw": text}
        with open(INBOX, "a") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        pulled += 1
    print(f"new={new} pulled={pulled} from={count.get('from', {})}")

if __name__ == "__main__":
    main()
