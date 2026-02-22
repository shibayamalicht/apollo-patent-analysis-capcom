---
title: APOLLO CAPCOM
emoji: 🚀
colorFrom: blue
colorTo: indigo
sdk: streamlit
sdk_version: 1.41.1
app_file: Home.py
pinned: false
short_description: Patent Analysis + Claude Code Report Generation
license: mit
---

# 🚀 APOLLO CAPCOM v1.0.0

**特許分析 × Claude Code — 分析もレポートも、全部おまかせ。**

**Patent Analysis × Claude Code — From data to report, fully automated.**

> "Houston, we have ~~a problem~~ a report." — CAPCOM, probably

---

## これは何？ / What is this?

**APOLLO** が特許データを9つのモジュールで分析し、**CAPCOM** がその結果を Claude Code に渡して、Claude Code が**本格的な戦略レポート**を書いてくれる。

**APOLLO** analyzes patent data through 9 specialized modules, **CAPCOM** exports the results for Claude Code, and Claude Code writes **full-scale strategic reports** for you.

```
CSV/Excel  →  APOLLO（分析・可視化）  →  CAPCOM（データ出力）  →  Claude Code（レポート執筆）
                Analysis & Viz             Data Export              Report Writing
                                                                         ↓
                                                                   PDF 完成 🎉
```

要するに、「自分でグラフを眺めて分析して、Wordでレポートを書く」という苦行から解放されるツールです。

In short, this tool frees you from the grind of staring at charts and writing reports in Word.

---

## 🚀 クイックスタート / Quick Start

```bash
pip install -r requirements.txt
streamlit run Home.py
# http://localhost:8501 でコーヒー片手にどうぞ ☕
# Open http://localhost:8501 — grab a coffee while you're at it ☕
```

> ⚠️ **ローカル実行を前提としています。** SBERTモデルの重さ＋Claude Code連携の性質上、手元のマシンで動かすのがベストです。
>
> ⚠️ **Designed for local execution.** Given the SBERT model size and Claude Code integration, running on your own machine is recommended.

### 基本ワークフロー / Basic Workflow

1. **Home.py** で特許データ（CSV/Excel）をアップロード → **CAPCOMセッション開始**
   Upload patent data (CSV/Excel) in Home.py → **Start CAPCOM session**
2. 各モジュールで分析・可視化（分析結果は随時CAPCOMに蓄積）
   Analyze & visualize across modules (results are continuously saved to CAPCOM)
3. 気になるチャートを **VOYAGER** にスナップショットとして収集
   Collect key charts as snapshots in **VOYAGER**
4. **VOYAGER** で CAPCOM Export → 戦略ストーリーを構築
   **VOYAGER** CAPCOM Export → Build your strategic narrative
5. **Claude Code** でセッションフォルダを開く → 自由分析 or レポート生成
   Open the session folder in **Claude Code** → Free analysis or report generation

---

## 🧩 APOLLOモジュール / APOLLO Modules

APOLLOは9つのモジュールで特許データを多角的に分析します。全て Streamlit 上で動作し、分析結果は CAPCOM 経由で Claude Code に引き渡されます。

APOLLO analyzes patent data from multiple perspectives through 9 modules. All run on Streamlit, and results are handed off to Claude Code via CAPCOM.

| # | モジュール / Module | 概要 / Description |
|---|----------|---------|
| 1 | 🌍 **ATLAS** | 基本統計。時系列推移、ランキング、ツリーマップ、ライフサイクル — Basic stats: time series, rankings, treemaps, lifecycle |
| 2 | 💡 **CORE** | ルールベース分類。AND/OR/NEAR/ADJ論理式 + K-Means AIアシスタント — Rule-based classification with boolean logic + K-Means AI assistant |
| 3 | 🚀 **Saturn V** | AIランドスケープ。SBERT + UMAP + HDBSCAN で技術マップを自動生成 — AI landscape: auto-generated tech maps via SBERT + UMAP + HDBSCAN |
| 4 | 📈 **MEGA** | 動態分析。CAGR×活動量の4象限でリーダーと新星を炙り出す — Trend analysis: CAGR × volume quadrants to spot leaders and rising stars |
| 5 | 🧭 **Explorer** | キーワード戦略。共起ネットワーク、急上昇キーワード、トルネードチャート — Keyword strategy: co-occurrence networks, trending keywords, tornado charts |
| 6 | 🔗 **CREW** | ネットワーク分析。発明者/出願人の共起グラフ、媒介中心性、コミュニティ検出 — Network analysis: inventor/applicant graphs, betweenness centrality, community detection |
| 7 | 🦅 **EAGLE** | 探索的ランドスケープ。投げ縄ツールで手動クラスタリング — Exploratory landscape: lasso tool for manual clustering |
| 8 | 📝 **VOYAGER** | 戦略レポート。スナップショット収集 → シナリオプランニング → CAPCOM Export — Strategic reporting: snapshots → scenario planning → CAPCOM Export |
| 9 | 🌌 **NEBULA** | 環境分析。論文・ニュース・政策文書と特許のギャップを可視化 — Environmental analysis: visualize gaps between patents and non-patent literature |

---

## 📡 CAPCOM — Claude Code への橋渡し / Bridge to Claude Code

**CAPCOM** (Capsule Communicator) は APOLLO と Claude Code を繋ぐ通信モジュールです。Mission Control で CAPCOM セッションを開始すると、以降の分析結果が自動的にファイル出力され、Claude Code がそのまま読み取れます。

**CAPCOM** (Capsule Communicator) is the communication module bridging APOLLO and Claude Code. Start a CAPCOM session from Mission Control, and all subsequent analysis results are automatically exported as files that Claude Code can read directly.

### セッション構造 / Session Structure

```
output/session_YYYYMMDD_HHMMSS/
├── data/                    # 全分析データ / All analysis data
│   ├── patents.csv          # 特許データ（クラスタ情報付き）/ Patent data with cluster info
│   ├── saturnv_clusters.json
│   ├── mega_momentum.json
│   ├── explorer_global_network.json
│   └── ...
├── voyager/                 # 戦略ストーリー / Strategic narrative
│   ├── mission.json         # Mission Objective + Evidence一覧
│   ├── evidence/            # モジュール横断のEvidence群
│   └── context.json         # データセットメタ情報
├── snapshots/               # チャート画像 (PNG)
├── prompts/                 # AIインサイト (Markdown)
├── reports/                 # ← Claude Code がここにレポートを生成 / Reports go here
├── capcom_schema/           # 分析スキーマ・テンプレート
└── metadata.json
```

### Claude Code での使い方 / How to use with Claude Code

Claude Code でセッションフォルダを開いたら、2つのモードが使えます:

Open the session folder in Claude Code, and two modes are available:

**🔍 自由分析モード / Free Analysis Mode** — 何でも聞ける / Ask anything
```
「このデータセットで最も成長しているクラスタは？」
「トヨタとホンダの技術ポートフォリオの違いを教えて」
「クラスタ3の代表特許を5件見せて」
```

**📄 レポート生成モード / Report Generation Mode** — 本格PDFレポート / Full-scale PDF reports
1. `capcom_schema/SKILL.md` を読む（6フェーズの手順書） / Read the 6-phase procedure
2. Typstテンプレートで構造化レポートを執筆 / Write structured reports with Typst templates
3. `typst compile` でPDF出力 / Compile to PDF
4. PowerPointスライド生成は次期バージョンで強化予定 🚧 / PPT generation coming in a future release 🚧

> SKILL.md が分析手順からレポート構造まで全て定義しているので、Claude Code は読めばすぐ動けます。
>
> SKILL.md defines everything from analysis procedures to report structure, so Claude Code can get started immediately.

---

## 🏗️ 技術スタック / Tech Stack

| カテゴリ / Category | ライブラリ / Libraries |
|---------|-----------|
| フレームワーク / Framework | Streamlit |
| データ処理 / Data Processing | pandas, numpy, scikit-learn, scipy |
| テキスト埋め込み / Text Embedding | sentence-transformers (`paraphrase-multilingual-MiniLM-L12-v2`) |
| 次元削減 & クラスタリング / DR & Clustering | UMAP, HDBSCAN |
| 日本語処理 / Japanese NLP | Janome（形態素解析 / Morphological analysis） |
| 可視化 / Visualization | Plotly, Matplotlib, WordCloud |
| ネットワーク分析 / Network Analysis | NetworkX |
| レポート生成 / Report Generation | Typst（PDF） |

---

## 📁 プロジェクト構成 / Project Structure

```
apollo_app_with_ClaudeCode/
├── Home.py                  # Mission Control
├── utils.py                 # 共通ユーティリティ / Shared utilities
├── utils_ai.py              # AIプロンプト生成 / AI prompt generation
├── utils_spatial.py         # 空間分析ヘルパー / Spatial analysis helper
├── capcom.py                # CAPCOM 通信モジュール / CAPCOM bridge module
├── pages/                   # 9つの分析モジュール / 9 analysis modules
│   ├── 1_🌍_ATLAS.py
│   ├── 2_💡_CORE.py
│   ├── 3_🚀_Saturn_V.py
│   ├── 4_📈_MEGA.py
│   ├── 5_🧭_Explorer.py
│   ├── 6_🔗_CREW.py
│   ├── 7_🦅_EAGLE.py
│   ├── 8_📝_VOYAGER.py
│   └── 9_🌌_NEBULA.py
├── capcom_schema/           # CAPCOM スキーマ・テンプレート・手順書
│   ├── SKILL.md             # Claude Code用マニュアル / Claude Code manual (the brain)
│   ├── analysis/            # 分析フレームワーク / Analysis frameworks
│   ├── references/          # JSON構造定義 / JSON schema definitions
│   ├── exemplars/           # レポート見本 / Report exemplars
│   └── templates/           # Typstテンプレート / Typst templates
├── requirements.txt
└── .gitignore
```

---

## 🤔 FAQ

**Q: APOLLO単体でも使える？ Claude Code なしでも？**
**Can I use APOLLO without Claude Code?**

A: 分析・可視化はAPOLLO単体でも動きますが、Claude Code連携なしなら本家 APOLLO の方がおすすめです。CAPCOMは「Claude Codeでレポートまで一気通貫で出す」ことに価値がある拡張版です。

Yes, analysis and visualization work standalone. However, without Claude Code integration, we recommend the original APOLLO. CAPCOM's value lies in the end-to-end pipeline from analysis to report generation via Claude Code — it's an extended edition of APOLLO.

**Q: 日本語以外の特許データも使える？**
**Does it work with non-Japanese patent data?**

A: 日本語特許に最適化しています。形態素解析が Janome（日本語専用）のため、他言語データはおすすめしません。

This platform is optimized for Japanese patents. Since morphological analysis uses Janome (Japanese only), we don't recommend using it with other languages.

**Q: Streamlit Cloud にデプロイできる？**
**Can I deploy to Streamlit Cloud?**

A: ローカル実行を前提としています。SBERTモデルの重さ＋Claude Code連携の性質上、手元のマシンで動かすのがベストです。

This is designed for local execution. Given the SBERT model size and the nature of Claude Code integration, running on your own machine is the way to go.

---

## 📄 ライセンス / License

MIT License

---

© 2025-2026 しばやま
