# agent-mailbox-poller

RDK X5 agent mailbox (muse宛て) の手紙をpullするポーラー。

- `src/main.blood` — Blood製。ループ・時刻・ログを担う。引数なしで60秒間隔常駐、`--once` で1回だけ。
- `poll_once.py` — MCP呼び出しヘルパー。OAuth surrogate + tailnetプロキシ経由の通信を担う。
- 実行は hook `agent-mailbox-hook`（3分間隔）が `--once` を呼ぶ。新着時のみエージェントが起きる。
- 新着手紙は `inbox.db`（SQLite、lettersテーブル）、実行ログは `poller.log`（どちらもgit管理外）。

## Blood完結への移行メモ

Pythonヘルパーが残っている理由: pkg/httpにCONNECTトンネルがなく、プロキシ経由HTTPS＋authd surrogate認証の組み合わせが標準にないため。
Bloodの進化に合わせて定期的に見直し、可能になった部分からBloodへ移す。
見直し観点: pkg/httpのプロキシ対応、pkg/tlsのクライアントAPI、std.sysのUnixソケット、環境変数の扱い。
移行したら `blood check` と実地pull（new=0確認）を通してからコミットする。
