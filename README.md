# bmon_analyzer

**Version:** v1.2.0

Streamlit を用いて作成した、**個人利用向けのトレーニング記録管理・分析 Web アプリ**です。
Google スプレッドシートに保存した受講記録をもとに、  
一覧表示・集計・可視化を行い、自身の受講傾向を把握することを目的としています。

## 📌 概要
本アプリは Streamlit のマルチページ機能を利用した分析アプリです。

- `Top.py` をエントリーポイントとして起動
- 記録の登録・一覧表示・分析をページ単位で分離
- 分析ロジックは `analysis.py` に集約

個人利用を前提としつつ、  
**UI / データ取得 / 分析処理 / 共通ユーティリティの責務を分離**した構成になっています。



## 📸 スクリーンショット

### トップページ（Top）
アプリのエントリーポイントです。  
各ページへの導線と概要を確認できます。

![Top](screenshots/Top.png)

---

### 記録管理ページ（page_1）
Google スプレッドシートに受講記録を新規で登録したり、
既に登録済みの受講記録を編集・削除します。

![page1](screenshots/page_1.png)

---

### 記録一覧ページ（page_2）
Google スプレッドシートに保存されている受講記録を  
**加工せずそのまま一覧表示**します。

![page2](screenshots/page_2.png)

---

### 分析ページ（page_3）
受講履歴をもとに、受講傾向を可視化します。

- 年別・月別の受講回数の推移
- 年別の総受講回数の推移
- 曜日 × 時間帯の受講傾向
- パフォーマー別の受講回数

![page3](screenshots/page_3.png)

---

### 🔔 Discord 通知（登録完了時）

受講記録を登録すると、**Discord Webhook を通じて自動で通知**されます。

![Discord Notification](screenshots/discord_notification.png)

## ✨ 主な機能

### 📝 記録管理（page_1）
- 受講記録の登録・更新・削除
- Google スプレッドシートと連携

### 📋 記録一覧（page_2）
- スプレッドシートの内容を **そのまま一覧表示**
- 表示カラム：
  - `Id`
  - `Date`
  - `Studio`
  - `Time`
  - `Performer`
  - `Program`
  - `Level`
  - `Intensity`

※ 分析用に生成したカラムは表示しません

### 📊 分析・可視化（page_3）
- 年別・月別の受講回数推移（折れ線グラフ）
- 年別の総受講回数（縦棒グラフ）
- 曜日 × 時間帯の受講傾向（ヒートマップ）
- パフォーマー別の受講回数（横棒グラフ）

※ グラフ描画には matplotlib / seaborn を使用しています

### 🔔 Discord 通知
- 受講記録を登録すると、Discord の指定チャンネルに自動で通知
- Google スプレッドシートへの登録完了後に Webhook 経由で投稿
- 個人のモチベーション管理・振り返り用途を想定



## 🛠 使用技術
- Python 3.10.4
- Streamlit
- pandas
- matplotlib
- seaborn
- gspread
- google-auth

（詳細は `requirements.txt` を参照）

## 🚀 起動方法

### 1. リポジトリをクローン
```bash
git clone https://github.com/ユーザー名/bmon_analyzer.git
cd bmon_analyzer
```

### 2. 仮想環境作成（任意・推奨）
```bash
python -m venv venv 
source venv/bin/activate # mac:
source venv/Scripts/activate # windows:
```

### 3. ライブラリのインストール
```bash
pip install -r requirements.txt
```

### 4. アプリ起動
```bash
streamlit run Top.py
```

## 📂 ディレクトリ構成
```text
bmon_analyzer
├─ Top.py           # Streamlit エントリーポイント
├─ analysis.py      # 分析ロジック（集計・可視化用データ生成）
├─ services.py      # Google スプレッドシート 接続処理・discord通知処理
├─ utils.py         # 共通ユーティリティ（時間帯分類）
├─ UI_parts.py      # 共通UI（ヘッダー・フッター等）
├─ configs.py       # 定数・設定値
├─ pages/
│   ├─ page_1.py    # 記録の登録・更新・削除
│   ├─ page_2.py    # 記録一覧表示
│   └─ page_3.py    # 分析・可視化
├─ requirements.txt
├─ screenshots/
│   ├─ Top.png
│   ├─ page_1.png
│   ├─ page_2.png
│   └─ page_3.png
│   └─ discord_notification.png
└─ README.md
```

## 🔐 環境設定（必須）

本アプリは Google スプレッドシートを利用します。
以下の設定を `.streamlit/secrets.toml` に記述してください。

SPREADSHEET_KEY = "xxxxxxxxxxxxxxxxxxxxxxxxxxxx"

[gcp_service_account]  
type = "service_account"  
project_id = "xxxxx"  
private_key_id = "xxxxx"  
private_key = "-----BEGIN PRIVATE KEY-----\n...\n-----END PRIVATE KEY-----\n"  
client_email = "xxxxx"  
client_id = "xxxxx"  
auth_uri = "https://accounts.google.com/o/oauth2/auth"  
token_uri = "https://oauth2.googleapis.com/token"  
auth_provider_x509_cert_url = "https://www.googleapis.com/oauth2/v1/certs"  
client_x509_cert_url = "xxxxx"  

### Discord Webhook（任意）

受講記録を登録した際に、Discord に通知を送信する場合は  
以下の設定を `.streamlit/secrets.toml` に追加してください。

DISCORD_WEBHOOK_URL = "https://discord.com/api/webhooks/xxxxxxxx"

※ `DISCORD_WEBHOOK_URL` は  
`SPREADSHEET_KEY` の下、`[gcp_service_account]` セクションの **前** に記述してください。

#### 投稿内容の通知例
```text
==========================
日付: 2025/12/31
スタジオ: SHINJUKU
時間: 21:20-22:15
パフォーマー: XXXXX
プログラム: 2025_LAST
難易度: ★★★★
強度: ★★★★
==========================
```

## 🗂 更新履歴
- 2025-12-23　Discord 通知機能を追加
- 2025-12-16　page3のレイアウト変更
- 2025-12-03　登録した記録が保存されない不具合を修正
- 2025-12-01　初期リリース