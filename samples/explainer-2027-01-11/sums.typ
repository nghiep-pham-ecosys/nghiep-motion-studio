// How far the two sums miss each other, for every guessed vapour share. The two K-values are the ones in flash_split.expected.
// Build: typst compile --format png --ppi 220 sums.typ sums.png
#set page(width: 14cm, height: 7.4cm, margin: 0pt, fill: white)
#set text(font: ("Liberation Sans", "DejaVu Sans"), size: 11pt, fill: rgb("#1f2937"))
#let ink = rgb("#334155")
#let gas = rgb("#b45309")
#let liq = rgb("#2563eb")
#let red = rgb("#dc2626")
#let k = (1.560, 0.581) // benzene, toluene, at 345 K and 50 kPa
#let miss(p) = 100 * k.map(v => 0.5 * (v - 1) / (1 + p * (v - 1))).sum() // vapour sum minus liquid sum, in points
#let px(p) = 1.7cm + p * 11.5cm // guessed vapour share, 0 to 1
#let py(d) = 2.7cm - d * 0.185cm // points
#let seg(a, b, s) = place(line(start: a, end: b, stroke: s))
#seg((px(0), py(9)), (px(0), py(-19)), 1.5pt + ink)
#seg((px(0), py(0)), (px(1), py(0)), 1.5pt + ink)
#for d in (5, -5, -10, -15) { place(dx: 0.75cm, dy: py(d) - 0.18cm, box(width: 0.75cm, align(right)[#if d > 0 [+]#d])) }
#place(dx: 0.75cm, dy: py(0) - 0.18cm, box(width: 0.75cm, align(right)[0]))
#for p in (0.25, 0.5, 0.75, 1) { seg((px(p), py(0)), (px(p), py(0) + 0.12cm), 1.5pt + ink) }
#for p in (0, 0.25, 0.5, 0.75, 1) { place(dx: px(p) - 0.7cm, dy: 6.35cm, box(width: 1.4cm, align(center)[#calc.round(100 * p) %])) }
#place(dx: 4.9cm, dy: 6.85cm)[guess: this much of the feed is vapour]
#place(dx: 0.25cm, dy: 0.2cm)[vapour sum minus liquid sum, in points]
#place(curve(stroke: 3pt + ink, curve.move((px(0), py(miss(0)))),
  ..range(1, 51).map(n => curve.line((px(n / 50), py(miss(n / 50)))))))
#let dot(p, r, c) = place(dx: px(p) - r, dy: py(miss(p)) - r, circle(radius: r, fill: c))
#dot(0.25, 0.13cm, gas)
#dot(0.5, 0.13cm, liq)
#dot(0.3026, 0.18cm, red)
#place(dx: px(0.36), dy: 1.05cm, text(fill: red)[*30.3 %: both add up to 100 %*])
#seg((px(0.355), 1.42cm), (px(0.312), py(0) - 0.25cm), 1.5pt + red)
#place(dx: px(0.03), dy: 3.35cm, text(fill: gas)[*too little vapour:*\ *guess more*])
#place(dx: px(0.6), dy: 3.0cm, text(fill: liq)[*too much vapour: guess less*])
