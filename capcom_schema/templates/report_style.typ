// ==================================================================
// report_style.typ — APOLLO CAPCOM レポート共通スタイル
// コンサルレポート風デザイン（McKinsey/BCG調）
// ==================================================================

// --- カラーパレット ---
#let color-navy = rgb("#1B2A4A")
#let color-blue = rgb("#2E5090")
#let color-accent = rgb("#3B7DD8")
#let color-light-blue = rgb("#E8F0FE")
#let color-dark-gray = rgb("#333333")
#let color-medium-gray = rgb("#666666")
#let color-light-gray = rgb("#F5F5F5")
#let color-border = rgb("#DDDDDD")
#let color-zebra = rgb("#F8F9FA")

// ==================================================================
// メインテンプレート関数
// #show: apollo-report.with(...) で全設定をドキュメント全体に適用
// ==================================================================
#let apollo-report(
  title: "",
  subtitle: "",
  date: "",
  author: "APOLLO CAPCOM",
  body,
) = {
  // --- フォント設定（日本語対応）---
  // show/set ルールはこの関数内で定義すると body 全体に伝播する
  set text(
    font: ("Hiragino Sans", "Hiragino Kaku Gothic ProN", "BIZ UDGothic", "Noto Sans JP", "Meiryo", "sans-serif"),
    size: 10pt,
    fill: color-dark-gray,
    lang: "ja",
  )

  // --- ページ設定 ---
  set page(
    paper: "a4",
    margin: (top: 2.5cm, bottom: 2.5cm, left: 2.5cm, right: 2.5cm),
    header: context {
      if counter(page).get().first() > 1 {
        set text(size: 8pt, fill: color-medium-gray)
        grid(
          columns: (1fr, 1fr),
          align(left)[APOLLO CAPCOM Report],
          align(right)[#counter(page).display()],
        )
        line(length: 100%, stroke: 0.5pt + color-border)
      }
    },
  )

  // --- 段落設定 ---
  set par(leading: 0.8em, justify: true)

  // --- 見出しスタイル ---
  show heading.where(level: 1): it => {
    pagebreak(weak: true)
    v(1cm)
    block(width: 100%)[
      #line(length: 100%, stroke: 2pt + color-navy)
      #v(0.3cm)
      #text(size: 20pt, weight: "bold", fill: color-navy)[#it.body]
      #v(0.5cm)
    ]
  }
  show heading.where(level: 2): it => {
    v(0.5cm)
    block(width: 100%)[
      #text(size: 14pt, weight: "bold", fill: color-blue)[#it.body]
      #line(length: 60%, stroke: 1pt + color-accent)
      #v(0.3cm)
    ]
  }
  show heading.where(level: 3): it => {
    v(0.3cm)
    text(size: 12pt, weight: "bold", fill: color-dark-gray)[#it.body]
    v(0.2cm)
  }

  // --- テーブルのデフォルトスタイル ---
  set table(stroke: none)
  show table: set text(size: 9pt)

  // --- カバーページ ---
  {
    set page(margin: 0pt)
    block(
      width: 100%,
      height: 100%,
      fill: color-navy,
    )[
      #align(center + horizon)[
        #block(width: 80%)[
          #v(2cm)
          #line(length: 40%, stroke: 2pt + white)
          #v(1cm)
          #text(size: 32pt, weight: "bold", fill: white)[#title]
          #v(0.5cm)
          #text(size: 16pt, fill: rgb("#AABBDD"))[#subtitle]
          #v(2cm)
          #line(length: 40%, stroke: 2pt + white)
          #v(1cm)
          #text(size: 11pt, fill: rgb("#8899BB"))[
            #author \
            #date
          ]
        ]
      ]
    ]
  }

  // --- 本文 ---
  body
}

// ==================================================================
// ユーティリティ関数
// ==================================================================

// --- エグゼクティブサマリーボックス ---
#let exec-summary(body) = {
  block(
    width: 100%,
    inset: 1.2em,
    radius: 4pt,
    fill: color-light-blue,
    stroke: 1pt + color-accent,
  )[
    #text(size: 11pt, weight: "bold", fill: color-navy)[Executive Summary]
    #v(0.3cm)
    #text(size: 10pt)[#body]
  ]
}

// --- KPIカード（改善版：左辺アクセント + 大きい数値） ---
#let kpi-card(label, value, note: none) = {
  block(
    width: 100%,
    inset: 0.8em,
    radius: 4pt,
    fill: color-light-gray,
    stroke: (left: 3pt + color-accent, rest: 1pt + color-border),
  )[
    #text(size: 8pt, fill: color-medium-gray, weight: "bold")[#label]
    #v(0.15cm)
    #text(size: 24pt, weight: "bold", fill: color-navy, value)
    #if note != none {
      v(0.1cm)
      text(size: 8pt, fill: color-medium-gray)[#note]
    }
  ]
}

// --- Evidenceボックス（breakable対応） ---
#let evidence-box(ev-num, title, body) = {
  block(
    width: 100%,
    inset: 1em,
    radius: 4pt,
    stroke: 1pt + color-border,
    breakable: true,
  )[
    #grid(
      columns: (auto, 1fr),
      gutter: 0.8em,
      block(
        inset: 0.4em,
        radius: 2pt,
        fill: color-blue,
      )[
        #text(size: 9pt, weight: "bold", fill: white)[Evidence #ev-num]
      ],
      text(size: 11pt, weight: "bold", fill: color-dark-gray)[#title],
    )
    #v(0.3cm)
    #body
  ]
}

// --- インサイトボックス（breakable対応） ---
#let insight-box(body) = {
  block(
    width: 100%,
    inset: 1em,
    radius: 4pt,
    fill: rgb("#FFF8E1"),
    stroke: 1pt + rgb("#FFC107"),
    breakable: true,
  )[
    #text(size: 9pt, weight: "bold", fill: rgb("#F57F17"))[💡 Key Insight]
    #v(0.2cm)
    #body
  ]
}

// --- 注釈ボックス ---
#let note-box(body) = {
  block(
    width: 100%,
    inset: 0.8em,
    radius: 4pt,
    fill: color-light-gray,
    stroke: (left: 3pt + color-accent),
  )[
    #text(size: 9pt)[#body]
  ]
}

// --- スナップショット画像挿入 ---
#let snapshot-figure(path, caption: none) = {
  figure(
    image(path, width: 100%),
    caption: if caption != none { text(size: 8pt)[#caption] },
  )
}

// --- BCG風スタイルテーブル ---
// 使い方:
//   #styled-table(
//     columns: (1fr, 2fr, 1fr),
//     header: ([順位], [出願人], [件数]),
//     [1], [トヨタ自動車], [245],
//     [2], [本田技研工業], [198],
//   )
#let styled-table(columns: auto, header: (), align: auto, ..rows) = {
  let header-cells = header.map(h =>
    table.cell(fill: color-navy)[
      #text(size: 9pt, weight: "bold", fill: white)[#h]
    ]
  )
  let body-cells = rows.pos()

  table(
    columns: columns,
    align: if align != auto { align } else { left },
    inset: 0.6em,
    stroke: (x, y) => {
      if y == 0 {
        // ヘッダー下に太線
        (bottom: 2pt + color-navy)
      } else {
        // ボディ行は薄い下線のみ
        (bottom: 0.5pt + color-border)
      }
    },
    fill: (x, y) => {
      if y == 0 { color-navy }
      else if calc.rem(y, 2) == 0 { color-zebra }
      else { white }
    },
    table.header(..header-cells),
    ..body-cells,
  )
}
