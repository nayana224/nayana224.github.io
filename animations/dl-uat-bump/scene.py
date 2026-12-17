"""Universal Approximation Theorem: Sigmoid -> Step -> Bump -> Curve approximation."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import numpy as np
from manim import *
from style import *


def sig(x, w, s):
    return 1.0 / (1.0 + np.exp(-np.clip(w * (x - s), -40, 40)))


class UATBumpScene(Scene):
    def construct(self):
        hdr = header_title(
            "보편 근사 정리: Sigmoid로 어떤 곡선이든 만드는 법",
            "가중치 w 키우기 → 계단(Step) → 기둥(Bump)을 쌓아 연속 함수 근사",
        )
        self.play(FadeIn(hdr, shift=DOWN * 0.12), run_time=0.6)

        # Left axes: Sigmoid -> Step -> Bump
        ax_l = Axes(
            x_range=[0, 1, 0.2], y_range=[0, 1.2, 0.5],
            x_length=5.0, y_length=3.3,
            axis_config={"color": TXT2, "include_tip": True, "tip_length": 0.14},
        ).move_to([-3.3, -0.15, 0])
        lbl_l = T("1) 뉴런 2개로 기둥(Bump) 만들기", 19, BLUE).next_to(ax_l, UP, buff=0.28)

        # Right axes: Target curve approximated by bumps
        ax_r = Axes(
            x_range=[0, 1, 0.2], y_range=[0, 1.2, 0.5],
            x_length=5.0, y_length=3.3,
            axis_config={"color": TXT2, "include_tip": True, "tip_length": 0.14},
        ).move_to([3.3, -0.15, 0])
        lbl_r = T("2) 기둥을 합쳐 임의의 곡선 근사", 19, TEAL).next_to(ax_r, UP, buff=0.28)

        divider = DashedLine([0, 2.0, 0], [0, -2.35, 0], color=GRID, stroke_width=1.5)
        self.play(Create(divider), Create(ax_l), FadeIn(lbl_l), Create(ax_r), FadeIn(lbl_r), run_time=0.9)

        # Stage 1: Sigmoid steepening into step function
        cap = caption_bar("1단계: 가중치 $w$를 키우면 Sigmoid가 위치 $s=-b/w$에서 계단(Step)이 됨")
        g_w1 = ax_l.plot(lambda x: sig(x, 8, 0.35), x_range=[0.02, 0.98], color=BLUE, stroke_width=3.0)
        tag_w = T("$w = 8$", 18, BLUE).move_to(ax_l.c2p(0.72, 1.08))
        self.play(Create(g_w1), FadeIn(tag_w), FadeIn(cap), run_time=0.9)
        self.wait(0.6)

        g_w2 = ax_l.plot(lambda x: sig(x, 45, 0.35), x_range=[0.02, 0.98], color=BLUE, stroke_width=3.0)
        tag_w2 = T("$w = 45$", 18, BLUE).move_to(ax_l.c2p(0.72, 1.08))
        self.play(Transform(g_w1, g_w2), FadeOut(tag_w), FadeIn(tag_w2), run_time=0.7)

        g_w3 = ax_l.plot(lambda x: sig(x, 180, 0.35), x_range=[0.02, 0.98], color=BLUE, stroke_width=3.0)
        tag_w3 = T("$w = 180$ (Step!)", 17, BLUE).move_to(ax_l.c2p(0.72, 1.08))
        self.play(Transform(g_w1, g_w3), FadeOut(tag_w2), FadeIn(tag_w3), run_time=0.7)
        self.wait(0.6)

        # Stage 2: Subtract second step -> Bump
        cap = swap_caption(self, cap, "2단계: 위치가 다른 계단 2개를 빼면 원하는 높이의 기둥(Bump) 완성!")
        g_bump = ax_l.plot(
            lambda x: 0.85 * (sig(x, 180, 0.30) - sig(x, 180, 0.65)),
            x_range=[0.02, 0.98], color=TEAL, stroke_width=3.2,
        )
        bump_fill = ax_l.get_area(g_bump, x_range=[0.30, 0.65], color=TEAL, opacity=0.28)
        bump_tag = T("Bump 기둥 ($h=0.85$)", 16, TEAL).move_to(ax_l.c2p(0.50, 1.06))
        self.play(
            Transform(g_w1, g_bump), FadeIn(bump_fill),
            FadeOut(tag_w3), FadeIn(bump_tag),
            run_time=1.0,
        )
        self.wait(0.9)

        # Stage 3: Target smooth curve + 5 bump bars -> 10 finer bump bars
        target_fn = lambda x: 0.58 + 0.34 * np.sin(2 * np.pi * x) + 0.14 * np.cos(4 * np.pi * x)
        curve = ax_r.plot(target_fn, x_range=[0.02, 0.98], color=YELLOW, stroke_width=3.2)
        curve_lbl = T("목표 함수 $f(x)$", 16, YELLOW).move_to(ax_r.c2p(0.76, 1.08))
        cap = swap_caption(self, cap, "3단계: 은닉 뉴런 쌍을 늘려 기둥을 촘촘히 쌓으면 어떤 곡선도 근사 가능!")
        self.play(Create(curve), FadeIn(curve_lbl), run_time=0.9)

        def make_bars(n, color=TEAL, opacity=0.35):
            bars = VGroup()
            dx = 0.96 / n
            for i in range(n):
                x0 = 0.02 + i * dx
                xm = x0 + dx / 2
                h = max(0.05, float(target_fn(xm)))
                p_bl = ax_r.c2p(x0, 0)
                p_tr = ax_r.c2p(x0 + dx, h)
                rect = Rectangle(
                    width=p_tr[0] - p_bl[0],
                    height=p_tr[1] - p_bl[1],
                    stroke_color=color, stroke_width=1.6,
                    fill_color=color, fill_opacity=opacity,
                ).move_to([(p_bl[0] + p_tr[0]) / 2, (p_bl[1] + p_tr[1]) / 2, 0])
                bars.add(rect)
            return bars

        bars5 = make_bars(5, TEAL, 0.35)
        n5_tag = T("기둥 5개 (거친 근사)", 15, TEAL).move_to(ax_r.c2p(0.32, 1.08))
        self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars5], lag_ratio=0.14), FadeIn(n5_tag), run_time=1.3)
        self.wait(0.8)

        bars12 = make_bars(12, GREEN, 0.38)
        n12_tag = T("기둥 12개 (정밀 근사!)", 15, GREEN).move_to(ax_r.c2p(0.32, 1.08))
        self.play(
            FadeOut(bars5), FadeOut(n5_tag),
            LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars12], lag_ratio=0.06),
            FadeIn(n12_tag),
            run_time=1.4,
        )
        cap = swap_caption(self, cap, "이론상 1층으로 가능하지만, 현실에선 Deep(여러 층)이 훨씬 적은 파라미터로 강력!", GREEN)
        self.wait(2.6)
