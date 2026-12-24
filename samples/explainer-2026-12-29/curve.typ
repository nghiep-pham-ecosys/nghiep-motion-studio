// The curve of this video, drawn from curve_points.csv. Build (the second picture adds the two walls):
//   typst compile --format png --ppi 220 curve.typ curve.png
//   typst compile --format png --ppi 220 --input walls=1 curve.typ walls.png
#let walls = sys.inputs.at("walls", default: "") == "1"
#set page(width: 14cm, height: 7.4cm, margin: 0pt, fill: white)
#set text(font: ("Liberation Sans", "DejaVu Sans"), size: 11pt, fill: rgb("#1f2937"))
#let ink = rgb("#334155")
#let blue = rgb("#2563eb")
#let red = rgb("#dc2626")
#let px(f) = 1.6cm + (f - 0.8) * 2.85cm // R / R_min from 0.8 to 5
#let py(n) = 6.1cm - n * 0.108cm // stages from 0 to 50
#let rows = csv("curve_points.csv").map(r => (float(r.at(0)), float(r.at(1)))).filter(r => r.at(1) < 50)
#place(line(start: (px(0.8), py(0)), end: (px(5), py(0)), stroke: 1.5pt + ink))
#place(line(start: (px(0.8), py(0)), end: (px(0.8), py(50)), stroke: 1.5pt + ink))
#for n in (10, 20, 30, 40, 50) { place(dx: 0.95cm, dy: py(n) - 0.18cm)[#n] }
#for f in (1, 2, 3, 4) { place(dx: px(f) - 0.1cm, dy: 6.25cm)[#f] }
#place(dx: 4.9cm, dy: 6.8cm)[reflux, in multiples of the minimum]
#place(dx: 0.3cm, dy: 0.1cm)[stages]
#if walls {
  place(line(start: (px(1), py(0)), end: (px(1), py(50)), stroke: (paint: red, thickness: 2.5pt, dash: "dashed")))
  place(line(start: (px(0.8), py(13.26)), end: (px(5), py(13.26)), stroke: (paint: red, thickness: 2.5pt, dash: "dashed")))
  place(dx: px(1.5), dy: py(48), text(fill: red)[*wall: the reflux must stay above 1.94*])
  place(dx: px(1.5), dy: py(11), text(fill: red)[*floor: never fewer than 13.26 stages*])
}
#place(curve(stroke: 3pt + blue, curve.move((px(rows.at(0).at(0)), py(rows.at(0).at(1)))),
  ..rows.slice(1).map(r => curve.line((px(r.at(0)), py(r.at(1)))))))
#let dot(f, n, label) = {
  place(dx: px(f) - 0.12cm, dy: py(n) - 0.12cm, circle(radius: 0.12cm, fill: ink))
  place(dx: px(f) + 0.25cm, dy: py(n) - 0.45cm)[*#label*]
}
#dot(1.05, 37.98, "38 stages")
#dot(1.5, 23.62, "24 stages")
#dot(3, 17.04, "17 stages")
