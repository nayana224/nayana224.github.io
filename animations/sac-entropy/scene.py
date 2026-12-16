"""SAC: Entropy temperature alpha broadening action policy + Clipped Double-Q min(Q1, Q2) (toy example)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
from manim import *
from style import *


class SACEntropyScene(Scene):
    def construct(self):
        hdr = header_title(
            "SAC: 보상 + 엔트로피(호기심)와 Double-Q 안정화",
            "온도 $\\alpha$가 클수록 다양한 행동 경로를 탐색하고, $\\min(Q_1, Q_2)$로 과대평가를 억제 — toy 예시",
        )
        self.play(FadeIn(hdr, shift=DOWN * 0.12), run_time=0.6)

        # Left: Action distribution pi(a|s) varying with entropy temperature alpha
        ax = Axes(
            x_range=[-3, 3, 1], y_range=[0, 1.2, 0.4],
            x_length=5.6, y_length=3.1,
            axis_config={"color": GRID, "include_tip": True, "stroke_width": 1.8},
        ).move_to([-2.9, -0.35, 0])
        ax_lbl = T("행동 확률 분포 $\\pi(a|s)$", 19, BLUE).next_to(ax, UP, buff=0.18)

        alpha_trk = ValueTracker(0.08)

        def policy_pdf(a):
            # True Q(a) has two good modes: left (-1.2, Q=1.0) and right (+1.2, Q=0.85)
            q_val = 1.0 * np.exp(-((a + 1.2) ** 2) / 0.35) + 0.85 * np.exp(-((a - 1.2) ** 2) / 0.35)
            temp = max(0.06, alpha_trk.get_value())
            return np.exp(q_val / temp)

        def norm_curve():
            xs = np.linspace(-2.9, 2.9, 140)
            raw = np.array([policy_pdf(x) for x in xs])
            probs = raw / (np.trapezoid(raw, xs) + 1e-9)
            # Scale smoothly to fit axes y_range [0, 1.1]
            scaled = np.clip(probs / max(1.0, probs.max() / 1.05), 0, 1.12)
            pts = [ax.c2p(x, y) for x, y in zip(xs, scaled)]
            curve = VMobject(color=TEAL if alpha_trk.get_value() > 0.3 else ORANGE, stroke_width=3.2)
            curve.set_points_smoothly(pts)
            return curve

        def entropy_readout():
            xs = np.linspace(-2.9, 2.9, 140)
            raw = np.array([policy_pdf(x) for x in xs])
            p = raw / raw.sum()
            h_ent = -np.sum(p * np.log(p + 1e-12))
            a_val = alpha_trk.get_value()
            col = TEAL if a_val > 0.3 else ORANGE
            status = "다양한 경로 탐색!" if a_val > 0.3 else "한 경로에만 고착"
            return T(f"$\\alpha = {a_val:.2f}$ · 엔트로피 $H = {h_ent:.2f}$ ({status})", 16, col).move_to([-2.9, -2.28, 0])

        curve_mob = always_redraw(norm_curve)
        ent_mob = always_redraw(entropy_readout)

        cap = caption_bar("1단계 Maximum Entropy: $\\alpha \\approx 0$이면 한 가지 요령에만 갇힘 → $\\alpha$를 높여 두 경로 모두 탐색!")
        self.play(Create(ax), FadeIn(ax_lbl), FadeIn(curve_mob), FadeIn(ent_mob), FadeIn(cap), run_time=0.8)
        self.wait(0.7)
        self.play(alpha_trk.animate.set_value(0.65), run_time=2.4, rate_func=smooth)
        self.wait(0.8)

        # Right: Clipped Double-Q (min(Q1, Q2))
        dq_title = T("Clipped Double-Q: 과대평가 폭주 차단", 19, PURPLE).move_to([3.4, 1.85, 0])
        base_y = -1.42
        b_line = Line([1.3, base_y, 0], [5.5, base_y, 0], color=GRID, stroke_width=2)

        vals = [("Critic $Q_1$", 4.8, RED), ("Critic $Q_2$", 3.4, BLUE), ("채택 $\\min(Q_1,Q_2)$", 3.4, GREEN)]
        xs_r = [2.05, 3.4, 4.75]
        scale_h = 0.40
        r_bars = VGroup()
        for (lbl, v, col), x in zip(vals, xs_r):
            h = v * scale_h
            rect = Rectangle(width=0.72, height=h, stroke_width=0, fill_color=col, fill_opacity=0.86)
            rect.move_to([x, base_y + h / 2, 0])
            vt = T(f"{v:.1f}", 16, TXT).next_to(rect, UP, buff=0.06)
            lt = T(lbl, 14, col).move_to([x, base_y - 0.32, 0])
            r_bars.add(VGroup(rect, vt, lt))

        over_tag = T("거품 과대평가!", 14, RED).next_to(r_bars[0], UP, buff=0.18)
        cap2 = caption_bar("2단계 Double-Q: 두 Critic 중 더 보수적인 최솟값(3.4)만 채택 → 실물 로봇에서도 안정 수렴!")
        self.wait(1.4)
        self.play(FadeOut(cap, shift=DOWN * 0.06), run_time=0.22)
        cap = cap2
        self.play(
            FadeIn(cap, shift=UP * 0.06),
            FadeIn(dq_title), Create(b_line),
            LaggedStart(*[FadeIn(b, shift=UP * 0.2) for b in r_bars], lag_ratio=0.25),
            FadeIn(over_tag),
            run_time=1.3,
        )
        self.wait(2.8)
