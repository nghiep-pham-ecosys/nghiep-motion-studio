// Five servers on a hash ring, drawn by code. The angles are the real places of the points "s1/0" to "s5/0" in hash_ring.py
// (one point per server, clockwise from the top). Build: typst compile --format png --ppi 240 ring.typ ring.png
#set page(width: 13.6cm, height: 7.4cm, margin: 0pt, fill: white)
#set text(font: ("Liberation Sans", "DejaVu Sans"), size: 12pt, fill: rgb("#1f2937"))
#let (cx, cy, r) = (4.2, 3.7, 2.5)
#let at(deg, k) = ((cx + k * calc.sin(deg * 1deg)) * 1cm, (cy - k * calc.cos(deg * 1deg)) * 1cm)
#let arc(from, to, c, w) = for d in range(int(from), int(to)) { place(line(start: at(d, r), end: at(d + 1.4, r), stroke: w + c)) }
#let old = rgb("#334155")
#let new = rgb("#f59e0b")
#arc(0, 360, rgb("#cbd5e1"), 6pt)
#arc(277, 303, new, 10pt)
#let server(deg, name, c) = {
  let (x, y) = at(deg, r)
  place(dx: x - 0.42cm, dy: y - 0.42cm, circle(radius: 0.42cm, fill: c, stroke: 2pt + white,
    align(center + horizon, text(fill: white, weight: "bold", name))))
}
#server(117.7, "s1", old)
#server(155.2, "s2", old)
#server(35.6, "s3", old)
#server(277.1, "s4", old)
#server(303.1, "s5", new)
#place(dx: 2.65cm, dy: 3.3cm, align(center)[clockwise\ to the next server])
#place(dx: 8.0cm, dy: 1.2cm, block(width: 5.2cm)[*A key* gets a place on the circle.\ It belongs to the next server, clockwise.])
#place(dx: 8.0cm, dy: 3.9cm, block(width: 5.2cm, text(fill: rgb("#b45309"))[*s5 joins.* It takes over only the orange part. Before, that part belonged to *s3*.]))
