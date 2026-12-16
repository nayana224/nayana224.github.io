"""ACT: 1-step compounding error vs Action Chunking + Temporal Ensemble (toy example)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
from manim import *
from style import *


class ACTChunkingScene(Scene):
    def construct(self):
        hdr = header_title(
            "ACT: Action Chunking과 시간 앙상블로 누적 오차 잡기",
            "1스텝씩 예측하면 작은 오차가 눈덩이처럼 커지지만, 덩어리(Chunk)로 예측해 겹쳐 평균낸다 — toy 예시",
        )
        self.play(FadeIn(hdr, shift=DOWN * 0.12), run_time=0.6)

        # Top: 1-step Behavior Cloning (compounding error)
        top_lbl = T("기존 1스텝 예측 (Behavior Cloning): 오차가 매 스텝 누적", 18, ORANGE).move_to([-2.0, 1.85, 0])
        xs = np.linspace(-5.2, 4.8, 7)
        gt_y_top = 1.05 + 0.24 * np.sin((xs + 5.2) * 0.55)
        err_y_top = gt_y_top - np.array([0.0, 0.06, 0.18, 0.36, 0.60, 0.86, 1.08]) * 0.62

        gt_pts_t = [np.array([x, y, 0]) for x, y in zip(xs, gt_y_top)]
        er_pts_t = [np.array([x, y, 0]) for x, y in zip(xs, err_y_top)]

        gt_curve_t = DashedVMobject(VMobject(color=GREEN, stroke_width=2.4).set_points_smoothly(gt_pts_t), num_dashes=22)
        gt_tag_t = T("정답 궤적", 14, GREEN).next_to(gt_pts_t[-1], RIGHT, buff=0.12)

        cap = caption_bar("1단계 기존 1스텝 모방학습: 작은 실수 → 낯선 상태 진입 → 더 큰 실수(Compounding Error)!")
        self.play(FadeIn(top_lbl), Create(gt_curve_t), FadeIn(gt_tag_t), FadeIn(cap), run_time=0.7)

        er_dots = VGroup(*[Dot(p, radius=0.08, color=RED) for p in er_pts_t])
        er_segs = VGroup(*[Line(er_pts_t[i], er_pts_t[i+1], color=RED, stroke_width=3.0) for i in range(len(er_pts_t)-1)])
        for i in range(len(er_segs)):
            self.play(FadeIn(er_dots[i]), Create(er_segs[i]), run_time=0.28)
        self.play(FadeIn(er_dots[-1]), run_time=0.2)
        fail_tag = T("궤적 이탈!", 15, RED).next_to(er_pts_t[-1], RIGHT, buff=0.12)
        self.play(FadeIn(fail_tag), run_time=0.4)

        # Divider
        div = DashedLine([-6.0, -0.05, 0], [6.0, -0.05, 0], color=GRID, stroke_width=1.4)
        self.play(Create(div), run_time=0.3)

        # Bottom: ACT Action Chunking + Temporal Ensemble
        bot_lbl = T("ACT: $k$스텝 덩어리(Chunk) 동시 예측 + 겹치는 구간 가중 평균(Temporal Ensemble)", 18, TEAL).move_to([-0.5, -0.42, 0])
        gt_y_bot = -1.45 + 0.30 * np.sin((xs + 5.2) * 0.55)
        gt_pts_b = [np.array([x, y, 0]) for x, y in zip(xs, gt_y_bot)]
        gt_curve_b = DashedVMobject(VMobject(color=GREEN, stroke_width=2.2).set_points_smoothly(gt_pts_b), num_dashes=22)

        cap2 = caption_bar("2단계 Action Chunking: CVAE+Transformer가 한 번에 미래 $k$스텝 행동 뭉치를 통째로 예측!")
        self.wait(1.3)
        self.play(FadeOut(cap, shift=DOWN * 0.06), run_time=0.22)
        cap = cap2
        self.play(FadeIn(cap, shift=UP * 0.06), FadeIn(bot_lbl), Create(gt_curve_b), run_time=0.7)

        # Show 3 overlapping chunks (indices 0..3, 1..4, 2..5)
        chunk_cols = [BLUE, PURPLE, YELLOW]
        chunk_offsets = [0.16, -0.14, 0.10]
        chunks = VGroup()
        for ci in range(3):
            pts = [np.array([xs[j], gt_y_bot[j] + chunk_offsets[ci], 0]) for j in range(ci, ci + 4)]
            c_line = VMobject(color=chunk_cols[ci], stroke_width=2.4, stroke_opacity=0.85).set_points_smoothly(pts)
            c_dots = VGroup(*[Dot(p, radius=0.06, color=chunk_cols[ci]) for p in pts])
            c_lbl = T(f"Chunk {ci+1}", 13, chunk_cols[ci]).next_to(pts[0], UP if chunk_offsets[ci] > 0 else DOWN, buff=0.08)
            chunks.add(VGroup(c_line, c_dots, c_lbl))
            self.play(Create(c_line), FadeIn(c_dots), FadeIn(c_lbl), run_time=0.6)

        # Final smoothed ensemble trajectory right on top of GT
        ens_pts = [np.array([x, y + 0.02, 0]) for x, y in zip(xs, gt_y_bot)]
        ens_line = VMobject(color=TEAL, stroke_width=4.2).set_points_smoothly(ens_pts)
        ens_tag = T("매끄러운 실행!", 15, TEAL).next_to(ens_pts[-1], RIGHT, buff=0.12)
        cap3 = caption_bar("3단계 Temporal Ensemble: 겹치는 Chunk들을 지수 가중 평균 → 떨림 없이 정밀 양팔 조작 성공!")
        self.wait(1.3)
        self.play(FadeOut(cap, shift=DOWN * 0.06), run_time=0.22)
        cap = cap3
        self.play(FadeIn(cap, shift=UP * 0.06), Create(ens_line), FadeIn(ens_tag), run_time=1.0)
        self.wait(2.8)
