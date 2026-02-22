---
name: APOLLO CAPCOM Skills
description: >
  APOLLO特許分析プラットフォームのCAPCOMセッションデータを
  解釈し、戦略レポートを生成するための辞書・業務マニュアル。
  output/session_* フォルダ内のデータファイルを読み取る際に参照。
---

# APOLLO CAPCOM Skills

## 1. 概要

**APOLLO** は Streamlit ベースの特許分析プラットフォーム。9つのモジュールが特許データを多角的に分析し、可視化・構造化データを生成する。

**CAPCOM** (Capsule Communicator) は APOLLO と Claude Code を繋ぐ通信モジュール。分析結果をファイル出力し、Claude Code がデータを読み取り、自由な分析やレポート生成を行う。

### セッションフォルダ構造

```
output/session_YYYYMMDD_HHMMSS/
├── data/
│   ├── patents.csv               # 全特許データ（随時更新）
│   ├── atlas_statistics.json
│   ├── core_classification.json
│   ├── saturnv_clusters.json
│   ├── saturnv_drilldown.json
│   ├── mega_momentum.json
│   ├── mega_drilldown.json
│   ├── explorer_global_network.json
│   ├── explorer_trend.json
│   ├── explorer_dominance.json
│   ├── crew_network.json
│   ├── eagle_clusters.json
│   ├── nebula_hype_cycle.json
│   └── nebula_macro_events.json
├── voyager/                      # VOYAGER Export時のみ生成
│   ├── mission.json
│   ├── evidence/
│   │   ├── ev1_atlas.json
│   │   └── ...
│   └── context.json
├── snapshots/                    # スナップショット画像(PNG)
├── prompts/                      # AIプロンプト(Markdown)
├── reports/                      # レポート出力先
├── capcom_schema/                # 本スキーマファイル群のコピー
└── metadata.json
```

## 2. 利用モード

### コンテキスト管理の原則（全モード共通）

⚠️ **重要**: セッションデータは大量のテキストを含む（patents.csv は要約全文を含み1MB以上）。**一括読み込みはコンテキスト溢れの原因となるため禁止する。** 以下の原則を常に守ること。

1. **patents.csvは絶対に全量読み込みしない**: `head -5` でカラム構成を確認し、必要な分析の都度pandasで条件検索する。`cat` や `print(df)` は禁止
2. **JSONは必要なモジュールのみ読む**: 全JSONの一括読み込み禁止。分析対象のモジュールのJSONだけを個別に読む
3. **references/スキーマは対象モジュールのみ読む**: 全スキーマの一括読み込み禁止。JSONを読む直前にそのモジュールのスキーマだけ参照する
4. **analysis/ガイドは段階的に読む**: まず `common_framework.md` のみ。他は必要な時に該当セクションのみ読む

### 自由分析モード
CAPCOMセッション開始後であればいつでも利用可能。`data/` 配下のCSV/JSONをユーザーの質問に応じて読み取り、回答する。

**手順:**
1. `data/patents.csv` の**先頭5行のみ**を読んでカラム構成を把握する（`head` コマンドまたは pandas `df.head(5)`, `df.columns.tolist()`, `len(df)`）
2. ユーザーの質問に関連する `data/*.json` を **1-2ファイルだけ** 読む
3. 個別特許の確認が必要な場合は、pandasで条件を絞って検索する（例: `df[df['cluster']==3][['title','applicant_main','year']].head(10)`）
4. **patents.csvの全量表示（`print(df)`, `df.to_string()`, `cat patents.csv`）は禁止**。常にフィルタリング + `.head()` で制限して出力する

### レポート生成モード
VOYAGER Export 後に利用。`voyager/mission.json` の Mission Objective に基づく正式レポートを作成する。

**6フェーズ手順:**

#### Phase 1: データ把握
1. `voyager/mission.json` を読む（Mission Objective + Evidence一覧）
2. `voyager/context.json` でデータセットのメタ情報を確認する
3. `evidence_list` の**全件**を走査し、各Evidenceの `module`・`title`・`images` を一覧表で整理する
4. `snapshots/` のファイル一覧を取得する（`ls snapshots/`）
5. `prompts/` のファイル一覧を取得する（`ls -la prompts/`）

→ Phase 1完了時に把握すべきこと: Evidence総数、モジュール別内訳、利用可能な画像数、AIインサイトの種類とサイズ

#### Phase 2: AIインサイト読み込み
1. `prompts/` のファイル一覧から、Mission Objectiveに**最も関連性の高い3-5件**を選定する（下記「prompts/ファイル命名規則」参照）
2. 選定したファイルを1件ずつ読む（一括読み込み禁止）
3. 各AIインサイトから、マップ・チャートの**深い読み取り結果**（クラスタの技術的解釈、プレイヤー動態、キーワード構造等）をメモする

⚠️ **コンテキスト管理**: `saturn_drill_insight.md`（最大220KB）や `crew_network_insight.md`（最大400KB）は全量読み込み禁止。対象クラスタ・対象人物の箇所のみ `grep` 等で部分読み込みすること。それ以外のファイル（50KB以下）は全量読み込み可。

**prompts/ファイル命名規則**:
| ファイル名パターン | モジュール | 内容 |
|---|---|---|
| `atlas_*_insight.md` | ATLAS | トレンド/ランキング/ライフサイクル分析 |
| `core_matrix_insight_*.md` | CORE | マトリクス分析（軸名がファイル名に含まれる） |
| `core_ai_assist_rules.md` | CORE | AI分類ルール（通常レポートでは不要） |
| `saturn_main_insight.md` | Saturn V | TELESCOPE全体俯瞰の分析 |
| `saturn_drill_insight.md` | Saturn V | PROBE個別クラスタ深掘り（**巨大、部分読み込み必須**） |
| `mega_pulse_insight.md` | MEGA | PULSE 4象限動態分析 |
| `exp_global_insight.md` | Explorer | 全体共起ネットワーク分析 |
| `exp_trend_insight.md` | Explorer | トレンド共起ネットワーク分析 |
| `exp_dom_insight.md` | Explorer | Dominance比較分析 |
| `crew_network_insight.md` | CREW | ネットワーク分析（**巨大、部分読み込み必須**） |
| `nebula_insight_*.md` | NEBULA | 特許/学術/ニュース別分析 |

#### Phase 3: Evidence精読 + 深掘り分析
1. `analysis/common_framework.md` を読む（**Phase 3開始時の必読ファイル**）
2. Mission Objectiveに基づきEvidence全件から**優先順位を付ける**（Mission Objectiveへの直結度で1-3のランク付け）
3. 優先度の高い**5-8件**を1件ずつ順次読む（一括読み込み禁止）
4. 各Evidenceを読む際に、以下を実施する:
   - Phase 2で読んだprompts/の対応AIインサイトを参照し、マップからの読み取りを深める
   - `analysis/map_reading.md` の**該当セクションのみ**を読み、5ステップ読解を適用する
   - `data_summary` 内の `representative_patents` から代表特許を抽出する（→ `analysis/patent_citation.md` セクション2-3参照）
   - 対応するスナップショット画像のパスを記録する（`evidence_list[i].images`）
5. 追加Evidenceが必要と判断した場合は残りを順次読む
6. 補足分析が必要な場合のみ `data/*.json` を**個別に**参照する
7. 個別特許の引用が必要な場合は `data/patents.csv` をpandasで**条件検索**して取得する（全量読み込み禁止）

#### Phase 4: クロスモジュール分析
1. `analysis/cross_module.md` の「基本原則」を読む
2. Mission Objectiveに最も有効なクロスパターンを**最低2つ**選択する（P1-P10から）
3. 選択したパターンの手順に従い、仮説→検証ループを回す
4. クロス分析で得られた洞察を記録する

#### Phase 5a: モジュール別深掘り分析 ⚠️ スキップ禁止

**⚠️ このフェーズは必須である。report.typの前に必ず実行すること。**

Phase 5bはPhase 5aの出力ファイル（`*_deep_dive.typ`）を前提とする。deep_diveファイルが存在しない状態でreport.typを生成してはならない。

**出力形式**: `reports/` に `*_deep_dive.typ`（Typstフォーマット）として出力する。`report_style.typ`の関数（`evidence-box`, `styled-table`, `snapshot-figure`, `insight-box`）を使用すること。各ファイルの冒頭に `#import "report_style.typ": *` を記述する。

**ミクロ分析（全deep_dive共通必須セクション）**:
全てのdeep_diveファイルに以下のミクロ分析を必ず含めること:
  - **ミクロ分析A（代表特許の詳細引用）**: 主要セグメント（クラスタ/象限/コミュニティ等）から各3-5件の代表特許を `representatives_raw`（Evidence JSON）から抽出し、必要に応じて `data/patents.csv` でpandas条件検索して詳細を補完する。引用形式: 公開番号・タイトル・出願人・技術的意義（1-2文）
  - **ミクロ分析B（企業別戦略プロファイル）**: そのモジュールに関連する上位3-5社について、技術ポートフォリオ・競争ポジション・強み弱み・戦略的含意を分析する。`patents.csv`の `applicant_main` でフィルタリングし、クラスタ/IPC/年の分布を確認

**手順**（以下の順序で1モジュールずつ処理する。各Step完了後に次に進む）:

**Step 1: Saturn V deep_dive**（Saturn V / EAGLEデータがある場合は必須）
1. `capcom_schema/exemplars/saturnv_exemplar.typ` を読む — **exemplarを読まずに書き始めてはならない**。コメント内の `required_sections`（11セクション）を確認する
2. Evidence JSON（ev*_saturn_v.json）+ `prompts/saturn_main_insight.md` を読む
3. `reports/saturnv_deep_dive.typ` を生成する。**以下の11セクション全てが必須**:
   1. 全体構造の概要（ノイズ率の戦略的解釈含む）
   2. クラスタ規模の階層構造（メガ/ミドル/マイクロ3層）
   3. UMAP空間の超領域分析（座標付き、🅰🅱🅲命名、各超領域に2-3段落）
   4. 超領域間ブリッジの戦略的分析（最低3つ）
   5. ホワイトスペース分析（最低2つの空白地帯）
   6. バリューチェーン分析（最低2つの技術連鎖）
   7. 競争構造分析（日本vs海外の超領域別支配構造）
   8. 統合的戦略インサイト（3つ以上、命名付き）
   9. クロスモジュール検証
   10. ミクロ分析A: 超領域別の代表特許（各超領域から2-3件、合計15件以上）
   11. ミクロ分析B: 主要出願人の技術戦略プロファイル（5社以上）
   - **最低200行**。表やリストだけでなく、段落テキストが分析の主体であること
4. `wc -l reports/saturnv_deep_dive.typ` で確認する

**Step 2: Explorer deep_dive**（Explorerデータがある場合は必須）
1. `capcom_schema/exemplars/explorer_exemplar.typ` を読む — **exemplarを読まずに書き始めてはならない**。コメント内の `required_sections`（11セクション）を確認する
2. Evidence JSON（ev*_explorer.json）+ `prompts/exp_global_insight.md` を読む
3. `reports/explorer_deep_dive.typ` を生成する。**以下の11セクション全てが必須**:
   1. ネットワーク全体像（密度・3層構造）
   2. コミュニティ全件詳細（各コミュニティに命名・メンバー・ハブ・共起回数）
   3. ブリッジエッジの偏在分析
   4. 成長率×中心性の4象限分析（各象限を個別に節立て）
   5. ボトルネック分析
   6. 情報フロー分析
   7. トレンド時系列分析（急上昇/急減少の詳細）
   8. 統合的戦略インサイト（3つ以上、命名付き）
   9. クロスモジュール検証
   10. ミクロ分析A: コミュニティ別の代表特許（各コミュニティから1-2件）
   11. ミクロ分析B: 成長/衰退キーワードに対応する企業の戦略分析
   - **最低200行**。表やリストだけでなく、段落テキストが分析の主体であること
4. `wc -l reports/explorer_deep_dive.typ` で確認する

**Step 3: MEGA deep_dive**（MEGAデータがある場合は必須）
1. `capcom_schema/exemplars/mega_exemplar.typ` を読む — **exemplarを読まずに書き始めてはならない**
2. Evidence JSON（ev*_mega.json）+ `prompts/mega_pulse_insight.md` を読む
3. `reports/mega_deep_dive.typ` を生成する。**以下の9セクション全てが必須**:
   1. 4象限の全体構造（象限別企業数・件数分布、象限間の力学）
   2. リーダー象限の詳細（各社のCAGR・活動量・総件数、成長ドライバー）
   3. 新興・高成長企業の分析（高CAGRの背景、リーダー昇格可能性）
   4. 衰退リスク企業の分析（衰退原因の推定、復活可能性）
   5. 成熟・既存勢力の分析（安定出願企業の技術的特徴）
   6. 業種別・国籍別の競争構造
   7. 象限遷移予測と市場シナリオ
   8. ミクロ分析A: 象限別代表特許（各象限から3-5件、合計15件以上）
   9. ミクロ分析B: 上位5社の個別戦略プロファイル
   - **最低120行**
4. `wc -l reports/mega_deep_dive.typ` で確認する

**Step 4: ATLAS deep_dive**（ATLASデータがある場合は必須）
1. `capcom_schema/exemplars/atlas_exemplar.typ` を読む — **exemplarを読まずに書き始めてはならない**
2. Evidence JSON（ev*_atlas.json）+ `prompts/atlas_*_insight.md` を読む
3. `reports/atlas_deep_dive.typ` を生成する。**以下の9セクション全てが必須**:
   1. 出願トレンドの時系列読解（3-4期区分、各期の特徴と変曲点）
   2. 成長率分析（CAGR解釈、直近の加速/減速パターン）
   3. 技術ライフサイクルステージ判定（現在位置と根拠）
   4. 競争構造の評価（HHI、上位N社集中度、参入障壁）
   5. 出願人ランキングの戦略分析（上位10社の特徴と役割）
   6. IPC/技術領域の多様性評価
   7. 市場シナリオと示唆
   8. ミクロ分析A: ライフサイクル各段階の象徴特許（各段階2-3件）
   9. ミクロ分析B: 上位5社の出願パターンと戦略プロファイル
   - **最低120行**
4. `wc -l reports/atlas_deep_dive.typ` で確認する

**Step 5: CORE deep_dive**（COREデータがある場合は必須）
1. exemplarなし。Saturn V/Explorer/MEGA/ATLASのexemplarの文体・深さを参考にする
2. Evidence JSON + `prompts/core_matrix_insight*.md` を読む
3. `reports/core_deep_dive.typ` を生成する。**以下の7セクション全てが必須**:
   1. マトリクスの全体構造（最大セル、空白セル、その他比率の分析）
   2. 技術×課題マトリクスの重点セル分析（上位5セルを各2段落で解説）
   3. 解決手段×課題マトリクスの分析
   4. 技術課題のギャップ分析（空白セル・低密度セルの戦略的意味）
   5. 「その他」カテゴリの分析（未分類特許の技術的特徴の推定）
   6. ミクロ分析A: 重点セルの代表特許（上位3セルから各3件）
   7. ミクロ分析B: 技術×出願人の競争構造（主要出願人がどのセルに集中しているか）
   - **最低80行**
4. `wc -l reports/core_deep_dive.typ` で確認する

**Step 6: CREW deep_dive**（CREWデータがある場合のみ。なければスキップ可）
- exemplarなし。最低60行

**Phase 5a 完了チェック**: 以下のコマンドを実行し、結果を表示すること。
```bash
echo "=== Phase 5a Completion Check ===" && ls -la reports/*_deep_dive.typ && wc -l reports/*_deep_dive.typ && echo "=== End Check ==="
```
**合格条件**: `reports/` に最低4つの `*_deep_dive.typ` が存在し（Saturn V + Explorer + MEGA + ATLAS）、各ファイルが上記の最低行数を満たしていること。不合格の場合、不足モジュールを生成してから Phase 5b に進むこと。

#### Phase 5b: レポート統合（report.typ生成）

**前提条件**: `reports/` に最低4つの `*_deep_dive.typ` が存在すること。

**手順**:
1. `ls reports/*_deep_dive.typ` でファイル存在を確認する（**4つ未満ならPhase 5aに戻る**）
2. `analysis/patent_citation.md` セクション2-3を読む（引用書式の確認）
3. Phase 5aで生成した全deep_diveファイルを読む
4. `report.typ` を以下の構造で生成する（→ セクション7参照）:

```
#import "report_style.typ": *
#show: apollo-report.with(...)
#outline(...)

= エグゼクティブサマリー     ← 全deep_diveの統合要約
== KPIダッシュボード          ← grid + kpi-card

= ATLAS: 基本統計分析         ← atlas_deep_dive.typ の全文コピー（見出し=→==に調整）
= CORE: 技術課題マトリクス    ← core_deep_dive.typ の全文コピー
= Saturn V: AIランドスケープ  ← saturnv_deep_dive.typ の全文コピー
= MEGA: 出願人動態分析        ← mega_deep_dive.typ の全文コピー
= Explorer: 共起ネットワーク  ← explorer_deep_dive.typ の全文コピー
= CREW: ネットワーク分析      ← crew_deep_dive.typ があればコピー
= NEBULA: マクロ環境分析      ← Evidenceから直接執筆（deep_diveなし）
= クロスモジュール統合分析    ← 複数deep_diveの横断洞察
= 戦略的提言                 ← 全分析を踏まえた提言
= 付録
```

5. **⚠️ 最重要ルール — deep_diveの全文コピー**:
   - deep_dive.typの内容をreport.typにコピーする際、**要約・圧縮・省略は一切禁止**
   - 全セクション・全段落・全テーブルをそのまま転記する
   - 許可される変更: (1) 見出しレベル調整（`==`→`===`等） (2) 冒頭の`#import`削除（report.typで1回だけimport） (3) ヘッダ/フッタコメント削除のみ
   - deep_dive.typが200行なら、report.typの対応章もほぼ200行であるべき
6. 執筆時の追加ルール:
   - 全evidence-boxに**データソースマーカー**を付与する（→ `analysis/common_framework.md` セクション5）
   - スナップショット画像がある場合、`#snapshot-figure("../snapshots/voyager_evN_0.png", caption: "説明")` で挿入する
   - **クロスモジュール統合分析章**: 複数のdeep_diveを横断する洞察を新規執筆する（→ `analysis/cross_module.md`）
   - エグゼクティブサマリーとMission Objectiveへの回答を冒頭に配置する

#### Phase 6: 品質検証
1. **deep_dive存在チェック**: `ls reports/*_deep_dive.typ && wc -l reports/*_deep_dive.typ` を実行する。deep_diveが4つ未満、または各ファイルの行数が不足している場合は**Phase 5aに戻る**
2. `analysis/common_framework.md` セクション4の品質チェックリストを開く
3. 以下の**必須10項目**を全て確認する:
   - [ ] **全モジュールdeep_dive**: `reports/` に最低4つの `*_deep_dive.typ` が存在するか（Saturn V, Explorer, MEGA, ATLAS）。各ファイルの最低行数（Saturn V 200行, Explorer 200行, MEGA 120行, ATLAS 120行, CORE 80行）を満たしているか
   - [ ] **ミクロ分析**: 全deep_diveにミクロ分析A（代表特許引用）とミクロ分析B（企業戦略プロファイル）が含まれているか。代表特許は公開番号・タイトル・出願人の3点を含む形式で引用されているか
   - [ ] **情報ロスチェック**: report.typの各モジュール章の行数が、対応するdeep_dive.typの行数の90%以上であるか（`wc -l` で比較）
   - [ ] 数値根拠: 全主張に具体的数値が含まれているか
   - [ ] 代表特許引用: 各deep_diveのミクロ分析Aで合計15件以上の代表特許が引用されているか
   - [ ] クロスモジュール分析: 最低2パターン実施されているか
   - [ ] 事実と推論の分離: 4層モデルが明確に区別されているか
   - [ ] データソース明示: 具体的なモジュール名・分析手法名を含むマーカーが付与されているか
   - [ ] スナップショット画像: 各Evidence/マップ分析に対応する画像が挿入されているか
   - [ ] AIインサイト反映: prompts/から得た深い分析がレポートに反映されているか
4. 不合格項目があれば、該当セクションを修正する
5. 推奨項目（可視化読解/矛盾の指摘/Mission Objective回答/提言の具体性/Evidence網羅性）も確認する

## 3. モジュール一覧

| モジュール | JSON ファイル | 概要 | スキーマ |
|-----------|-------------|------|---------|
| ATLAS | atlas_statistics.json | 時系列推移、ランキング、ライフサイクル分析 | `references/atlas_schema.md` |
| CORE | core_classification.json | ルールベース特許分類 | `references/core_schema.md` |
| Saturn V | saturnv_clusters.json, saturnv_drilldown.json | AIクラスタリング (TELESCOPE/PROBE) | `references/saturnv_schema.md` |
| MEGA | mega_momentum.json, mega_drilldown.json | 動態分析 (CAGR x 活動量 4象限) | `references/mega_schema.md` |
| Explorer | explorer_global_network.json, explorer_trend.json, explorer_dominance.json | キーワード共起ネットワーク | `references/explorer_schema.md` |
| CREW | crew_network.json | 発明者/出願人ネットワーク (要約版) | `references/crew_schema.md` |
| EAGLE | eagle_clusters.json | 探索的ランドスケープ (手動クラスタリング) | `references/eagle_schema.md` |
| NEBULA | nebula_hype_cycle.json, nebula_macro_events.json | 非特許文献統合・環境分析 | `references/nebula_schema.md` |
| VOYAGER | voyager/mission.json, evidence/, context.json | 戦略レポート用データパッケージ | `references/voyager_schema.md` |

**スキーマ参照ルール**: `references/` のスキーマファイルは、そのモジュールのJSONを実際に読む直前に参照する。全スキーマの一括読み込みは禁止。例えば、Saturn VのJSONを読む場合のみ `references/saturnv_schema.md` を参照する。

## 4. patents.csv 仕様

全特許データのCSVファイル。CAPCOMセッション開始時に基本版が出力され、Saturn V / EAGLE 実行後にカラムが追加更新される。

⚠️ **サイズ警告**: patents.csv は要約（abstract）全文を含むため、1,000件で1MB以上になる。**絶対に全量読み込み（`cat`, `read`, `print(df)`）しないこと。**

### 推奨アクセスパターン
```python
import pandas as pd
df = pd.read_csv('data/patents.csv')

# OK: カラム構成と行数を確認
print(df.columns.tolist())
print(len(df))

# OK: 条件検索で必要な行と必要なカラムだけ取得
target = df[df['cluster'] == 3][['title', 'applicant_main', 'year']].head(20)

# OK: 集計
df.groupby('applicant_main').size().sort_values(ascending=False).head(10)

# NG（禁止）: 全量表示 — コンテキスト溢れの原因
# print(df)
# print(df.to_string())
# df.head(100)  ← 100行でも要約含むと巨大
```

### 基本カラム（常に存在）
| カラム | 説明 |
|--------|------|
| title (※実カラム名はcol_mapに依存) | 特許タイトル |
| abstract (※同上) | 要約全文 |
| app_num (※同上) | 出願番号 |
| pub_number (※同上、任意) | 公開番号 |
| applicant_main | 主出願人（派生列） |
| inventor_main | 主発明者（派生列） |
| year | 出願年（派生列） |
| ipc_main_group | IPC主分類グループ（派生列） |

### Saturn V 実行後に追加
| カラム | 説明 |
|--------|------|
| cluster | クラスタID (整数、-1=ノイズ) |
| cluster_label | クラスタラベル文字列 |
| umap_x | UMAP X座標 |
| umap_y | UMAP Y座標 |

### EAGLE 実行後に追加（任意）
| カラム | 説明 |
|--------|------|
| eagle_cluster | EAGLEクラスタID (整数、-1=未分類) |

## 5. 分析の基本原則

レポート構造は Mission Objective に応じて自由に設計する。以下は守るべき原則。

1. **数値根拠**: 全ての主張に具体的な数値を含める（件数、割合、CAGR、HHI等）
2. **特許引用**: 代表特許を具体的に引用する（番号、タイトル、出願人）。`patents.csv` で個別特許を検索可能
3. **クロス検証**: 複数モジュールのデータを組み合わせて結論を補強する。最低2つのクロスモジュール分析パターン（→ `analysis/cross_module.md`）を実施すること
4. **事実と推論の分離**: データから直接読み取れる事実と、そこからの推論を明確に区別する。4層分析モデル（→ `analysis/common_framework.md` セクション1）を適用すること
5. **可視化参照**: Evidenceに対応するスナップショット画像がある場合は、必ず `#snapshot-figure()` でレポートに挿入する。テキストのみのEvidence参照では不十分
6. **AIインサイト活用**: `prompts/` に格納されたAIインサイトを必ず参照し、各マップ・チャートからの深い読み取り（技術的解釈・プレイヤー動態・構造的特徴等）をレポートに反映する。プロンプトに含まれるデータと分析指示は、外部LLM向けに構造化されたものだが、マップ読解のコンテキストとしてClaude Code自身も活用すべきである
7. **データソーストレーサビリティ**: 全ての数値・主張に具体的なモジュール名・分析手法名を含むデータソースマーカーを付与する（→ `analysis/common_framework.md` セクション5）。「マクロ統計データによると」等の抽象表現は禁止。「Saturn V TELESCOPE分析の結果」「Explorerの共起ネットワーク分析によると」等、具体的なモジュール名を明記すること
8. **Evidence網羅性**: Evidence全件を把握した上で優先順位を付ける。Mission Objectiveに直結するEvidenceを5-8件精読し、最低でもEvidence総数の半数以上を分析に活用する

## 5.5 分析ガイド (analysis/) と AIインサイト (prompts/)

references/ がデータの「読み方」（辞書）、analysis/ が「考え方・書き方」（分析手法）であるのに対し、prompts/ は「マップ・チャートからの読み取り結果」（AIが生成した分析用プロンプト＋データコンテキスト）を提供する。

### analysis/ ファイル一覧

| ファイル | 内容 | レポート生成フェーズ |
|---------|------|-----------------|
| `analysis/common_framework.md` | 4層分析モデル、数値根拠の書式、品質チェックリスト、データソース明示ルール | Phase 3開始時 + Phase 6 |
| `analysis/map_reading.md` | UMAP/共起NW/4象限/人的NW/ライフサイクルの読解手順 | Phase 3（各Evidence精読時に該当セクションのみ） |
| `analysis/cross_module.md` | 10種のクロスモジュール分析パターンと手順 | Phase 4（基本原則 + 選択パターンのみ） |
| `analysis/patent_citation.md` | patents.csvからの代表特許検索・引用書式・ハルシネーション防止 | Phase 5b（セクション2-3のみ） |

### exemplars/ ファイル一覧

| ファイル | 内容 | 使用フェーズ |
|---------|------|------------|
| `exemplars/saturnv_exemplar.typ` | Saturn V / EAGLE分析のお手本レポート（11セクション、ミクロ分析A/B含む） | Phase 5a Step 1 |
| `exemplars/explorer_exemplar.typ` | Explorer分析のお手本レポート（11セクション、ミクロ分析A/B含む） | Phase 5a Step 2 |
| `exemplars/mega_exemplar.typ` | MEGA PULSE分析のお手本レポート（9セクション、ミクロ分析A/B含む） | Phase 5a Step 3 |
| `exemplars/atlas_exemplar.typ` | ATLAS統計分析のお手本レポート（9セクション、ミクロ分析A/B含む） | Phase 5a Step 4 |

> **お手本の使い方**: exemplar は「どう書くか」を具体例で示す。抽象的な指示の代わりに、実際の高品質レポートを読み、同等のレベルで新しいデータについて書く。全exemplarはTypst形式（`.typ`）であり、`report_style.typ`の関数を使用している。CORE/CREW分析時は4つのexemplarの文体・深さ・構造を参考にする。

### prompts/ ファイルの位置づけ

`prompts/` には、APOLLOの各モジュールがユーザー操作時に生成したAIインサイト用プロンプトが格納されている。これらは元々外部LLM（ChatGPT等）に貼り付けて分析を依頼するために設計されたMarkdownファイルだが、以下の理由からレポート生成時にも活用する:

1. **マップの深い読み取りが含まれている**: 各可視化のデータ（クラスタ構成、ネットワーク指標、4象限配置等）がテキスト化されている
2. **代表特許の詳細が含まれている**: 番号・タイトル・出願人・要約がprompts/内に記載されている場合がある
3. **分析のコンテキストが豊富**: メタデータ（期間、母集団件数、前処理パラメータ等）が各ファイルに含まれている

### 段階的読み込みルール

**analysis/（全ファイルを一度に読まないこと）:**
1. Phase 3開始時: `common_framework.md` のみ読む
2. Phase 3のEvidence精読時: `map_reading.md` の**対象セクション**（例: "## 1. UMAP散布図" のみ）を読む。全セクション読み込み禁止
3. Phase 4: `cross_module.md` の**基本原則 + 使用するパターン**（例: P1, P4のみ）を読む。10パターン全て読む必要なし
4. Phase 5a（⚠️スキップ禁止）: 各モジュールのdeep_dive生成前に `exemplars/` から対応するお手本（`.typ`）を読む。**exemplarを読まずにdeep_diveを書き始めてはならない**。Step 1-4は各exemplarが必須、Step 5-6はexemplarなし
5. Phase 5b開始時: まず `ls reports/*_deep_dive.typ` で存在確認（4つ以上必要）。次に `patent_citation.md` のセクション2-3を読む

**prompts/（Mission Objective関連ファイルのみ読むこと）:**
1. Phase 2: `ls -la prompts/` でファイル一覧とサイズを確認する
2. Mission Objectiveに関連する3-5ファイルを選定する
3. 50KB以下のファイルは全量読み込み可。50KB超のファイルは部分読み込み（対象箇所のみ `grep` で検索）
4. `saturn_drill_insight.md`（最大220KB）と `crew_network_insight.md`（最大400KB）は**絶対に全量読み込みしない**。対象クラスタ名・対象人物名で `grep` して該当箇所のみ抽出する
5. `core_ai_assist_rules.md` は分類ルールの定義であり、通常のレポート生成では不要

## 6. データ解釈の共通ルール

### HHI（ハーフィンダール・ハーシュマン指数）
- < 0.15: 分散型（多数のプレイヤー）
- 0.15 ~ 0.25: 中程度の集中
- > 0.25: 高集中型（寡占）

### CAGR
- 形式: パーセント表記（例: +12.3%/年）
- 算出: 始点と終点の出願数から幾何平均成長率

### ネットワーク密度
- < 0.1: 疎なネットワーク
- 0.1 ~ 0.3: 中程度
- > 0.3: 密なネットワーク

### MEGA 4象限
- Quadrant I (高CAGR・高活動量): 成長期・注力領域
- Quadrant II (高CAGR・低活動量): 新興・ニッチ
- Quadrant III (低CAGR・低活動量): 衰退・撤退候補
- Quadrant IV (低CAGR・高活動量): 成熟・防衛的出願

### UMAP空間
- 近接するクラスタ: 技術的類似性が高い
- 離れたクラスタ: 異なる技術領域
- 注意: UMAPは距離の絶対値より相対的な近接関係が重要

### CREW ネットワーク（要約版）
- ノード: betweenness降順top50に限定
- エッジ: weight降順top200に限定
- コミュニティ: 各コミュニティのtop5メンバー + サイズ
- metadata内の `n_nodes_total` / `n_edges_total` で元データの全体規模を確認可能

### Explorer ネットワーク
- エッジ: weight降順top100に限定
- metadata内の `n_edges_total` で元データの全体規模を確認可能

## 7. レポート出力

### Typst PDF
1. `capcom_schema/templates/report_style.typ` を `reports/` にコピー
2. `report.typ` を生成（`#show: apollo-report.with(...)` で開始）
3. スナップショット画像は `#snapshot-figure("../snapshots/xxx.png", caption: "説明")` で挿入
4. テーブルは `#styled-table(columns: ..., header: ([...], [...]), ..body)` でBCG風スタイル適用
5. `typst compile --root ".." reports/report.typ reports/report.pdf`

**report.typ の基本構造:**
```typst
#import "report_style.typ": *

#show: apollo-report.with(
  title: "レポートタイトル",
  subtitle: "サブタイトル",
  date: "2026年XX月",
  author: "APOLLO CAPCOM Analysis",
)

#outline(title: [目次], indent: 1.5em, depth: 2)

= 見出し1
本文...

#evidence-box(1, "タイトル")[
  分析内容...
  #snapshot-figure("../snapshots/voyager_ev1_0.png", caption: "UMAP散布図")
]

#styled-table(
  columns: (auto, 1fr, auto),
  header: ([順位], [出願人], [件数]),
  [1], [企業A], [245],
)

#insight-box[重要な発見をハイライト]
```

**利用可能な関数:**
- `exec-summary[...]` — エグゼクティブサマリーボックス
- `kpi-card("ラベル", "値", note: "補足")` — KPIカード（grid内で横並び）
  - **⚠️ ドル記号の禁止**: kpi-card の value / テーブルセル `[]` 内で `$` や `\$` を使用禁止。通貨は「ドル」「USD」で表記する
    - ○ `kpi-card("市場規模", "63億ドル", ...)` / `[262B USD]`
    - × `kpi-card("市場規模", "63億\$", ...)` / `[$262B]`
- `evidence-box(番号, "タイトル")[...]` — Evidenceボックス（ページ跨ぎ対応）
- `insight-box[...]` — Key Insightボックス（ページ跨ぎ対応）
- `note-box[...]` — 注釈ボックス
- `snapshot-figure("パス", caption: "説明")` — スナップショット画像挿入
- `styled-table(columns: ..., header: (...), ..body)` — BCG風テーブル（ネイビーヘッダー+ゼブラストライプ）

**注意:**
- `report_style.typ` のフォント設定を変更しないこと（`#show: apollo-report.with(...)` が管理）
- `#set text(font: ...)` を report.typ に直接書かないこと
- 画像パスは `reports/` からの相対パス（`../snapshots/xxx.png`）
- typst compile に `--root ".."` を付けること（セッションルートを指定）
- 旧API（`#setup-page()` / `#setup-fonts()` / `#setup-headings()` / `#cover-page(...)`）は廃止済み

### python-pptx PPT
1. `capcom_schema/templates/slides.pptx` をテンプレートとして使用
2. python-pptx でスライドを追加・編集
3. `reports/presentation.pptx` に出力
