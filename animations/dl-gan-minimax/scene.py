"""GAN Minimax Game: Generator p_g chasing real data distribution p_data until Nash Equilibrium D(x)=0.5."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import numpy as np
from manim import *
from style import *


def gauss(x, mu, sig, amp=1.0):
    return amp * np.exp(-0.5 * ((x - mu) / sig) ** 2)


class GANMinimaxScene(Scene):
    def construct(self):
        hdr = header_title(
            "GAN 적대적 학습: 생성자(G) vs 판별자(D)의 Minimax 게임",
            "가짜 분포 p_g가 진짜 분포 p_data를 따라잡아 D(x) = 0.5 (내시 균형)에 도달하는 과정",
        )
        self.play(FadeIn(hdr, shift=DOWN * 0.12), run_time=0.6)

        ax = Axes(
            x_range=[-4.2, 4.2, 1], y_range=[0, 1.25, 0.25],
            x_length=9.6, y_length=3.7,
            axis_config={"color": TXT2, "include_tip": True, "tip_length": 0.15},
        ).move_to([0, -0.25, 0])

        # Reference horizontal dashed line at D(x) = 0.5
        half_y = ax.c2p(0, 0.5)[1]
        half_line = DashedLine([ax.c2p(-4.0, 0.5)[0], half_y, 0], [ax.c2p(4.0, 0.5)[0], half_y, 0], color=GRID, stroke_width=1.6)
        half_lbl = T("$D = 0.5$", 15, TXT2).next_to(half_line, LEFT, buff=0.14)

        # Clean top legend bar
        leg_bg = RoundedRectangle(width=9.6, height=0.52, corner_radius=0.10, stroke_color=GRID, fill_color=SURFACE, fill_opacity=0.92).move_to([0, 1.92, 0])
        l1 = VGroup(Dot(color=TEAL, radius=0.07), T("진짜 데이터 $p_{\\text{data}}(x)$", 15, TEAL)).arrange(RIGHT, buff=0.10)
        l2 = VGroup(Dot(color=ORANGE, radius=0.07), T("생성 분포 $p_g(x)$ (G)", 15, ORANGE)).arrange(RIGHT, buff=0.10)
        l3 = VGroup(Dot(color=BLUE, radius=0.07), T("판별 확률 $D(x)$ (D)", 15, BLUE)).arrange(RIGHT, buff=0.10)
        leg_items = VGroup(l1, l2, l3).arrange(RIGHT, buff=0.65).move_to(leg_bg.get_center())

        self.play(Create(ax), Create(half_line), FadeIn(half_lbl), FadeIn(leg_bg), FadeIn(leg_items), run_time=0.9)

        # Real data distribution centered at x = -1.2
        p_real = lambda x: gauss(x, -1.2, 0.85, 0.95)
        curve_real = ax.plot(p_real, x_range=[-4.0, 4.0], color=TEAL, stroke_width=3.2)
        real_fill = ax.get_area(curve_real, x_range=[-4.0, 4.0], color=TEAL, opacity=0.18)

        # Stage 1: Initial fake distribution far right (x = +1.7), D easily separates them
        p_g1 = lambda x: gauss(x, 1.7, 0.85, 0.95)
        d_1 = lambda x: p_real(x) / (p_real(x) + p_g1(x) + 1e-6)
        curve_g = ax.plot(p_g1, x_range=[-4.0, 4.0], color=ORANGE, stroke_width=3.2)
        g_fill = ax.get_area(curve_g, x_range=[-4.0, 4.0], color=ORANGE, opacity=0.18)
        curve_d = ax.plot(d_1, x_range=[-4.0, 4.0], color=BLUE, stroke_width=3.0)

        cap = caption_bar("1단계 (초기): $p_g$와 $p_{\\text{data}}$가 동떨어져 있어 판별자 $D$가 진짜(1)와 가짜(0)를 완벽히 구별")
        self.play(
            Create(curve_real), FadeIn(real_fill),
            Create(curve_g), FadeIn(g_fill),
            Create(curve_d), FadeIn(cap),
            run_time=1.3,
        )
        self.wait(1.0)

        # Stage 2: G moves p_g closer to p_data (x = +0.2)
        cap = swap_caption(self, cap, "2단계 (학습 중): 생성자 $G$가 $D$를 속이려고 $p_g$를 진짜 분포 쪽으로 이동!")
        p_g2 = lambda x: gauss(x, 0.15, 0.85, 0.95)
        d_2 = lambda x: p_real(x) / (p_real(x) + p_g2(x) + 1e-6)
        curve_g2 = ax.plot(p_g2, x_range=[-4.0, 4.0], color=ORANGE, stroke_width=3.2)
        g_fill2 = ax.get_area(curve_g2, x_range=[-4.0, 4.0], color=ORANGE, opacity=0.18)
        curve_d2 = ax.plot(d_2, x_range=[-4.0, 4.0], color=BLUE, stroke_width=3.0)
        self.play(
            Transform(curve_g, curve_g2), Transform(g_fill, g_fill2),
            Transform(curve_d, curve_d2),
            run_time=1.6,
        )
        self.wait(0.9)

        # Stage 3: Nash Equilibrium (p_g == p_data, D(x) == 0.5 everywhere!)
        cap = swap_caption(self, cap, "3단계 (내시 균형): $p_g = p_{\\text{data}}$ 도달 → 판별자 $D(x) = 0.5$로 찍기밖에 불가!", GREEN)
        p_g3 = lambda x: gauss(x, -1.2, 0.85, 0.95)
        d_3 = lambda x: 0.5
        curve_g3 = ax.plot(p_g3, x_range=[-4.0, 4.0], color=GREEN, stroke_width=3.4)
        g_fill3 = ax.get_area(curve_g3, x_range=[-4.0, 4.0], color=GREEN, opacity=0.22)
        curve_d3 = ax.plot(d_3, x_range=[-4.0, 4.0], color=YELLOW, stroke_width=3.2)
        eq_badge = box_label("Nash Equilibrium: $p_g = p_{\\text{data}},\\; D^*(x)=0.5$", 4.8, 0.56, GREEN, 0.16, 15).move_to([2.65, 0.85, 0])

        self.play(
            Transform(curve_g, curve_g3), Transform(g_fill, g_fill3),
            Transform(curve_d, curve_d3),
            FadeIn(eq_badge),
            run_time=1.6,
        )
        self.wait(2.6)
