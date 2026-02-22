# PPTスライドテンプレート仕様

python-pptxでスライドを生成する際の仕様書。
`pip install python-pptx` が必要。

## スライドサイズ
- ワイドスクリーン: 13.333 x 7.5 インチ (16:9)

## カラーパレット
| 名前 | RGB | 用途 |
|------|-----|------|
| Navy | #1B2A4A | タイトルスライド背景、見出し |
| Blue | #2E5090 | セクションヘッダー背景 |
| Accent | #3B7DD8 | アクセント、ハイライト |
| Dark Gray | #333333 | 本文テキスト |
| Medium Gray | #666666 | サブテキスト |
| Light Gray | #F5F5F5 | 背景塗り |
| White | #FFFFFF | テキスト（暗い背景上） |

## スライドタイプ

### 1. タイトルスライド
- 背景: Navy (#1B2A4A)
- タイトル: 40pt、Bold、白、左揃え (x=1.5", y=2.0")
- サブタイトル: 20pt、#AABBDD (x=1.5", y=4.2")
- 日付/著者: 12pt、#8899BB (x=1.5", y=5.5")

### 2. セクションヘッダー
- 背景: Blue (#2E5090)
- セクションタイトル: 32pt、Bold、白、左揃え (x=1.5", y=3.0")

### 3. コンテンツスライド
- 背景: 白
- スライドタイトル: 24pt、Bold、Navy (x=0.8", y=0.4")
- コンテンツエリア: 14pt、Dark Gray (x=0.8", y=1.5", w=11.5", h=5.2")
- フッターライン: Navy、高さ0.03" (y=6.9")

### 4. KPIスライド（2-4カラム）
- コンテンツスライドベース
- gridレイアウト: 均等分割カラム
- 各カード: Light Gray背景、ラベル(8pt)+数値(28pt Bold Navy)+注釈(8pt)

### 5. 画像スライド
- コンテンツスライドベース
- 画像: `add_picture()` で挿入、幅は最大11"
- キャプション: 9pt、Medium Gray

## 生成コード例

```python
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

# ブランクレイアウトを使用
blank = prs.slide_layouts[6]

# タイトルスライド
slide = prs.slides.add_slide(blank)
bg = slide.background.fill
bg.solid()
bg.fore_color.rgb = RGBColor(0x1B, 0x2A, 0x4A)

txBox = slide.shapes.add_textbox(Inches(1.5), Inches(2.0), Inches(10), Inches(2))
p = txBox.text_frame.paragraphs[0]
p.text = "レポートタイトル"
p.font.size = Pt(40)
p.font.bold = True
p.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

# ... コンテンツスライドを追加 ...

prs.save("reports/presentation.pptx")
```

## 出力先
`reports/presentation.pptx`
