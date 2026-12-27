// The recycle loop of this video, drawn by code. Build: typst compile --format png --ppi 240 loop.typ loop.png
#set page(width: 13.6cm, height: 6.3cm, margin: 0pt, fill: white)
#set text(font: ("Liberation Sans", "DejaVu Sans"), size: 11pt, fill: rgb("#1f2937"))
#let steel = rgb("#334155")
#let gas = rgb("#f59e0b")
#let liq = rgb("#2563eb")
#let seg(x1, y1, x2, y2, c) = place(line(start: (x1 * 1cm, y1 * 1cm), end: (x2 * 1cm, y2 * 1cm), stroke: 3pt + c))
#let right(x, y, c) = place(polygon(fill: c, (x * 1cm, (y - 0.17) * 1cm), (x * 1cm, (y + 0.17) * 1cm), ((x + 0.3) * 1cm, y * 1cm)))
#let down(x, y, c) = place(polygon(fill: c, ((x - 0.17) * 1cm, y * 1cm), ((x + 0.17) * 1cm, y * 1cm), (x * 1cm, (y + 0.3) * 1cm)))
#let unit(x, y, w, h, body) = place(dx: x * 1cm, dy: y * 1cm, rect(width: w * 1cm, height: h * 1cm, radius: 0.25cm,
  stroke: 3pt + steel, fill: rgb("#f8fafc"), align(center + horizon, body)))
#seg(0.5, 3.6, 1.9, 3.6, steel)
#right(1.9, 3.6, steel)
#seg(3.5, 3.6, 4.5, 3.6, steel)
#right(4.5, 3.6, steel)
#seg(7.2, 3.6, 8.2, 3.6, steel)
#right(8.2, 3.6, steel)
#seg(9.4, 2.4, 9.4, 1.1, gas)
#seg(2.85, 1.1, 11.4, 1.1, gas)
#right(11.4, 1.1, gas)
#seg(2.85, 1.1, 2.85, 2.8, gas)
#down(2.85, 2.8, gas)
#seg(9.4, 4.9, 9.4, 5.5, liq)
#seg(9.4, 5.5, 11.4, 5.5, liq)
#right(11.4, 5.5, liq)
#unit(2.2, 3.1, 1.3, 1.0)[mix]
#unit(4.8, 2.9, 2.4, 1.4)[*reactor*\ A → B]
#unit(8.5, 2.4, 1.8, 2.5)[*drum*]
#place(dx: 0.5cm, dy: 2.95cm)[*feed*]
#place(dx: 4.6cm, dy: 0.45cm, text(fill: rgb("#b45309"))[*vapour goes back (recycle)*])
#place(dx: 11.0cm, dy: 0.45cm, text(fill: rgb("#b45309"))[*purge*])
#place(dx: 10.6cm, dy: 4.85cm, text(fill: liq)[*liquid: product*])
