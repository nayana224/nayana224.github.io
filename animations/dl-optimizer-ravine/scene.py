"""Optimizer comparison: SGD vs Momentum vs Adam racing down a narrow loss ravine."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import numpy as np
from manim import *
from style import *


def grad(w1, w2):
    # Narrow ravine: very flat along w1, steep along w2
    return np.array([0.075 * w1, 2.5 * w2], dtype=float)


def simulate_paths(steps=24):
    start = np.array([-4.5, 1.45], dtype=float)

    # 1. SGD: bounces violently across w2, makes slow horizontal progress
    p_sgd = [start.copy()]
    w = start.copy()
    for _ in range(steps):
        w = w - 0.72 * grad(*w)
        p_sgd.append(w.copy())

    # 2. Momentum: dampens vertical oscillation, accelerates along w1
    p_mom = [start.copy()]
    w = start.copy()
    v = np.zeros(2)
    for _ in range(steps):
        v = 0.80 * v - 0.30 * grad(*w)
        w = w + v
        p_mom.append(w.copy())

    # 3. Adam: per-axis adaptive scaling -> direct smooth path to minimum
    p_adam = [start.copy()]
    w = start.copy()
    m = np.zeros(2)
    s = np.zeros(2)
    b1, b2, eps = 0.85, 0.96, 1e-8
    for t in range(1, steps + 1):
        g = grad(*w)
        m = b1 * m + (1 - b1) * g
        s = b2 * s + (1 - b2) * (g ** 2)
        mh = m / (1 - b1 ** t)
        sh = s / (1 - b2 ** t)
        w = w - 0.28 * mh / (np.sqrt(sh) + eps)
        p_adam.append(w.copy())

    return p_sgd, p_mom, p_adam


class OptimizerRavineScene(Scene):
    def construct(self):
        hdr = header_title(
            "Optimizer 3종 비교: SGD vs Momentum vs Adam",
            "좁고 긴 손실 골짜기(Ravine)에서 최솟값($\\theta^*$)으로 내려가는 경로",
        )
        self.play(FadeIn(hdr, shift=DOWN * 0.12), run_time=0.6)

        center = np.array([1.0, -0.25, 0.0])

        def to_scene(pt):
            return np.array([center[0] + pt[0] * 1.05, center[1] + pt[1] * 0.92, 0.0])

        # Elliptical loss contours centered at minimum
        contours = VGroup()
        for r_scale, op in [(5.5, 0.18), (4.3, 0.25), (3.2, 0.35), (2.2, 0.45), (1.3, 0.60), (0.6, 0.82)]:
            ell = Ellipse(
                width=r_scale * 2.0, height=r_scale * 0.52,
                stroke_color=BLUE, stroke_width=1.4, stroke_opacity=op,
                fill_color=BLUE, fill_opacity=0.04,
            ).move_to(center)
            contours.add(ell)

        star = Star(n=5, outer_radius=0.18, inner_radius=0.08, fill_color=YELLOW, fill_opacity=1.0, stroke_width=0).move_to(center)
        star_lbl = T("최솟값 $\\theta^*$", 15, YELLOW).next_to(star, RIGHT, buff=0.22)

        # Clean horizontal legend bar right below subtitle (zero overlap with trajectories!)
        leg_bg = RoundedRectangle(width=9.2, height=0.56, corner_radius=0.10, stroke_color=GRID, fill_color=SURFACE, fill_opacity=0.92).move_to([0, 1.88, 0])
        l1 = VGroup(Dot(color=ORANGE, radius=0.07), T("SGD (지그재그 진동)", 15, ORANGE)).arrange(RIGHT, buff=0.10)
        l2 = VGroup(Dot(color=BLUE, radius=0.07), T("Momentum (관성 가속)", 15, BLUE)).arrange(RIGHT, buff=0.10)
        l3 = VGroup(Dot(color=GREEN, radius=0.07), T("Adam (방향+크기 적응)", 15, GREEN)).arrange(RIGHT, buff=0.10)
        leg_items = VGroup(l1, l2, l3).arrange(RIGHT, buff=0.55).move_to(leg_bg.get_center())

        self.play(FadeIn(contours), FadeIn(star), FadeIn(star_lbl), FadeIn(leg_bg), FadeIn(leg_items), run_time=0.9)

        p_sgd, p_mom, p_adam = simulate_paths(24)

        def make_path(pts, color, width=2.8):
            vm = VMobject(color=color, stroke_width=width)
            vm.set_points_as_corners([to_scene(p) for p in pts])
            return vm

        path_sgd = make_path(p_sgd, ORANGE, 2.5)
        path_mom = make_path(p_mom, BLUE, 2.9)
        path_adam = make_path(p_adam, GREEN, 3.3)

        d_sgd = Dot(to_scene(p_sgd[0]), color=ORANGE, radius=0.09)
        d_mom = Dot(to_scene(p_mom[0]), color=BLUE, radius=0.09)
        d_adam = Dot(to_scene(p_adam[0]), color=GREEN, radius=0.10)
        start_lbl = T("시작점 $\\theta^0$", 15, TXT2).next_to(d_sgd, LEFT, buff=0.16)

        cap = caption_bar("1단계: 세 Optimizer가 같은 시작점 $\\theta^0$에서 동시에 출발!")
        self.play(FadeIn(d_sgd), FadeIn(d_mom), FadeIn(d_adam), FadeIn(start_lbl), FadeIn(cap), run_time=0.7)
        self.wait(0.4)

        cap = swap_caption(self, cap, "2단계: SGD는 가파른 벽에서 지그재그 진동, Adam은 축별 보폭을 맞춰 직진!")
        self.play(
            Create(path_sgd), MoveAlongPath(d_sgd, path_sgd),
            Create(path_mom), MoveAlongPath(d_mom, path_mom),
            Create(path_adam), MoveAlongPath(d_adam, path_adam),
            run_time=4.4,
            rate_func=linear,
        )

        # Well-spaced summary callout badges along bottom row (zero overlap with contours or star!)
        b_sgd = box_label("SGD: 벽면 진동으로 느린 전진", 3.6, 0.50, ORANGE, 0.14, 14).move_to([-4.2, -2.20, 0])
        b_mom = box_label("Momentum: 진동 감소·가속", 3.4, 0.50, BLUE, 0.14, 14).move_to([0.0, -2.20, 0])
        b_adam = box_label("Adam: 최솟값 가장 먼저 도달!", 3.6, 0.50, GREEN, 0.16, 14).move_to([4.2, -2.20, 0])
        self.play(FadeIn(b_sgd), FadeIn(b_mom), FadeIn(b_adam), run_time=0.8)

        cap = swap_caption(self, cap, "Adam = Momentum(1차 방향) + RMSProp(2차 크기 보정) → 실무 기본 Optimizer!", GREEN)
        self.wait(2.6)
