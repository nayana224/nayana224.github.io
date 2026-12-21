"""Indirect ToF: phase shift -> distance, phase wrapping (ambiguity) and dual-frequency unwrapping."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import numpy as np
from manim import *
from style import *

C = 3e8
F1, F2 = 100e6, 75e6          # modulation frequencies (Hz)
SENSOR_X = -6.0
X0, X_PER_M = -4.6, 3.6       # scene x of wall = X0 + d * X_PER_M
LANE_Y = 1.35


def phase(d, f):
    return (4 * np.pi * f * d / C)          # round trip: 2d / c * 2πf


class DepthToFPhaseScene(Scene):
    def construct(self):
        hdr = header_title(
            "ToF(Time-of-Flight)로 거리 재기: 위상차를 읽는다",
            "변조된 빛이 왕복하는 동안 밀린 위상 $\\Delta\\varphi$가 거리 $d$에 비례한다",
        )
        self.play(FadeIn(hdr, shift=DOWN * 0.12), run_time=0.6)

        d = ValueTracker(0.45)

        # ---------- top lane: sensor and wall ----------
        sensor = VGroup(
            RoundedRectangle(width=0.62, height=0.8, corner_radius=0.08, stroke_color=BLUE,
                             fill_color=BLUE, fill_opacity=0.22),
            T("ToF", 14, BLUE),
        ).move_to([SENSOR_X, LANE_Y, 0])
        sensor[1].move_to(sensor[0])

        def wall_x():
            return X0 + d.get_value() * X_PER_M

        wall = always_redraw(lambda: Rectangle(width=0.16, height=1.1, stroke_width=0, fill_color=TXT2,
                                               fill_opacity=0.8).move_to([wall_x(), LANE_Y, 0]))
        out_arrow = always_redraw(lambda: Arrow([SENSOR_X + 0.35, LANE_Y + 0.18, 0], [wall_x() - 0.1, LANE_Y + 0.18, 0],
                                                buff=0, color=ORANGE, stroke_width=3, tip_length=0.16))
        back_arrow = always_redraw(lambda: Arrow([wall_x() - 0.1, LANE_Y - 0.18, 0], [SENSOR_X + 0.35, LANE_Y - 0.18, 0],
                                                 buff=0, color=TEAL, stroke_width=3, tip_length=0.16))
        d_txt = always_redraw(lambda: T(f"거리 d = {d.get_value():.2f} m", 17, GREEN)
                              .next_to(Line([SENSOR_X, LANE_Y - 0.55, 0], [wall_x(), LANE_Y - 0.55, 0]), DOWN, buff=0.05))

        cap = caption_bar("① 센서가 밝기를 빠르게 깜빡이는(변조된) 빛을 쏘고, 돌아온 빛을 받는다")
        self.play(FadeIn(sensor), FadeIn(wall), FadeIn(cap), run_time=0.6)
        self.play(GrowArrow(out_arrow), run_time=0.6)
        self.play(GrowArrow(back_arrow), FadeIn(d_txt), run_time=0.6)

        # ---------- bottom-left: waveforms ----------
        wax = Axes(x_range=[0, 4 * np.pi, np.pi], y_range=[-1.3, 1.3, 1], x_length=6.2, y_length=2.1,
                   axis_config={"color": GRID, "stroke_width": 1.6, "include_ticks": False}, tips=False
                   ).move_to([-2.9, -1.35, 0])
        emit = wax.plot(lambda t: np.sin(t), color=ORANGE, stroke_width=3)
        recv = always_redraw(lambda: wax.plot(lambda t: 0.8 * np.sin(t - phase(d.get_value(), F1)),
                                              color=TEAL, stroke_width=3))
        lg = VGroup(
            VGroup(Line(ORIGIN, RIGHT * 0.35, color=ORANGE, stroke_width=4), T("보낸 빛", 14, ORANGE)).arrange(RIGHT, buff=0.08),
            VGroup(Line(ORIGIN, RIGHT * 0.35, color=TEAL, stroke_width=4), T("받은 빛", 14, TEAL)).arrange(RIGHT, buff=0.08),
        ).arrange(RIGHT, buff=0.35).next_to(wax, UP, buff=0.08).align_to(wax, LEFT)

        cap = swap_caption(self, cap, "② 받은 빛은 왕복 시간만큼 늦게 도착한다 → 두 파형 사이의 위상차 $\\Delta\\varphi$")
        self.play(Create(wax), Create(emit), FadeIn(lg), run_time=0.8)
        self.play(Create(recv), run_time=0.8)

        # ---------- bottom-right: phase dial ----------
        def dial(center, f, col, title):
            circ = Circle(radius=0.95, color=GRID, stroke_width=2).move_to(center)
            zero = Line(center, center + RIGHT * 0.95, color=GRID, stroke_width=1.5)
            hand = always_redraw(lambda: Line(
                center, center + 0.95 * np.array([np.cos(phase(d.get_value(), f)), np.sin(phase(d.get_value(), f)), 0]),
                color=col, stroke_width=4))
            arc = always_redraw(lambda: Arc(radius=0.4, start_angle=0,
                                            angle=max(1e-3, phase(d.get_value(), f) % (2 * np.pi)),
                                            arc_center=center, color=col, stroke_width=3))
            ttl = T(title, 15, col).next_to(circ, UP, buff=0.12)
            return VGroup(circ, zero, ttl), VGroup(hand, arc)

        c1 = np.array([3.0, -1.3, 0])
        d1_static, d1_dyn = dial(c1, F1, PURPLE, "위상 다이얼 (100 MHz)")
        formula = T("$d = \\dfrac{c}{4\\pi f}\\,\\Delta\\varphi$", 24, PURPLE).move_to([5.35, -0.55, 0])

        cap = swap_caption(self, cap, "③ 위상차를 각도로 읽으면 거리가 나온다: 멀어질수록 바늘이 더 돈다")
        self.play(FadeIn(d1_static), FadeIn(d1_dyn), FadeIn(formula), run_time=0.8)
        self.play(d.animate.set_value(1.2), run_time=2.4, rate_func=smooth)
        self.wait(0.3)

        # ---------- wrapping ----------
        cap = swap_caption(self, cap, "④ 그런데 1.5 m(= $c/2f$)를 넘으면 바늘이 한 바퀴 돌아 처음과 같아진다", YELLOW)
        self.play(d.animate.set_value(1.9), run_time=2.0, rate_func=linear)
        self.wait(0.2)
        mark_far = T("d = 1.90 m", 14, YELLOW).next_to(c1, DOWN, buff=1.15)
        self.play(FadeIn(mark_far), run_time=0.3)
        self.play(d.animate.set_value(0.4), run_time=1.6, rate_func=smooth)
        mark_near = T("d = 0.40 m 와 바늘 위치가 같다!", 14, YELLOW).next_to(mark_far, DOWN, buff=0.06)
        self.play(FadeIn(mark_near), Indicate(d1_dyn[0], color=YELLOW, scale_factor=1.0), run_time=0.8)
        self.wait(0.6)

        # ---------- dual frequency ----------
        cap = swap_caption(self, cap, "⑤ 해결: 주파수를 하나 더 쓴다. 두 바늘의 조합은 훨씬 먼 거리까지 겹치지 않는다", GREEN)
        self.play(FadeOut(formula), FadeOut(mark_far), FadeOut(mark_near),
                  VGroup(d1_static, d1_dyn).animate.shift(LEFT * 1.1), run_time=0.7)
        # rebuild dial 1 at new center so updaters follow the shifted position
        self.remove(d1_static, d1_dyn)
        c1b = c1 + LEFT * 1.1
        d1_static, d1_dyn = dial(c1b, F1, PURPLE, "100 MHz")
        c2 = np.array([4.95, -1.3, 0])
        d2_static, d2_dyn = dial(c2, F2, ORANGE, "75 MHz")
        self.add(d1_static, d1_dyn)
        self.play(FadeIn(d2_static), FadeIn(d2_dyn), run_time=0.6)
        self.wait(0.4)
        tag1 = T("d = 0.40 m", 15, TXT).next_to(VGroup(d1_static, d2_static), DOWN, buff=0.15)
        self.play(FadeIn(tag1), run_time=0.3)
        self.wait(0.6)
        self.play(FadeOut(tag1), d.animate.set_value(1.9), run_time=2.2, rate_func=smooth)
        tag2 = T("d = 1.90 m: 0.40 m일 때와 100 MHz 바늘은 같지만 75 MHz 바늘은 다르다", 15, GREEN).next_to(VGroup(d1_static, d2_static), DOWN, buff=0.15)
        self.play(FadeIn(tag2), Indicate(d2_dyn[0], color=GREEN, scale_factor=1.0), run_time=0.9)
        self.wait(2.2)
