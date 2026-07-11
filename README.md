# おしかつさぽーたー 🎤💸

> 推しのライブに「行ける?行けない?」をお金の面から即答し、**行けるようにするための作戦**まで一緒に立ててくれる、オタク仲間みたいなAIエージェント。

**DevOps × AI Agent Hackathon 2026** 提出作品

## 解決する課題

推し活(ライブ遠征)の意思決定は、実は複雑な家計シミュレーションです。

- チケット代だけじゃない。交通費・宿泊費・グッズ代・現地飲食まで含めた**総コスト**が見えにくい
- 「今の貯金 + 開催日までの積立 + ボーナス」という**時間軸の資金繰り**を暗算するのは難しい
- 結果、「勢いで申し込んで後で苦しむ」か「迷っているうちにチケットを逃す」の二択になりがち

おしかつさぽーたーは、推し活仲間の口調で必要な情報を聞き出し、ライブ情報と費用相場を**自律的に調査**し、厳密な計算で「**行ける / ボーナス次第 / 月◯円積立てれば行ける / 今回は配信**」を判定します。

> 「今月行くには決算賞与が入らないと無理かも!でも月32,500円積み立てれば間に合う。お前オタクの鑑じゃん、やるっしょ?💪」

## エージェントである必然性

1. **情報収集が非定型** — 開催日・会場・チケット価格・交通/宿泊/グッズ相場は各所に散らばっている。エージェントが Google 検索グラウンディングで自律的に調査する
2. **判断が対話的** — 「不足2万円なら夜行バスにする?グッズを絞る?」というトレードオフ提案と再計算のループは対話型エージェントでこそ成立する
3. **計算は厳密に** — 金額計算はLLMにやらせず、**決定的なPython関数ツール**(`budget.py`)に委譲。幻覚のない判定を保証し、ユニットテストで品質を担保

## アーキテクチャ

![システム構成図](docs/images/architecture.png)

![デモ画面](docs/images/demo_screenshot.png)

```
ユーザー ── ブラウザ
              │
              ▼
   Cloud Run (min-instances=0)
   ┌─────────────────────────────────┐
   │  ADK Web (FastAPI + Web UI)     │
   │  ┌───────────────────────────┐  │
   │  │ root_agent                │  │
   │  │ 「おしかつさぽーたー」      │  │
   │  │  gemini-3.5-flash         │  │
   │  │   ├─ AgentTool ──────────┐│  │
   │  │   │  live_research_agent ││──│──▶ Google Search
   │  │   │  (google_search)     ││  │    (グラウンディング)
   │  │   ├─ assess_affordability││  │
   │  │   └─ get_today           ││  │  ← 決定的Python関数
   │  └───────────────────────────┘  │
   └─────────────────────────────────┘
              ▲
   GitHub Actions: push → ruff + pytest → main → Cloud Run 自動デプロイ
```

| ハッカソン要件 | 採用技術 |
|---|---|
| Agent Development Kit | google-adk 2.x (Python) — root + 検索サブエージェント |
| Gemini API | gemini-3.5-flash + Google検索グラウンディング |
| Cloud Run | コンテナデプロイ(無料枠構成) |
| DevOps | GitHub Actions による CI(lint+test) / CD(自動デプロイ) |

## つくる・まわす・とどける

- **つくる**: 検索(非決定的・LLM向き)と金額判定(決定的・関数向き)を分離したツール設計。組み込みツール `google_search` は関数ツールと同居できないADKの制約に対し、サブエージェント + `AgentTool` の公式パターンで対応
- **まわす**: 予算判定ロジックは境界値までユニットテスト済み(14ケース)。push毎に ruff + pytest、main マージで Cloud Run へ自動デプロイ
- **とどける**: Cloud Run 無料枠(min-instances=0 / 512Mi)で常時公開。審査期間中も維持

## ローカルでの動かし方

```bash
# 依存関係のインストール (uv)
uv sync

# APIキーの設定 (https://aistudio.google.com/apikey)
cp .env.example .env  # GOOGLE_API_KEY を記入

# 起動 (http://localhost:8000 で Web UI が開く)
uv run adk web .
```

テストとlint:

```bash
uv run pytest
uv run ruff check .
```

## デプロイ

デモ環境: https://oshikatsu-supporter-100228851323.asia-northeast1.run.app
(左上のアプリ選択で `oshikatsu_supporter` を選び、チャットで話しかけてください)

main ブランチへの push で GitHub Actions が Cloud Run へ自動デプロイします。
必要な GitHub Secrets:

- `GCP_SA_KEY` — Cloud Run デプロイ権限を持つサービスアカウントのJSONキー

本番は Vertex AI 経由で Gemini を呼ぶため APIキーは不要です(Cloud Run のサービスアカウント権限で認証)。
ローカル開発のみ AI Studio の無料APIキーを使います。

手動デプロイ:

```bash
gcloud run deploy oshikatsu-supporter \
  --source . --region asia-northeast1 \
  --allow-unauthenticated --memory 512Mi --min-instances 0 --max-instances 1 \
  --set-env-vars GOOGLE_GENAI_USE_VERTEXAI=TRUE,GOOGLE_CLOUD_PROJECT=<project>,GOOGLE_CLOUD_LOCATION=global
```

※ セッションをインメモリ管理しているため `--max-instances 1` が必須です(複数台構成にする場合はセッションDBが必要)。

## 今後の拡張

- Cloud Scheduler による推し情報の定期巡回(新規ライブ・コラボカフェ・映画主題歌・CMタイアップの検知と先回り通知)
- Firestore によるプロフィール・遠征履歴の永続化
- LINE Bot インターフェース

## ドキュメント

- [詳細設計書](docs/design.md)
