

できます。むしろ今回の規模なら、先に詳細設計を固めてからCLIベースで段階実装する進め方がかなり相性いいです。
おすすめは、いきなり全部を作らず、次の順番で進めます。
推奨構成
フロント
Next.js
TypeScript
PWA対応
Firebase Hosting
キャラクター表示
通知画面
予算入力画面
イベント一覧
バックエンド
Python
FastAPI
Google ADKまたは独自Agent構成
Cloud Run
データ
Firestore
Firebase Authentication
Firebase Cloud Messaging
AI
Gemini API
イベント情報抽出
費用計算結果の解釈
キャラクター発言生成
詳細設計で作るもの
実装前に、少なくとも以下を定義します。
1. 要件定義
サービス目的
対象ユーザー
MVP範囲
対象外機能
個人情報の取り扱い
無料枠での制約
2. 画面設計
初回登録
ログイン
ホーム
キャラクター通知
推し登録
予算設定
イベント詳細
費用シミュレーション
設定
データ削除
3. API設計
例としては次のようになります。
POST   /api/users/profile
GET    /api/users/profile

POST   /api/oshi
GET    /api/oshi

POST   /api/events/analyze
GET    /api/events

POST   /api/simulations
GET    /api/simulations/{id}

POST   /api/agent/run
GET    /api/notifications
4. Firestore設計
users/{uid}

users/{uid}/oshi/{oshiId}

users/{uid}/events/{eventId}

users/{uid}/simulations/{simulationId}

users/{uid}/notifications/{notificationId}
ユーザーごとに完全に分離します。
5. Agent設計
イベント監視Agent
    ↓
イベント情報抽出Agent
    ↓
費用計算Tool
    ↓
家計判定Tool
    ↓
提案生成Agent
    ↓
キャラクター通知Tool
重要なのは、Geminiに全計算を任せないことです。
金額計算はコードで実行し、Geminiは結果の説明と提案に使います。
コード
・合計金額
・不足額
・参加可能日
・賞与反映
・予算超過

Gemini
・アドバイス
・キャラクター発言
・代替案の説明
CLIベースの実装方法
例えば、リポジトリを次のように構成します。
oshi-supporter/
├── frontend/
│   ├── app/
│   ├── components/
│   ├── public/
│   └── package.json
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── agents/
│   │   ├── tools/
│   │   ├── services/
│   │   ├── models/
│   │   └── repositories/
│   ├── tests/
│   └── pyproject.toml
│
├── firebase/
│   ├── firestore.rules
│   ├── firestore.indexes.json
│   └── firebase.json
│
├── docs/
│   ├── requirements.md
│   ├── architecture.md
│   ├── api-design.md
│   ├── firestore-design.md
│   ├── agent-design.md
│   ├── screen-design.md
│   └── privacy-design.md
│
├── .github/
│   └── workflows/
│
├── docker-compose.yml
└── README.md
実装フェーズ
Phase 1：ローカルで動くMVP
Next.js画面
FastAPI
手入力イベント
手入力予算
費用計算
キャラクター回答
この段階ではFirebaseやCloud Runを使わなくても構いません。
Phase 2：AI連携
Gemini API接続
イベントページ解析
構造化JSON生成
Agentの発言生成
Phase 3：Firebase連携
Firebase Authentication
Firestore保存
ユーザーごとのデータ分離
セキュリティルール
Phase 4：通知
Firebase Cloud Messaging
PWA通知
キャラクター通知履歴
Phase 5：自動監視
Cloud Scheduler
公式ページの差分確認
新規イベント検知
自動シミュレーション
Phase 6：Google Cloudへデプロイ
Cloud Run
Firebase Hosting
GitHub Actions
Secret Manager
ログ監視
CLIでの作業例
mkdir oshi-supporter
cd oshi-supporter

git init

npx create-next-app@latest frontend \
  --typescript \
  --eslint \
  --app \
  --src-dir

mkdir -p backend/app
cd backend

python3 -m venv .venv
source .venv/bin/activate

pip install fastapi uvicorn pydantic \
  google-cloud-firestore \
  google-genai \
  firebase-admin \
  beautifulsoup4 \
  httpx
バックエンド起動は、
uvicorn app.main:app --reload --port 8080
フロントは、
cd frontend
npm run dev
AIコーディングCLIとの相性
Claude Code、Codex CLI、Gemini CLIなどを使い、設計書単位で実装を指示できます。
例えば、最初の指示は次のようにします。
docs/requirements.md
docs/architecture.md
docs/api-design.md
を読み込んでください。

まずbackendのFastAPIプロジェクトだけを実装してください。

制約:
- 金額計算にLLMを使用しない
- 型定義を作る
- pytestを追加する
- FirestoreはRepository層で抽象化する
- 環境変数を直書きしない
- 実装後に変更ファイルとテスト結果を報告する
一度にアプリ全体を指示するより、
設計
↓
API骨格
↓
計算ロジック
↓
テスト
↓
AI連携
↓
画面
のように小さく区切る方が安全です。
最初に完成させるデモ
ハッカソン向けの最初の完成形は、次で十分です。
ユーザーが地域と推し活予算を入力
イベントURLを入力
AIが日時・会場・チケット価格を抽出
交通費を概算
参加可能か計算
キャラクターが通知
例えば、
新しい大阪公演を見つけたぞ！
 総額は推定43,800円。今月は8,800円不足だ。
 でも決算賞与後なら安全に参戦できる！
というところまで動けば、MVPとして成立します。
次に進めるなら、まず私の方で以下の設計一式を順番に作れます。
01_requirements.md
02_system_architecture.md
03_screen_design.md
04_api_design.md
05_firestore_design.md
06_agent_design.md
07_security_privacy.md
08_test_design.md
09_cli_implementation_plan.md
その設計書をそのままCLIエージェントへ渡せる粒度で作る進め方が良いです。
推奨構成
フロント
Next.js
TypeScript
PWA対応
Firebase Hosting
キャラクター表示
通知画面
予算入力画面
イベント一覧
バックエンド
Python
FastAPI
Google ADKまたは独自Agent構成
Cloud Run
データ
Firestore
Firebase Authentication
Firebase Cloud Messaging
AI
Gemini API
イベント情報抽出
費用計算結果の解釈
キャラクター発言生成
詳細設計で作るもの
実装前に、少なくとも以下を定義します。
1. 要件定義
サービス目的
対象ユーザー
MVP範囲
対象外機能
個人情報の取り扱い
無料枠での制約
2. 画面設計
初回登録
ログイン
ホーム
キャラクター通知
推し登録
予算設定
イベント詳細
費用シミュレーション
設定
データ削除
3. API設計
例としては次のようになります。
POST   /api/users/profile
GET    /api/users/profile

POST   /api/oshi
GET    /api/oshi

POST   /api/events/analyze
GET    /api/events

POST   /api/simulations
GET    /api/simulations/{id}

POST   /api/agent/run
GET    /api/notifications
4. Firestore設計
users/{uid}

users/{uid}/oshi/{oshiId}

users/{uid}/events/{eventId}

users/{uid}/simulations/{simulationId}

users/{uid}/notifications/{notificationId}
ユーザーごとに完全に分離します。
5. Agent設計
イベント監視Agent
    ↓
イベント情報抽出Agent
    ↓
費用計算Tool
    ↓
家計判定Tool
    ↓
提案生成Agent
    ↓
キャラクター通知Tool
重要なのは、Geminiに全計算を任せないことです。
金額計算はコードで実行し、Geminiは結果の説明と提案に使います。
コード
・合計金額
・不足額
・参加可能日
・賞与反映
・予算超過

Gemini
・アドバイス
・キャラクター発言
・代替案の説明
CLIベースの実装方法
例えば、リポジトリを次のように構成します。
oshi-supporter/
├── frontend/
│   ├── app/
│   ├── components/
│   ├── public/
│   └── package.json
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── agents/
│   │   ├── tools/
│   │   ├── services/
│   │   ├── models/
│   │   └── repositories/
│   ├── tests/
│   └── pyproject.toml
│
├── firebase/
│   ├── firestore.rules
│   ├── firestore.indexes.json
│   └── firebase.json
│
├── docs/
│   ├── requirements.md
│   ├── architecture.md
│   ├── api-design.md
│   ├── firestore-design.md
│   ├── agent-design.md
│   ├── screen-design.md
│   └── privacy-design.md
│
├── .github/
│   └── workflows/
│
├── docker-compose.yml
└── README.md
実装フェーズ
Phase 1：ローカルで動くMVP
Next.js画面
FastAPI
手入力イベント
手入力予算
費用計算
キャラクター回答
この段階ではFirebaseやCloud Runを使わなくても構いません。
Phase 2：AI連携
Gemini API接続
イベントページ解析
構造化JSON生成
Agentの発言生成
Phase 3：Firebase連携
Firebase Authentication
Firestore保存
ユーザーごとのデータ分離
セキュリティルール
Phase 4：通知
Firebase Cloud Messaging
PWA通知
キャラクター通知履歴
Phase 5：自動監視
Cloud Scheduler
公式ページの差分確認
新規イベント検知
自動シミュレーション
Phase 6：Google Cloudへデプロイ
Cloud Run
Firebase Hosting
GitHub Actions
Secret Manager
ログ監視
CLIでの作業例
mkdir oshi-supporter
cd oshi-supporter

git init

npx create-next-app@latest frontend \
  --typescript \
  --eslint \
  --app \
  --src-dir

mkdir -p backend/app
cd backend

python3 -m venv .venv
source .venv/bin/activate

pip install fastapi uvicorn pydantic \
  google-cloud-firestore \
  google-genai \
  firebase-admin \
  beautifulsoup4 \
  httpx
バックエンド起動は、
uvicorn app.main:app --reload --port 8080
フロントは、
cd frontend
npm run dev
AIコーディングCLIとの相性
Claude Code、Codex CLI、Gemini CLIなどを使い、設計書単位で実装を指示できます。
例えば、最初の指示は次のようにします。
docs/requirements.md
docs/architecture.md
docs/api-design.md
を読み込んでください。

まずbackendのFastAPIプロジェクトだけを実装してください。

制約:
- 金額計算にLLMを使用しない
- 型定義を作る
- pytestを追加する
- FirestoreはRepository層で抽象化する
- 環境変数を直書きしない
- 実装後に変更ファイルとテスト結果を報告する
一度にアプリ全体を指示するより、
設計
↓
API骨格
↓
計算ロジック
↓
テスト
↓
AI連携
↓
画面
のように小さく区切る方が安全です。
最初に完成させるデモ
ハッカソン向けの最初の完成形は、次で十分です。
ユーザーが地域と推し活予算を入力
イベントURLを入力
AIが日時・会場・チケット価格を抽出
交通費を概算
参加可能か計算
キャラクターが通知
例えば、
新しい大阪公演を見つけたぞ！
 総額は推定43,800円。今月は8,800円不足だ。
 でも決算賞与後なら安全に参戦できる！
というところまで動けば、MVPとして成立します。
次に進めるなら、まず私の方で以下の設計一式を順番に作れます。
01_requirements.md
02_system_architecture.md
03_screen_design.md
04_api_design.md
05_firestore_design.md
06_agent_design.md
07_security_privacy.md
08_test_design.md
09_cli_implementation_plan.md
その設計書をそのままCLIエージェントへ渡せる粒度で作る進め方が良いです。

