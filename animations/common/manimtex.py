"""Manim에서 한글과 $수식$이 섞인 한 줄을 그리는 헬퍼.

mixed("점수 = $q\\cdot k/\\sqrt{d_k}$", 22, color) → 글자와 수식의 기준선이 맞는 Mobject.
matplotlib mathtext(Computer Modern)로 윤곽선을 만든다. LaTeX 컴파일이 없어 always_redraw에도 쓸 수 있다.
아래첨자 안에는 한글을 쓸 수 없다.
"""
import hashlib
import tempfile
from pathlib import Path

import matplotlib
from manim import SVGMobject
from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextPath

matplotlib.rcParams["mathtext.fontset"] = "cm"
PROP = FontProperties(family="Noto Sans CJK JP")   # 한글 글리프 포함
DIR = Path(tempfile.mkdtemp(prefix="manimtex_"))
UNIT = None   # font_size 1당 장면 길이 (처음 쓸 때 manim Text와 크기를 맞춘다)
CMD = {1: "M", 2: "L", 3: "Q", 4: "C"}


def _unit():
    global UNIT
    if UNIT is None:
        from manim import Text
        e = TextPath((0, 0), "한글", size=100, prop=PROP).get_extents()
        UNIT = Text("한글", font="Noto Sans CJK KR", font_size=100).width / e.width
    return UNIT


def _glyphs(path):
    """윤곽선을 글자 단위로 묶는다 (가로로 겹치는 윤곽선 = 한 글자). 자막이 바뀔 때 뭉개지지 않게 한다."""
    contours = []
    for v, c in path.iter_segments(simplify=False):
        if c == 1:
            contours.append([1e9, -1e9, ""])
        k = contours[-1]
        if c == 79:
            k[2] += "Z"
            continue
        k[0], k[1] = min(k[0], *v[::2]), max(k[1], *v[::2])
        k[2] += CMD[c] + " ".join(f"{a if i % 2 == 0 else -a:.3f}" for i, a in enumerate(v))
    out = []
    for x0, x1, d in sorted(contours, key=lambda k: k[0]):
        if out and x0 < out[-1][0]:
            out[-1] = [max(x1, out[-1][0]), out[-1][1] + d]
        else:
            out.append([x1, d])
    return [d for _, d in out]


def mixed(s, size, color):
    f = DIR / (hashlib.md5(s.encode()).hexdigest() + ".svg")
    p = TextPath((0, 0), s, size=100, prop=PROP)
    e = p.get_extents()
    if not f.exists():
        f.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{e.x0} {-e.y1} {e.width} {e.height}">'
                     + "".join(f'<path d="{d}"/>' for d in _glyphs(p)) + "</svg>")
    m = SVGMobject(str(f), height=None, stroke_width=0, fill_color=color, fill_opacity=1)
    return m.scale(e.width * _unit() * size / 100 / m.width)
