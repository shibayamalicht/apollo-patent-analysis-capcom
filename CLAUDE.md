# APOLLO CAPCOM v1.0.0 — 特許分析 × Claude Code レポート生成

## 言語設定
- 常に日本語で会話する
- コメントも日本語で記述する
- エラーメッセージの説明も日本語で行う
- ドキュメントも日本語で生成する

## プロジェクト概要
APOLLO CAPCOM は、Streamlitベースの特許分析プラットフォーム APOLLO に Claude Code 連携（CAPCOM）を搭載した拡張版。
SBERT・UMAP・HDBSCANによる分析結果をセッションデータとしてエクスポートし、Claude Code が自動でPDFレポートを生成する。日本語特許分析に最適化。

## 起動方法
```bash
pip install -r requirements.txt
streamlit run Home.py
# http://localhost:8501 でアクセス
```

## ファイル構成

### エントリーポイント・ユーティリティ
| ファイル | 役割 |
|---------|------|
| `Home.py` | Mission Control — データ取込、スマートカラムマッピング、SBERT/TF-IDF前処理、ストップワード管理 |
| `utils.py` | 共通ユーティリティ — フォント管理、ストップワード(7カテゴリ)、サイドバー、テーマ、統計関数 |
| `utils_ai.py` | AIプロンプト生成 — 外部LLM向けプロンプト構築・コピーUI |
| `utils_spatial.py` | 空間分析 — クラスタ重心・近接関係・空間配置の記述生成 |
| `capcom.py` | CAPCOM通信 — セッション管理、JSON/CSV/画像エクスポート |

### 分析モジュール (`pages/`)
| # | ファイル | モジュール名 | 機能 |
|---|---------|------------|------|
| 1 | `1_🌍_ATLAS.py` | ATLAS | 基本統計 — 時系列推移、ランキング、ツリーマップ、ライフサイクル |
| 2 | `2_💡_CORE.py` | CORE | ルールベース分類 — 論理式パーサー(AND/OR/NEAR/ADJ)、K-Means AI補助、ヒートマップ |
| 3 | `3_🚀_Saturn_V.py` | Saturn V | AIランドスケープ — SBERT+UMAP+HDBSCAN、TELESCOPE(全体)/PROBE(ドリルダウン)、TF-IDF自動ラベリング |
| 4 | `4_📈_MEGA.py` | MEGA | 動態分析 — CAGR×活動量の4象限(PULSE)、軌跡追跡、ポートフォリオ詳細 |
| 5 | `5_🧭_Explorer.py` | Explorer | キーワード戦略 — 共起ネットワーク、急上昇キーワード、トルネードチャート、KWIC検索 |
| 6 | `6_🔗_CREW.py` | CREW | ネットワーク分析 — 発明者/出願人の共起グラフ、媒介中心性、コミュニティ検出 |
| 7 | `7_🦅_EAGLE.py` | EAGLE | 探索的ランドスケープ — 投げ縄選択、手動クラスタリング、視覚的編集 |
| 8 | `8_📝_VOYAGER.py` | VOYAGER | 戦略レポート — スナップショット収集、シナリオプランニング、CAPCOM Export |
| 9 | `9_🌌_NEBULA.py` | NEBULA | 環境分析 — 非特許文献(論文・ニュース・政策)統合、特許-NPLギャップ可視化 |

## アーキテクチャ

### データフロー
```
Home.py (データ取込・前処理)
  ├── CSV/Excelアップロード → スマートカラムマッピング
  ├── CAPCOMセッション開始（output/session_YYYYMMDD_HHMMSS/）
  ├── Janome形態素解析 → ストップワード除去 → 複合名詞抽出
  ├── SBERTベクトル化 (paraphrase-multilingual-MiniLM-L12-v2)
  ├── TF-IDF行列生成
  └── st.session_state に格納 → 全ページで共有 + CAPCOM蓄積
```

### セッションステート（主要変数）
| 変数名 | 型 | 内容 |
|--------|-----|------|
| `df_main` | DataFrame | メイン特許データ |
| `df_npl` | DataFrame | 非特許文献データ（任意） |
| `sbert_embeddings` | ndarray | SBERT埋め込みベクトル |
| `tfidf_matrix` | sparse matrix | TF-IDF行列 |
| `feature_names` | list | TF-IDF特徴語彙 |
| `col_map` | dict | カラム名マッピング |
| `stopwords` | set | カスタムストップワード |
| `delimiters` | dict | 多値フィールド区切り文字 |
| `preprocess_done` | bool | 前処理完了フラグ |

### キャッシュ戦略
- `@st.cache_resource` — SBERTモデル、Janomeトークナイザー（重いリソースの1回ロード）
- `@st.cache_data` — DataFrame変換、集計結果

### ページ共通パターン
```python
st.set_page_config(page_title="APOLLO | MODULE", page_icon="EMOJI", layout="wide")
st.session_state['current_page'] = 'MODULE_NAME'
utils.render_sidebar()  # 共通サイドバー
```

## 技術スタック
| カテゴリ | ライブラリ |
|---------|-----------|
| フレームワーク | Streamlit 1.41.1 |
| データ処理 | pandas, numpy(<2.0.0), scikit-learn, scipy |
| テキスト埋め込み | sentence-transformers (paraphrase-multilingual-MiniLM-L12-v2) |
| 次元削減 | umap-learn |
| クラスタリング | hdbscan |
| 日本語処理 | janome (形態素解析) |
| 可視化 | plotly, matplotlib, japanize-matplotlib, wordcloud |
| ネットワーク | networkx |
| AI連携 | CAPCOM (Claude Code連携), python-pptx |
| 画像出力 | kaleido |
| Excel | openpyxl |

## 開発上の注意点

### テキスト前処理パイプライン
1. Unicode正規化 (NFKC)
2. 図表参照除去 (`(図1)`, `(Fig. 2)` 等)
3. Janome形態素解析
4. ストップワード除去（7カテゴリ: 一般日本語/特許用語/構造位置/IT制御/化学材料/数値単位/NPL）
5. 複合名詞結合（名詞+名詞の連結）

### テーマシステム
- 2テーマ: "APOLLO Standard" / "Modern Presentation"
- `utils.get_theme_config(theme_name)` で取得
- Plotlyテンプレート・背景色・テキスト色を統一管理

### フォント管理
- macOS: ヒラギノ角ゴシック → Windows: メイリオ → Linux: IPAゴシック
- `utils.get_japanese_font_path()` でOS自動判定

### スタイリング
- CSSファイルなし — 全て `st.markdown(unsafe_allow_html=True)` で埋め込み
- `.streamlit/config.toml` なし

### テスト
- テストファイル・テストフレームワークは未導入

## CAPCOM Skills (Claude Code連携)

CAPCOMセッションデータ(`output/session_xxx/`)を分析・レポート生成する際:

1. `capcom_schema/SKILL.md` を最初に読む（分析手順・共通ルール）
2. `data/patents.csv` で全特許データ（+クラスタ情報）にアクセス可能
3. 各JSONの解釈は `capcom_schema/references/xxx_schema.md` を参照
4. 自由な分析・質問: `data/`のCSV/JSONをいつでも読み取り可能
5. 正式レポート: `voyager/mission.json` から読み始める
6. PDF生成: `capcom_schema/templates/report_style.typ` + Typst
7. PPT生成: `capcom_schema/templates/slides_spec.md` + python-pptx
8. 分析のレポート構造はMission Objectiveに応じて自由に設計する
