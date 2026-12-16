"""Diffusion Policy: MSE averaging collision vs Iterative Denoising K->0 picking one valid mode (toy example)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
from manim import *
from style import *


class DiffusionPolicyScene(Scene):
    def construct(self):
        hdr = header_title(
            "Diffusion Policy: 노이즈에서 '여러 정답 중 1개'를 조각하다",
            "MSE는 왼쪽(-1)과 오른쪽(+1)의 평균(0=충돌)을 내지만, Diffusion은 한쪽 궤적으로 선명히 수렴 — toy 예시",
        )
        self.play(FadeIn(hdr, shift=DOWN * 0.12), run_time=0.6)

        div = DashedLine([0, 2.0, 0], [0, -2.35, 0], color=GRID, stroke_width=1.5)
        self.play(Create(div), run_time=0.3)

        def make_arena(cx):
            start = Dot([cx, -1.75, 0], radius=0.12, color=BLUE)
            goal = Dot([cx, 1.35, 0], radius=0.13, color=GREEN)
            obs = RoundedRectangle(width=1.25, height=0.72, corner_radius=0.1,
                                   stroke_color=RED, fill_color=RED, fill_opacity=0.25).move_to([cx, -0.2, 0])
            obs_t = T("장애물", 15, RED).move_to(obs.get_center())
            # Two valid demo paths: left (-1.5) and right (+1.5)
            ts = np.linspace(0, 1, 25)
            ys = -1.75 + 3.1 * ts
            l_pts = [np.array([cx - 1.55 * np.sin(np.pi * t), y, 0]) for t, y in zip(ts, ys)]
            r_pts = [np.array([cx + 1.55 * np.sin(np.pi * t), y, 0]) for t, y in zip(ts, ys)]
            p_l = DashedVMobject(VMobject(color=TXT2, stroke_width=1.8).set_points_smoothly(l_pts), num_dashes=16)
            p_r = DashedVMobject(VMobject(color=TXT2, stroke_width=1.8).set_points_smoothly(r_pts), num_dashes=16)
            return VGroup(p_l, p_r, obs, obs_t, start, goal)

        # Left: MSE Regression
        l_title = T("일반 MSE 신경망: 평균값 출력", 19, ORANGE).move_to([-3.3, 1.85, 0])
        arena_l = make_arena(-3.3)
        mse_arr = Arrow([-3.3, -1.65, 0], [-3.3, -0.58, 0], buff=0.02, color=RED, stroke_width=4.0)
        crash_lbl = T("(-1 + +1)/2 = 0 → 정면 충돌!", 15, RED).move_to([-3.3, -2.2, 0])

        cap = caption_bar("1단계 기존 MSE 한계: 왼쪽 정답(-1)과 오른쪽 정답(+1)을 모두 배우면 평균(0)으로 들이받음!")
        self.play(FadeIn(l_title), FadeIn(arena_l), FadeIn(cap), run_time=0.8)
        self.play(Create(mse_arr), FadeIn(crash_lbl), run_time=0.9)
        self.wait(0.7)

        # Right: Diffusion Denoising K=10 -> K=0
        r_title = T("Diffusion Policy: 노이즈 제거 ($K \\to 0$)", 19, TEAL).move_to([3.3, 1.85, 0])
        arena_r = make_arena(3.3)
        self.play(FadeIn(r_title), FadeIn(arena_r), run_time=0.7)

        rng = np.random.default_rng(7)
        n_pts = 11
        ts = np.linspace(0.05, 0.95, n_pts)
        ys = -1.75 + 3.1 * ts
        # Target clean trajectory: right detour around obstacle
        target_pts = np.array([[3.3 + 1.55 * np.sin(np.pi * t), y, 0] for t, y in zip(ts, ys)])
        noise_pts = target_pts + np.column_stack([rng.uniform(-2.0, 1.0, n_pts), rng.uniform(-0.6, 0.6, n_pts), np.zeros(n_pts)])

        k_trk = ValueTracker(10.0)

        def denoising_mobj():
            k = k_trk.get_value()
            alpha = k / 10.0  # 1.0 = pure noise, 0.0 = clean right trajectory
            cur = target_pts * (1 - alpha) + noise_pts * alpha
            dots = VGroup(*[Dot(p, radius=0.085, color=TEAL if k < 3 else YELLOW) for p in cur])
            if k < 4.5:
                line = VMobject(color=GREEN, stroke_width=3.4, stroke_opacity=1.0 - k / 5.0).set_points_smoothly([p for p in cur])
                return VGroup(line, dots)
            return dots

        def step_lbl():
            k = int(round(k_trk.get_value()))
            col = GREEN if k == 0 else YELLOW
            txt = f"Step $k = {k}$" + (" → 깔끔한 우회 궤적 완성!" if k == 0 else " (노이즈 깎는 중...)")
            return T(txt, 15, col).move_to([3.3, -2.2, 0])

        denoise_grp = always_redraw(denoising_mobj)
        step_mob = always_redraw(step_lbl)

        cap2 = caption_bar("2단계 Diffusion Denoising: 무작위 노이즈($A^K$)를 $K$번 깎아내어 한쪽 정답 궤적($A^0$)을 조각!")
        self.wait(1.4)
        self.play(FadeOut(cap, shift=DOWN * 0.06), run_time=0.22)
        cap = cap2
        self.play(FadeIn(cap, shift=UP * 0.06), FadeIn(denoise_grp), FadeIn(step_mob), run_time=0.6)
        self.play(k_trk.animate.set_value(0.0), run_time=3.2, rate_func=smooth)
        self.wait(2.8)
