"""Shared colors, Korean+Math text helper, and layout utilities for foundational paper Manim scenes."""
import numpy as np
from manim import *
from manimtex import mixed

config.background_color = "#191919"

FONT = "Noto Sans CJK KR"
BG = "#191919"
SURFACE = "#252730"
TXT = "#efefef"
TXT2 = "#9c9c9c"
GRID = "#3a3a3a"

BLUE = "#338ced"
ORANGE = "#e76624"
TEAL = "#00a888"
YELLOW = "#d28e05"
GREEN = "#0aac23"
PURPLE = "#bd93f9"
RED = "#ff5555"
COLS = [BLUE, ORANGE, TEAL, YELLOW]


def T(s: str, size: float = 24, color: str = TXT, **kw):
    """Korean text with optional inline $math$ rendered via matplotlib Computer Modern."""
    if "$" in s:
        return mixed(s, size, color)
    return Text(s, font=FONT, font_size=size, color=color, **kw)


def header_title(title: str, subtitle: str = ""):
    t = T(title, 30, TXT).to_edge(UP, buff=0.28)
    if subtitle:
        sub = T(subtitle, 19, TXT2).next_to(t, DOWN, buff=0.12)
        return VGroup(t, sub)
    return VGroup(t)


def caption_bar(s: str, color: str = TXT2):
    return T(s, 20, color).to_edge(DOWN, buff=0.22)


def swap_caption(scene, old_cap, new_text: str, color: str = TXT2, run_time: float = 0.45):
    """Smoothly replace bottom caption via FadeOut -> FadeIn (avoids garbled Korean glyph morphing)."""
    new_cap = caption_bar(new_text, color)
    scene.play(FadeOut(old_cap, shift=DOWN * 0.08), run_time=run_time * 0.45)
    scene.play(FadeIn(new_cap, shift=UP * 0.08), run_time=run_time * 0.55)
    return new_cap


def box_label(label: str, w: float = 2.2, h: float = 0.8, color: str = BLUE,
              fill_opacity: float = 0.16, font_size: float = 20, sub: str = ""):
    rect = RoundedRectangle(
        width=w, height=h, corner_radius=0.12,
        stroke_color=color, stroke_width=2.2,
        fill_color=color, fill_opacity=fill_opacity,
    )
    if sub:
        t1 = T(label, font_size, TXT)
        t2 = T(sub, max(13, font_size - 5), TXT2)
        grp = VGroup(t1, t2).arrange(DOWN, buff=0.06).move_to(rect.get_center())
    else:
        grp = T(label, font_size, TXT).move_to(rect.get_center())
    return VGroup(rect, grp)


def softmax(x):
    x = np.asarray(x, dtype=float)
    e = np.exp(x - np.max(x))
    return e / e.sum()
