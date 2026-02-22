# Saturn V スキーマ

## 対象ファイル
- `data/saturnv_clusters.json` (TELESCOPE)
- `data/saturnv_drilldown.json` (PROBE)

## モジュール概要
Saturn V はSBERT+UMAP+HDBSCANによるAI特許ランドスケープモジュール。
- **TELESCOPE**: 全特許の自動クラスタリング。技術領域の全体俯瞰を提供する。
- **PROBE**: 特定クラスタのドリルダウン分析。選択したクラスタ内部の細分化構造を明らかにする。

## JSONスキーマ

### TELESCOPE (`saturnv_clusters.json`)

#### metadata

| フィールド | 型 | 説明 |
|-----------|-----|------|
| `module` | string | 固定値 `"Saturn V"` |
| `mode` | string | 固定値 `"TELESCOPE"` |
| `n_clusters` | int | クラスタ数（ノイズクラスタ除く） |
| `noise_count` | int | ノイズに分類された特許数 |
| `total_patents` | int | 分析対象の全特許数 |

#### clusters（配列）

| フィールド | 型 | 説明 |
|-----------|-----|------|
| `cluster_id` | int | クラスタID（-1はノイズ） |
| `label` | string | ユーザー編集可能ラベル |
| `auto_label` | string | TF-IDF自動生成ラベル |
| `count` | int | クラスタ内の特許数 |
| `centroid` | [float, float] | UMAP 2D空間の重心座標 `[umap_x, umap_y]` |
| `tfidf_top_terms` | [string] | TF-IDFスコア上位10語のリスト |
| `representative_patents` | [string] | 代表特許の要約テキスト（各200文字以内） |

#### トップレベル

| フィールド | 型 | 説明 |
|-----------|-----|------|
| `spatial_context` | string | UMAP空間におけるクラスタ配置の自然言語記述 |

---

### PROBE (`saturnv_drilldown.json`)

#### metadata

| フィールド | 型 | 説明 |
|-----------|-----|------|
| `module` | string | 固定値 `"Saturn V"` |
| `mode` | string | 固定値 `"PROBE"` |
| `parent_cluster` | string | ドリルダウン元の親クラスタ名 |
| `n_clusters` | int | サブクラスタ数 |
| `total_patents` | int | 親クラスタ内の特許数 |

#### clusters（配列）

| フィールド | 型 | 説明 |
|-----------|-----|------|
| `cluster_id` | int | サブクラスタID |
| `label` | string | サブクラスタのラベル |
| `count` | int | サブクラスタ内の特許数 |
| `centroid` | [float, float] | UMAP 2D空間の重心座標 `[umap_x, umap_y]` |
| `representative_patents` | [string] | 代表特許の要約テキスト（各200文字以内） |

#### トップレベル

| フィールド | 型 | 説明 |
|-----------|-----|------|
| `spatial_context` | string | サブクラスタ間の空間配置の自然言語記述 |

## 解釈ガイドライン

- **クラスタID -1 はノイズ**: HDBSCANの密度閾値以下の小グループ。どのクラスタにも属さない特許群。ノイズ比率が高い場合、データの多様性が高いか、パラメータ調整が必要であることを示唆する。
- **centroid はUMAP 2D空間の重心座標**: 意味的に近いクラスタは座標上でも近接する。ただしUMAPの非線形変換により、距離の絶対値に厳密な意味はない。相対的な近接関係に着目すること。
- **representative_patents は200文字截断済み**: 要約テキストが途中で切れている場合がある。詳細な特許情報が必要な場合は `patents.csv` で公開番号等により検索可能。
- **spatial_context はクラスタ間の空間配置を自然言語で記述**: `utils_spatial.py` により生成される。クラスタ間の距離関係、密集度、孤立クラスタの有無などを含む。
- **label はユーザー編集可能**: EAGLEモジュール等でユーザーが手動で付与・修正したラベル。`auto_label` はTF-IDFスコアに基づく機械的な自動生成ラベルであり、TELESCOPEのみに存在する。

## レポートでの典型的な言及パターン

### 技術領域の俯瞰
- 「SBERT+HDBSCANにより**N個**の技術クラスタが自動識別された」
- 「最大クラスタは『{label}』（**X件**, 全体の**Y%**）であり、当該技術分野の中核領域を形成している」
- 「上位3クラスタで全体の**Z%**を占め、技術集中度が高い/低いことが確認された」

### クラスタ間関係の分析
- 「クラスタAとクラスタBはUMAP空間上で近接しており、技術的な関連性が示唆される」
- 「クラスタCは他クラスタから孤立した位置にあり、独自の技術領域を形成している」
- 「spatial_contextによれば、{空間配置の要約}」

### ノイズ比率の解釈
- 「ノイズ特許は**N件**（全体の**X%**）であり、既存クラスタに分類できない多様な技術が存在する」
- 「ノイズ比率が低い（**X%**以下）ことから、分析対象の技術分野は比較的均質であると考えられる」
- 「ノイズ比率が高い（**X%**超）場合、ニッチ技術や新興領域が含まれている可能性がある」

### PROBEドリルダウン分析
- 「親クラスタ『{parent_cluster}』をドリルダウンした結果、**N個**のサブクラスタが検出された」
- 「サブクラスタの分布から、当該技術領域内の細分化された研究テーマが明らかになった」
