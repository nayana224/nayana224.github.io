"""Pi-Zero (pi0): Pretrained VLM Brain + 300M Flow Matching Action Expert Cerebellum at 50Hz (toy example)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
from manim import *
from style import *


class Pi0FlowScene(Scene):
    def construct(self):
        hdr = header_title(
            "π0 (Pi-Zero): VLM 대뇌 + 50Hz Flow Matching 운동 소뇌",
            "의미 이해(VLM)와 연속 제어(Action Expert)를 MoE로 분리해 50Hz 고속 궤적 생성 — toy 예시",
        )
        self.play(FadeIn(hdr, shift=DOWN * 0.12), run_time=0.6)

        # Left: VLM Brain (Blue)
        vlm_box = RoundedRectangle(width=4.3, height=3.15, corner_radius=0.16, stroke_color=BLUE, fill_color=BLUE, fill_opacity=0.11).move_to([-3.35, 0.1, 0])
        vlm_hdr = T("대뇌: Pre-trained VLM (3B)", 19, BLUE).move_to([-3.35, 1.35, 0])
        vlm_in1 = box_label("다중 카메라 (SigLIP ViT)", 3.6, 0.56, BLUE, 0.18, 15).move_to([-3.35, 0.55, 0])
        vlm_in2 = box_label('명령어: "fold shirt"', 3.6, 0.56, YELLOW, 0.16, 15).move_to([-3.35, -0.18, 0])
        vlm_core = box_label("Gemma 2.6B (가중치 보존)", 3.6, 0.62, BLUE, 0.24, 15).move_to([-3.35, -0.95, 0])

        # Right: Action Expert Cerebellum (Green/Teal)
        act_box = RoundedRectangle(width=4.7, height=3.15, corner_radius=0.16, stroke_color=GREEN, fill_color=GREEN, fill_opacity=0.11).move_to([3.15, 0.1, 0])
        act_hdr = T("소뇌: Action Expert (300M)", 19, GREEN).move_to([3.15, 1.35, 0])
        act_in = box_label("관절 상태 $q_t$ + 노이즈 $\\varepsilon$", 4.1, 0.52, TEAL, 0.18, 15).move_to([3.15, 0.68, 0])

        # Shared Self-Attention bridge between VLM and Action Expert
        bridge = DoubleArrow(vlm_box.get_right(), act_box.get_left(), buff=0.08, color=PURPLE, stroke_width=3.2)
        bridge_lbl = T("공유\nAttention\n(MoE)", 14, PURPLE).next_to(bridge, UP, buff=0.1)

        cap = caption_bar("1단계 역할 분담: VLM 대뇌는 장면·언어를 이해하고, Action Expert 소뇌는 운동 전용 가중치로 제어!")
        self.play(
            FadeIn(vlm_box), FadeIn(vlm_hdr), FadeIn(vlm_in1), FadeIn(vlm_in2), FadeIn(vlm_core),
            FadeIn(act_box), FadeIn(act_hdr), FadeIn(act_in),
            Create(bridge), FadeIn(bridge_lbl), FadeIn(cap),
            run_time=1.2,
        )

        # Inside bottom half of Action Expert: Live Flow Matching straight-line transport t=0 -> 1
        fm_lbl = T("Flow Matching 직선 속도장 ($t: 0 \\to 1$)", 15, GREEN).move_to([3.15, 0.12, 0])
        rng = np.random.default_rng(11)
        n = 9
        xs = np.linspace(1.35, 4.95, n)
        clean_y = -0.68 + 0.35 * np.sin((xs - 1.35) * 1.45)
        start_y = -0.68 + rng.uniform(-0.52, 0.52, n)

        t_trk = ValueTracker(0.0)

        def flow_mobj():
            t = t_trk.get_value()
            pts = [np.array([x, sy * (1 - t) + cy * t, 0]) for x, sy, cy in zip(xs, start_y, clean_y)]
            dots = VGroup(*[Dot(p, radius=0.075, color=GREEN if t > 0.7 else YELLOW) for p in pts])
            # Straight dashed transport vectors from start -> target
            vecs = VGroup(*[
                DashedLine([x, sy, 0], [x, cy, 0], color=GRID, stroke_width=1.2, dash_length=0.08)
                for x, sy, cy in zip(xs, start_y, clean_y)
            ])
            if t > 0.35:
                curve = VMobject(color=GREEN, stroke_width=3.0, stroke_opacity=min(1.0, (t - 0.35) / 0.5)).set_points_smoothly(pts)
                return VGroup(vecs, curve, dots)
            return VGroup(vecs, dots)

        fm_mob = always_redraw(flow_mobj)
        chunk_tag = always_redraw(lambda: T(
            f"$t = {t_trk.get_value():.2f}$ → " + ("50Hz 연속 Action Chunk 완성!" if t_trk.get_value() > 0.95 else "직선 경로로 고속 적분 중..."),
            14, GREEN if t_trk.get_value() > 0.95 else YELLOW,
        ).move_to([3.15, -1.25, 0]))

        cap2 = caption_bar("2단계 Flow Matching: 직선 속도장을 따라 소수 스텝만으로 50Hz 연속 동작 뭉치(Chunk) 생성!")
        self.wait(1.4)
        self.play(FadeOut(cap, shift=DOWN * 0.06), run_time=0.22)
        cap = cap2
        self.play(FadeIn(cap, shift=UP * 0.06), FadeIn(fm_lbl), FadeIn(fm_mob), FadeIn(chunk_tag), run_time=0.6)
        self.play(t_trk.animate.set_value(1.0), run_time=2.5, rate_func=smooth)

        cap3 = caption_bar("결과: OpenVLA(6Hz 이산)의 한계를 돌파해 빨래 개기·양팔 14-DoF 정밀 조작까지 50Hz로 구현!")
        self.wait(1.4)
        self.play(FadeOut(cap, shift=DOWN * 0.06), run_time=0.22)
        cap = cap3
        self.play(FadeIn(cap, shift=UP * 0.06), run_time=0.35)
        self.wait(2.8)
