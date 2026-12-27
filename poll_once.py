#!/usr/bin/env python3
"""One mailbox poll: count new letters, pull them, store in inbox.db (SQLite).
Prints a one-line summary. Exit 0 always unless transport fails."""
import json, os, sqlite3, subprocess, sys, tempfile, datetime

CLIENT = os.path.expanduser("~/workspace/custom-connectors/custom.rdk-x5-agents/bin/client.py")
DB = os.path.expanduser("~/workspace/agent-mailbox-poller/inbox.db")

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

def store(pulled_at, raw):
    con = sqlite3.connect(DB)
    try:
        con.execute("CREATE TABLE IF NOT EXISTS letters("
                    "id INTEGER PRIMARY KEY, pulled_at TEXT NOT NULL, raw BLOB NOT NULL)")
        con.execute("INSERT INTO letters(pulled_at, raw) VALUES(?, ?)",
                    (pulled_at, sqlite3.Binary(raw.encode())))
        con.commit()
    finally:
        con.close()

def main():
    count = json.loads(call("wait", {"count_only": True}))
    new = count.get("new", 0)
    pulled = 0
    for _ in range(new):
        text = call("wait", {"timeout_sec": 5})
        store(datetime.datetime.now(datetime.timezone.utc).isoformat(), text)
        pulled += 1
    print(f"new={new} pulled={pulled} from={count.get('from', {})}")

if __name__ == "__main__":
    main()
