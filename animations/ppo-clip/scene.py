"""PPO: Live Clipped Surrogate Objective sweeping probability ratio r for A>0 and A<0 (toy example)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
from manim import *
from style import *


class PPOClipScene(Scene):
    def construct(self):
        hdr = header_title(
            "PPO: 확률 비율 $r$을 $[0.8, 1.2]$에 묶는 클리핑 안전벨트",
            "$r = \\pi_{\\text{new}}(a|s) / \\pi_{\\text{old}}(a|s)$가 ±20%를 넘으면 기울기를 0으로 차단 — toy 예시",
        )
        self.play(FadeIn(hdr, shift=DOWN * 0.12), run_time=0.6)

        # Left plot: A > 0 (A = +1)
        ax_l = Axes(
            x_range=[0.4, 1.8, 0.2], y_range=[0.2, 1.8, 0.4],
            x_length=4.7, y_length=2.8,
            axis_config={"color": GRID, "include_tip": True, "stroke_width": 1.8},
        ).move_to([-3.3, -0.35, 0])
        lbl_l = T("잘한 행동 ($A > 0$): $r$을 키우되 $1.2$ 천장!", 18, TEAL).next_to(ax_l, UP, buff=0.2)

        # Right plot: A < 0 (A = -1)
        ax_r = Axes(
            x_range=[0.4, 1.8, 0.2], y_range=[-1.8, -0.2, 0.4],
            x_length=4.7, y_length=2.8,
            axis_config={"color": GRID, "include_tip": True, "stroke_width": 1.8},
        ).move_to([3.3, -0.35, 0])
        lbl_r = T("못한 행동 ($A < 0$): $r$을 줄이되 $0.8$ 바닥!", 18, ORANGE).next_to(ax_r, UP, buff=0.2)

        # Curves: unclipped dashed + clipped solid
        unclip_l = DashedVMobject(ax_l.plot(lambda r: r, x_range=[0.45, 1.7], color=TXT2, stroke_width=1.8), num_dashes=18)
        clip_l = ax_l.plot(lambda r: min(r, 1.2), x_range=[0.45, 1.7], color=TEAL, stroke_width=3.5)

        unclip_r = DashedVMobject(ax_r.plot(lambda r: -r, x_range=[0.45, 1.7], color=TXT2, stroke_width=1.8), num_dashes=18)
        clip_r = ax_r.plot(lambda r: min(-r, -0.8), x_range=[0.45, 1.7], color=ORANGE, stroke_width=3.5)

        # Vertical reference lines at r=1.0, 1.2 (left) and r=0.8, 1.0 (right)
        v1_l = DashedLine(ax_l.c2p(1.0, 0.2), ax_l.c2p(1.0, 1.65), color=GRID, stroke_width=1.5)
        vc_l = DashedLine(ax_l.c2p(1.2, 0.2), ax_l.c2p(1.2, 1.65), color=GREEN, stroke_width=2.0)
        t1_l = T("1.0", 14, TXT2).next_to(ax_l.c2p(1.0, 0.2), DOWN, buff=0.08)
        tc_l = T("1.2", 14, GREEN).next_to(ax_l.c2p(1.2, 0.2), DOWN, buff=0.08)

        v1_r = DashedLine(ax_r.c2p(1.0, -1.8), ax_r.c2p(1.0, -0.35), color=GRID, stroke_width=1.5)
        vc_r = DashedLine(ax_r.c2p(0.8, -1.8), ax_r.c2p(0.8, -0.35), color=YELLOW, stroke_width=2.0)
        t1_r = T("1.0", 14, TXT2).next_to(ax_r.c2p(1.0, -1.8), DOWN, buff=0.08)
        tc_r = T("0.8", 14, YELLOW).next_to(ax_r.c2p(0.8, -1.8), DOWN, buff=0.08)

        self.play(
            Create(ax_l), FadeIn(lbl_l), Create(v1_l), Create(vc_l), FadeIn(t1_l), FadeIn(tc_l),
            Create(ax_r), FadeIn(lbl_r), Create(v1_r), Create(vc_r), FadeIn(t1_r), FadeIn(tc_r),
            run_time=1.0,
        )
        self.play(Create(unclip_l), Create(clip_l), Create(unclip_r), Create(clip_r), run_time=1.0)

        # Live sweeping dot on Left (A > 0)
        r_trk = ValueTracker(0.75)
        dot_l = always_redraw(lambda: Dot(
            ax_l.c2p(r_trk.get_value(), min(r_trk.get_value(), 1.2)),
            radius=0.11, color=RED if r_trk.get_value() > 1.2 else GREEN,
        ))
        readout_l = always_redraw(lambda: T(
            f"$r={r_trk.get_value():.2f}$ → " + ("천장 차단! (기울기=0)" if r_trk.get_value() > 1.2 else "정상 업데이트"),
            15, RED if r_trk.get_value() > 1.2 else GREEN,
        ).move_to([-3.3, -2.25, 0]))

        cap = caption_bar("예시: $\\pi_{\\text{old}}=0.40 \\to \\pi_{\\text{new}}=0.60$이면 $r=1.50$ → $1.20$에서 보상 증가 정지!")
        self.play(FadeIn(dot_l), FadeIn(readout_l), FadeIn(cap), run_time=0.5)
        self.play(r_trk.animate.set_value(1.55), run_time=2.2, rate_func=linear)
        self.wait(0.6)

        # Live sweeping dot on Right (A < 0)
        r_trk2 = ValueTracker(1.25)
        dot_r = always_redraw(lambda: Dot(
            ax_r.c2p(r_trk2.get_value(), min(-r_trk2.get_value(), -0.8)),
            radius=0.11, color=YELLOW if r_trk2.get_value() < 0.8 else ORANGE,
        ))
        readout_r = always_redraw(lambda: T(
            f"$r={r_trk2.get_value():.2f}$ → " + ("바닥 차단! (과도한 삭제 방지)" if r_trk2.get_value() < 0.8 else "확률 감소 중"),
            15, YELLOW if r_trk2.get_value() < 0.8 else ORANGE,
        ).move_to([3.3, -2.25, 0]))

        cap2 = caption_bar("실수한 행동($A<0$)도 $r=0.80$ 아래로는 더 깎지 않아 기존 잘하던 동작 붕괴를 방지!")
        self.wait(1.4)
        self.play(FadeOut(cap, shift=DOWN * 0.06), run_time=0.22)
        cap = cap2
        self.play(FadeIn(cap, shift=UP * 0.06), FadeIn(dot_r), FadeIn(readout_r), run_time=0.5)
        self.play(r_trk2.animate.set_value(0.55), run_time=2.2, rate_func=linear)
        self.wait(2.8)
