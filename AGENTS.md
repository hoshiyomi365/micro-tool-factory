# AGENTS.md（micro-tool-factory）

## 目的
維持費 $0（GitHub Pages / Cloudflare Pages + GitHub Actions）で、検索意図が明確な実用Webミニツール群と、連動するデジタルPDFテンプレート（BOOTH / Gumroad 自動販売用）を自動生成し、月1,000円以上のストック収益を目指す。

## 運用原則
- 個人情報・秘密値（ASP ID・APIキー等）をリポジトリに直書きしない（`.env` または環境変数・公開用設定のみ使用）。
- 新規ドメイン購入・外部公開・アカウント登録・課金は必ず本人の確認を得てから行う。
- ツール追加は `config/tools.yaml` への定義追加＋テスト通過＋ビルド確認で行う。
