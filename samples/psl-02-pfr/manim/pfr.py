"""Manim scenes for episode 2 (PFR, mixer and splitter): the PFR balance, the profile along the tube, sizing, tanks in series.

Every number is computed from the formulas of process-sim-lab's PFR and CSTR units (X = 1 - exp(-Da),
X = Da / (1 + Da), X_N = 1 - (1 + Da / N)^-N) and matches a run of the units at commit 6c8aa2e. Text follows
MOTION_STUDIO_LANG (en or vi), colours the theme JSON at MOTION_STUDIO_THEME, and each scene paces itself to
MOTION_STUDIO_TARGET_S.
"""

import json
import math
import os

from manim import (
    DOWN, LEFT, RIGHT, UP, Axes, Create, DashedLine, FadeIn, GrowFromEdge, Rectangle, Scene, Text, VGroup, Write,
    config,
)

LANG = os.environ.get("MOTION_STUDIO_LANG", "en")
TEXT = {
    "en": {
        "balance": "Mole balance on a thin slice dV (steady state)",
        "slice": "in  =  out  +  reacted in the slice",
        "profile_title": "Fraction of A left, from inlet to outlet (Da = 5)",
        "position": "position along the reactor",
        "inlet": "inlet",
        "outlet": "outlet",
        "pfr": "PFR: falls along the tube",
        "cstr": "CSTR: one low value everywhere",
        "sizing_title": "Volume for a target conversion (k = 0.01 1/s, Q = 0.004 m³/s)",
        "series_title": "N equal CSTRs in series, total Da = 2",
        "tanks": "tanks",
    },
    "vi": {
        "balance": "Cân bằng mol trên một lát mỏng dV (trạng thái dừng)",
        "slice": "vào  =  ra  +  phản ứng trong lát",
        "profile_title": "Phần A còn lại, từ cửa vào tới cửa ra (Da = 5)",
        "position": "vị trí dọc thiết bị",
        "inlet": "cửa vào",
        "outlet": "cửa ra",
        "pfr": "PFR: giảm dần dọc ống",
        "cstr": "CSTR: một giá trị thấp ở mọi nơi",
        "sizing_title": "Thể tích cho độ chuyển hoá mục tiêu (k = 0,01 1/s, Q = 0,004 m³/s)",
        "series_title": "N bình CSTR nối tiếp, tổng Da = 2",
        "tanks": "bình",
    },
}[LANG if LANG in ("en", "vi") else "en"]


def num(value: float, fmt: str) -> str:
    """Format a number with the decimal mark of the language (comma in Vietnamese)."""
    text = format(value, fmt)
    return text.replace(".", ",") if LANG == "vi" else text


def theme():
    path = os.environ.get("MOTION_STUDIO_THEME")
    if path:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    return {"text": "#0f172a", "muted": "#475569", "accent": "#b45309",
            "palette": ["#0284c7", "#7c3aed", "#059669", "#db2777"], "font": "DejaVu Sans"}


def target_s(default: float) -> float:
    return float(os.environ.get("MOTION_STUDIO_TARGET_S", str(default)))


def hold(scene: Scene, used: float, target: float) -> None:
    scene.wait(max(target - used, 1 / config.frame_rate))


class Balance(Scene):
    """The slice balance written line by line, ending in F_A and X."""

    def construct(self):
        t, total = theme(), target_s(20)
        lines = [
            TEXT["slice"],
            "dF_A / dV  =  − k · C_A ,    C_A = F_A / Q",
            "dF_A / F_A  =  − (k / Q) · dV",
            "F_A  =  F_A0 · e^(−k·τ) ,    τ = V / Q",
            "X  =  1 − e^(−k·τ)  =  1 − e^(−Da)",
        ]
        title = Text(TEXT["balance"], font=t["font"], font_size=38, color=t["muted"]).to_edge(UP, buff=0.6)
        rows = VGroup(*[Text(s, font=t["font"], font_size=44, color=t["text"]) for s in lines])
        rows.arrange(DOWN, buff=0.45, aligned_edge=LEFT).next_to(title, DOWN, buff=0.6)
        rows.set_x(0)
        rows[-1].set_color(t["accent"])
        self.play(FadeIn(title), run_time=0.6)
        step = max((total * 0.75 - 0.6) / len(rows), 0.8)
        for row in rows:
            self.play(Write(row), run_time=step)
        hold(self, 0.6 + step * len(rows), total)


class Profile(Scene):
    """F_A / F_A0 along the reactor: e^(-Da z) for the PFR, a flat 1 / (1 + Da) for the CSTR."""

    def construct(self):
        t, total = theme(), target_s(25)
        da = 5.0
        pfr_color, cstr_color = t["palette"][1 % len(t["palette"])], t["palette"][0]
        axes = Axes(x_range=[0, 1, 0.25], y_range=[0, 1, 0.2], x_length=10.5, y_length=5.2, tips=False,
                    axis_config={"color": t["muted"]}, x_axis_config={"include_ticks": False}).shift(DOWN * 0.3 + RIGHT * 0.3)
        yl = VGroup(*[Text(num(y, ".1f"), font=t["font"], font_size=26, color=t["muted"]).next_to(axes.c2p(0, y), LEFT, buff=0.2)
                      for y in (0.2, 0.4, 0.6, 0.8, 1.0)])
        ends = VGroup(
            Text(TEXT["inlet"], font=t["font"], font_size=26, color=t["muted"]).next_to(axes.c2p(0, 0), DOWN, buff=0.2),
            Text(TEXT["outlet"], font=t["font"], font_size=26, color=t["muted"]).next_to(axes.c2p(1, 0), DOWN, buff=0.2),
            Text(TEXT["position"], font=t["font"], font_size=28, color=t["text"]).next_to(axes.c2p(0.5, 0), DOWN, buff=0.25),
        )
        title = Text(TEXT["profile_title"], font=t["font"], font_size=36, color=t["text"]).to_edge(UP, buff=0.4)
        pfr = axes.plot(lambda z: math.exp(-da * z), x_range=[0, 1], color=pfr_color, stroke_width=6)
        flat = 1 / (1 + da)
        cstr = DashedLine(axes.c2p(0, flat), axes.c2p(1, flat), color=cstr_color, stroke_width=6)
        key = VGroup(
            Text(TEXT["pfr"], font=t["font"], font_size=30, color=pfr_color),
            Text(TEXT["cstr"], font=t["font"], font_size=30, color=cstr_color),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.2).move_to(axes.c2p(0.62, 0.72))
        out_p = Text(num(math.exp(-da), ".4f"), font=t["font"], font_size=30, color=t["text"]).next_to(axes.c2p(1, math.exp(-da)), UP + LEFT, buff=0.1)
        out_c = Text(num(flat, ".3f"), font=t["font"], font_size=30, color=t["text"]).next_to(axes.c2p(1, flat), UP + LEFT, buff=0.1)
        self.play(Create(axes), FadeIn(yl), FadeIn(ends), FadeIn(title), run_time=1.2)
        draw = max(total * 0.3, 1.5)
        self.play(Create(pfr), FadeIn(key[0]), run_time=draw)
        self.play(Create(cstr), FadeIn(key[1]), run_time=draw)
        self.play(FadeIn(out_p), FadeIn(out_c), run_time=1.0)
        hold(self, 2.2 + 2 * draw, total)


class Sizing(Scene):
    """Volumes for X = 0.9 and 0.99: CSTR V = Q X / (k (1 - X)), PFR V = -Q ln(1 - X) / k."""

    def construct(self):
        t, total = theme(), target_s(20)
        k, q = 0.01, 0.004
        rows = []
        for x in (0.9, 0.99):
            rows.append((f"CSTR  X = {num(x, 'g')}", q * x / (1 - x) / k, t["palette"][0]))
            rows.append((f"PFR  X = {num(x, 'g')}", -q * math.log(1 - x) / k, t["palette"][1 % len(t["palette"])]))
        title = Text(TEXT["sizing_title"], font=t["font"], font_size=32, color=t["text"]).to_edge(UP, buff=0.5)
        vmax, width = 39.6, 9.0
        group = VGroup()
        bars = []
        for i, (label, volume, color) in enumerate(rows):
            y = 1.6 - i * 1.25
            name = Text(label, font=t["font"], font_size=30, color=t["text"]).move_to([-4.6, y, 0])
            length = max(width * volume / vmax, 0.06)
            bar = Rectangle(width=length, height=0.7, color=color, fill_color=color, fill_opacity=0.35, stroke_width=4)
            bar.move_to([-2.6 + length / 2, y, 0])
            value = Text(f"{num(volume, '.3g')} m³", font=t["font"], font_size=30, color=t["text"]).next_to(bar, RIGHT, buff=0.2)
            group.add(name)
            bars.append((bar, value))
        self.play(FadeIn(title), FadeIn(group), run_time=1.0)
        grow = max(total * 0.15, 0.8)
        for bar, value in bars:
            self.play(GrowFromEdge(bar, LEFT), FadeIn(value), run_time=grow)
        hold(self, 1.0 + 4 * grow, total)


class Series(Scene):
    """Conversion of N equal CSTRs in series (total Da = 2) against the PFR limit (bars drawn by hand, no LaTeX)."""

    def construct(self):
        t, total = theme(), target_s(20)
        da = 2.0
        ns = [1, 2, 3, 5, 10, 100]
        values = [1 - (1 + da / n) ** -n for n in ns]
        axes = Axes(x_range=[0, len(ns), 1], y_range=[0, 1, 0.2], x_length=10, y_length=5, tips=False,
                    axis_config={"color": t["muted"]}, x_axis_config={"include_ticks": False}).shift(DOWN * 0.3 + LEFT * 0.7)
        yl = VGroup(*[Text(num(y, ".1f"), font=t["font"], font_size=26, color=t["muted"]).next_to(axes.c2p(0, y), LEFT, buff=0.2)
                      for y in (0.2, 0.4, 0.6, 0.8, 1.0)])
        title = Text(TEXT["series_title"], font=t["font"], font_size=38, color=t["text"]).to_edge(UP, buff=0.4)
        bars, names, values_text = VGroup(), VGroup(), VGroup()
        for i, (n, v) in enumerate(zip(ns, values)):
            left, right = axes.c2p(i + 0.2, 0), axes.c2p(i + 0.8, v)
            bar = Rectangle(width=right[0] - left[0], height=right[1] - left[1], color=t["palette"][0],
                            fill_color=t["palette"][0], fill_opacity=0.35, stroke_width=4)
            bar.move_to([(left[0] + right[0]) / 2, (left[1] + right[1]) / 2, 0])
            bars.add(bar)
            names.add(Text(str(n), font=t["font"], font_size=28, color=t["text"]).next_to(axes.c2p(i + 0.5, 0), DOWN, buff=0.2))
            values_text.add(Text(num(v, ".3f"), font=t["font"], font_size=26, color=t["text"]).move_to(bar.get_top() + DOWN * 0.3))
        axis_name = Text(f"N ({TEXT['tanks']})", font=t["font"], font_size=28, color=t["muted"]).next_to(names, DOWN, buff=0.2)
        limit_y = 1 - math.exp(-da)
        limit = DashedLine(axes.c2p(0, limit_y), axes.c2p(len(ns), limit_y), color=t["accent"])
        limit_label = Text(f"PFR {num(limit_y, '.3f')}", font=t["font"], font_size=28, color=t["text"]).next_to(limit, RIGHT, buff=0.15)
        grow = max(total * 0.4, 1.5)
        self.play(Create(axes), FadeIn(yl), FadeIn(title), FadeIn(names), FadeIn(axis_name), run_time=1.0)
        self.play(*[GrowFromEdge(b, DOWN) for b in bars], run_time=grow)
        self.play(FadeIn(values_text), run_time=1.0)
        self.play(Create(limit), FadeIn(limit_label), run_time=1.0)
        hold(self, grow + 3.0, total)
