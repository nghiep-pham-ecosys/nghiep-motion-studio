// The drum picture of this video, drawn by code. Build: typst compile --format png --ppi 240 drum.typ drum.png
#set page(width: 13.6cm, height: 6.3cm, margin: 0pt, fill: white)
#set text(font: ("Liberation Sans", "DejaVu Sans"), size: 11pt, fill: rgb("#1f2937"))
#let steel = rgb("#334155")
#let gas = rgb("#f59e0b")
#let liq = rgb("#2563eb")
#let arrow(x1, y1, x2, y2, c) = {
  place(line(start: (x1, y1), end: (x2, y2), stroke: 3pt + c))
  let up = y2 < y1
  let flat = y1 == y2
  if flat { place(polygon(fill: c, (x2, y2 - 0.17cm), (x2, y2 + 0.17cm), (x2 + 0.3cm, y2))) }
  else if up { place(polygon(fill: c, (x2 - 0.17cm, y2), (x2 + 0.17cm, y2), (x2, y2 - 0.3cm))) }
  else { place(polygon(fill: c, (x2 - 0.17cm, y2), (x2 + 0.17cm, y2), (x2, y2 + 0.3cm))) }
}
#place(dx: 5.8cm, dy: 1.0cm, rect(width: 2cm, height: 4.3cm, radius: 0.5cm, stroke: 3pt + steel, fill: rgb("#f8fafc")))
#place(dx: 5.86cm, dy: 3.9cm, rect(width: 1.88cm, height: 1.34cm, radius: (bottom: 0.45cm), fill: rgb("#93c5fd")))
#place(dx: 5.86cm, dy: 1.45cm, rect(width: 1.88cm, height: 0.22cm, fill: rgb("#cbd5e1")))
#arrow(3.4cm, 3.2cm, 5.4cm, 3.2cm, steel)
#arrow(6.8cm, 0.95cm, 6.8cm, 0.45cm, gas)
#arrow(6.8cm, 5.35cm, 6.8cm, 5.8cm, liq)
#arrow(6.3cm, 3.5cm, 6.3cm, 2.2cm, gas)
#for (x, y) in ((6.9, 2.1), (7.2, 2.6), (6.85, 3.0), (7.3, 3.3), (7.05, 3.65)) {
  place(dx: x * 1cm, dy: y * 1cm, circle(radius: 0.08cm, fill: liq))
}
#place(dx: 1.0cm, dy: 2.95cm)[*gas + liquid*]
#place(dx: 7.3cm, dy: 0.3cm, text(fill: rgb("#b45309"))[*gas out*])
#place(dx: 7.3cm, dy: 5.6cm, text(fill: liq)[*liquid out*])
#place(dx: 8.3cm, dy: 1.4cm)[mesh pad: last drops]
#place(dx: 8.3cm, dy: 2.5cm)[gas goes up, drops fall down]
#place(dx: 8.3cm, dy: 4.35cm)[liquid waits here]
