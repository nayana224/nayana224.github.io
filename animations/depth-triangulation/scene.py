"""Triangulation depth (structured light / stereo): Z = f·b/d and why depth error grows with Z²."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import numpy as np
from manim import *
from style import *

# ---- geometry (scene units) ----
CAM = np.array([-5.6, -2.25, 0.0])     # camera optical center
B = 2.6                                # baseline
PROJ = CAM + np.array([B, 0, 0])       # projector center
F = 0.75                               # focal length (image plane distance)
Z_NEAR, Z_FAR = 1.6, 4.6


def img_x(z):
    """image-plane offset of the dot seen by the camera (= disparity)."""
    return F * B / z


class DepthTriangulationScene(Scene):
    def construct(self):
        hdr = header_title(
            "삼각측량으로 깊이 재기: 구조광 · 스테레오",
            "프로젝터가 쏜 점이 카메라 센서 어디에 맺히는지($d$)만 알면 깊이 $Z$가 나온다",
        )
        self.play(FadeIn(hdr, shift=DOWN * 0.12), run_time=0.6)

        z = ValueTracker(Z_NEAR)

        # ---------- left: top-down geometry ----------
        cam_body = Square(0.42, stroke_color=BLUE, fill_color=BLUE, fill_opacity=0.25).move_to(CAM + DOWN * 0.21)
        proj_body = Square(0.42, stroke_color=ORANGE, fill_color=ORANGE, fill_opacity=0.25).move_to(PROJ + DOWN * 0.21)
        cam_lbl = T("카메라", 16, BLUE).next_to(cam_body, DOWN, buff=0.1)
        proj_lbl = T("프로젝터", 16, ORANGE).next_to(proj_body, DOWN, buff=0.1)
        base = DoubleArrow(CAM + DOWN * 0.9 + RIGHT * 0.25, PROJ + DOWN * 0.9 + LEFT * 0.25,
                           buff=0, stroke_width=2, color=TXT2, tip_length=0.12)
        base_lbl = T("$b$", 18, TXT2).next_to(base, DOWN, buff=0.04)
        sensor = Line(CAM + UP * F + LEFT * 0.35, CAM + UP * F + RIGHT * 1.35, color=BLUE, stroke_width=4)
        sensor_lbl = T("센서", 14, BLUE).next_to(sensor, LEFT, buff=0.08)
        f_arrow = DoubleArrow(CAM + LEFT * 0.55, CAM + LEFT * 0.55 + UP * F, buff=0,
                              stroke_width=2, color=TXT2, tip_length=0.1)
        f_lbl = T("$f$", 16, TXT2).next_to(f_arrow, LEFT, buff=0.04)

        self.play(FadeIn(VGroup(cam_body, proj_body, cam_lbl, proj_lbl, base, base_lbl,
                                sensor, sensor_lbl, f_arrow, f_lbl)), run_time=0.8)

        def surface():
            y = CAM[1] + z.get_value()
            return Line([CAM[0] - 0.6, y, 0], [PROJ[0] + 1.6, y, 0], color=TXT2, stroke_width=3)

        def proj_ray():
            return Line(PROJ, PROJ + UP * z.get_value(), color=ORANGE, stroke_width=2.6)

        def point():
            return Dot(PROJ + UP * z.get_value(), radius=0.09, color=YELLOW)

        def cam_ray():
            p = PROJ + UP * z.get_value()
            return DashedLine(p, CAM, color=BLUE, stroke_width=2.2, dash_length=0.12)

        def img_dot():
            return Dot(CAM + UP * F + RIGHT * img_x(z.get_value()), radius=0.08, color=YELLOW)

        def d_brace():
            a = CAM + UP * F + UP * 0.16
            b_ = a + RIGHT * img_x(z.get_value())
            return VGroup(Line(a, b_, color=YELLOW, stroke_width=3),
                          T("$d$", 15, YELLOW).move_to((a + b_) / 2 + UP * 0.2))

        def z_arrow():
            x = PROJ[0] + 1.05
            return DoubleArrow([x, CAM[1], 0], [x, CAM[1] + z.get_value(), 0], buff=0,
                               stroke_width=2, color=GREEN, tip_length=0.12)

        def z_lbl():
            return T("$Z$", 18, GREEN).next_to(z_arrow(), RIGHT, buff=0.06)

        surf = always_redraw(surface)
        surf_lbl = always_redraw(lambda: T("물체 표면", 14, TXT2).next_to(surface(), UP, buff=0.06).align_to(surface(), LEFT))
        pr, pt, cr, idot, br, za, zl = (always_redraw(fn) for fn in
                                        (proj_ray, point, cam_ray, img_dot, d_brace, z_arrow, z_lbl))

        cap = caption_bar("① 프로젝터가 점(패턴)을 쏘면, 표면에 닿은 점을 옆에 있는 카메라가 본다")
        self.play(FadeIn(cap), Create(surf), FadeIn(surf_lbl), Create(pr), FadeIn(pt), run_time=0.9)
        self.play(Create(cr), FadeIn(idot), FadeIn(br), FadeIn(za), FadeIn(zl), run_time=0.9)
        self.wait(0.4)

        # ---------- right: Z vs d curve ----------
        ax = Axes(x_range=[0, 1.3, 0.25], y_range=[0, 5.6, 1], x_length=4.6, y_length=3.6,
                  axis_config={"color": GRID, "stroke_width": 2, "include_ticks": False},
                  tips=False).move_to([3.55, -0.95, 0])
        xl = T("센서 위 위치 차이 $d$", 15, TXT2).next_to(ax.x_axis, DOWN, buff=0.12)
        yl = T("깊이 $Z$", 15, TXT2).next_to(ax.y_axis, UP, buff=0.08)
        curve = ax.plot(lambda d: F * B / d, x_range=[F * B / 5.5, 1.3], color=PURPLE, stroke_width=3)
        formula = T("$Z = \\dfrac{f\\cdot b}{d}$", 26, PURPLE).move_to(ax.c2p(0.95, 4.6))
        mover = always_redraw(lambda: Dot(ax.c2p(img_x(z.get_value()), z.get_value()), radius=0.08, color=YELLOW))

        cap = swap_caption(self, cap, "② 표면이 멀어질수록 점이 센서 중심 쪽으로 이동한다 → $d$가 작아진다")
        self.play(Create(ax), FadeIn(xl), FadeIn(yl), Create(curve), FadeIn(formula), FadeIn(mover), run_time=1.0)
        self.play(z.animate.set_value(Z_FAR), run_time=2.6, rate_func=smooth)
        self.wait(0.3)
        self.play(z.animate.set_value(2.4), run_time=1.6, rate_func=smooth)
        self.wait(0.3)

        # ---------- error growth: same δd, different δZ ----------
        cap = swap_caption(self, cap, "③ 센서가 $d$를 똑같이 조금(δd) 틀려도, 멀리 있을수록 깊이 오차가 크다")
        self.play(FadeOut(mover), run_time=0.3)
        dd = 0.1
        marks = VGroup()
        for d0, col in [(1.05, TEAL), (0.42, RED)]:
            z0, z1 = F * B / (d0 + dd / 2), F * B / (d0 - dd / 2)
            band_x = Rectangle(width=ax.c2p(d0 + dd / 2, 0)[0] - ax.c2p(d0 - dd / 2, 0)[0], height=0.16,
                               stroke_width=0, fill_color=col, fill_opacity=0.85).move_to(ax.c2p(d0, 0) + UP * 0.08)
            band_y = Rectangle(width=0.16, height=ax.c2p(0, z1)[1] - ax.c2p(0, z0)[1],
                               stroke_width=0, fill_color=col, fill_opacity=0.85).move_to(ax.c2p(0, (z0 + z1) / 2) + RIGHT * 0.08)
            guides = VGroup(
                DashedLine(ax.c2p(d0 - dd / 2, 0), ax.c2p(d0 - dd / 2, z1), color=col, stroke_width=1.4),
                DashedLine(ax.c2p(d0 + dd / 2, 0), ax.c2p(d0 + dd / 2, z0), color=col, stroke_width=1.4),
                DashedLine(ax.c2p(0, z1), ax.c2p(d0 - dd / 2, z1), color=col, stroke_width=1.4),
                DashedLine(ax.c2p(0, z0), ax.c2p(d0 + dd / 2, z0), color=col, stroke_width=1.4),
            )
            marks.add(VGroup(band_x, guides, band_y))
        near_tag = T("가까움: 작은 δZ", 15, TEAL).move_to(ax.c2p(0.78, 0.9))
        far_tag = T("멀리: 큰 δZ", 15, RED).move_to(ax.c2p(0.95, 4.4))
        self.play(FadeIn(marks[0]), FadeIn(near_tag), run_time=0.9)
        self.wait(0.4)
        self.play(FadeIn(marks[1]), FadeIn(far_tag), run_time=0.9)
        self.wait(0.5)

        rule = VGroup(
            RoundedRectangle(width=5.3, height=0.95, corner_radius=0.1, stroke_color=PURPLE,
                             fill_color=SURFACE, fill_opacity=0.95),
            T("$\\delta Z \\approx \\dfrac{Z^2}{f\\cdot b}\\,\\delta d$   거리 2배 → 오차 약 4배", 20, TXT),
        )
        rule[1].move_to(rule[0])
        rule.move_to([3.55, 2.05, 0])
        cap = swap_caption(self, cap, "④ 그래서 baseline $b$가 길고 $f$가 클수록, 가까이서 잴수록 깊이가 정확하다", GREEN)
        self.play(FadeOut(formula), FadeIn(rule, shift=UP * 0.1), run_time=0.8)
        self.wait(2.2)
