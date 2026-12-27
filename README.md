# agent-mailbox-poller

RDK X5 agent mailbox (muse宛て) の手紙をpullするポーラー。

- `src/main.blood` — Blood製。ループ・時刻・応答解釈・SQLite保存（pkg/bsqlite）を担う。引数なしで60秒間隔常駐、`--once` で1回だけ。
- `poll_once.py` — 通信だけ。`count` / `pull` の2モードで生テキストを返す。`mcp_client.py`（環境固有のためgit管理外、ローカル配置）経由でOAuth surrogate + tailnetプロキシ通信を担う。
- 実行は hook `agent-mailbox-hook`（3分間隔）が `--once` を呼ぶ。新着時のみエージェントが起きる。

## Blood完結への移行メモ

Pythonヘルパーが残っている理由: pkg/httpにCONNECTトンネルがなく、プロキシ経由HTTPS＋authd surrogate認証の組み合わせが標準にないため。
Bloodの進化に合わせて定期的に見直し、可能になった部分からBloodへ移す。
見直し観点: pkg/httpのプロキシ対応、pkg/tlsのクライアントAPI、std.sysのUnixソケット、環境変数の扱い。
移行したら `blood check` と実地pull（new=0確認）を通してからコミットする。
