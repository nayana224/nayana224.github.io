"""OpenVLA: Dual Vision Encoders (DINOv2 + SigLIP) -> Llama 2 7B -> 256-bin Action De-Tokenizer (toy example)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
from manim import *
from style import *


class OpenVLAPipelineScene(Scene):
    def construct(self):
        hdr = header_title(
            "OpenVLA: 이중 시각 눈(DINOv2+SigLIP) → 256-bin 행동 토큰",
            "의미(SigLIP) + 3D 공간(DINOv2) 특징을 Llama 2 7B에 넣어 7차원 로봇 명령을 생성 — toy 예시",
        )
        self.play(FadeIn(hdr, shift=DOWN * 0.12), run_time=0.6)

        # Stage 1: Inputs (Left)
        cam = box_label("카메라 이미지", 2.0, 0.78, BLUE, 0.18, 16, "RGB 224×224").move_to([-5.2, 0.95, 0])
        txt = box_label("자연어 지시", 2.0, 0.72, YELLOW, 0.16, 16, '"Put eggplant"').move_to([-5.2, -1.55, 0])

        # Stage 2: Dual Vision Encoders
        siglip = box_label("SigLIP (ViT)", 2.2, 0.72, TEAL, 0.2, 16, "의미: 가지·그릇").move_to([-2.3, 1.45, 0])
        dinov2 = box_label("DINOv2 (ViT)", 2.2, 0.72, PURPLE, 0.2, 16, "공간·윤곽·거리").move_to([-2.3, 0.35, 0])
        proj = box_label("MLP Projector", 2.2, 0.54, BLUE, 0.16, 15).move_to([-2.3, -0.58, 0])

        # Stage 3: Llama 2 7B
        llm = box_label("Llama 2 7B", 2.3, 2.65, ORANGE, 0.18, 19, "시각+언어 토큰\n자기회귀 추론").move_to([0.75, -0.05, 0])

        # Stage 4: 7 discrete 256-bin action tokens -> De-Tokenizer
        tok_lbl = T("256-bin 이산 토큰 7개", 15, YELLOW).move_to([4.25, 1.45, 0])
        bins_vals = ["142", "098", "201", "128", "126", "131", "255"]
        dims_vals = ["Δx", "Δy", "Δz", "r", "p", "y", "Grip"]
        bin_boxes = VGroup(*[
            VGroup(
                RoundedRectangle(width=0.52, height=0.52, corner_radius=0.06, stroke_color=YELLOW, fill_color=YELLOW, fill_opacity=0.18),
                T(v, 13, TXT),
            )
            for v in bins_vals
        ]).arrange(RIGHT, buff=0.06).move_to([4.25, 0.85, 0])
        for b in bin_boxes:
            b[1].move_to(b[0].get_center())

        detok = box_label("Action De-Tokenizer", 3.4, 0.62, GREEN, 0.2, 16, "이산 칸 → 연속 실수 복원").move_to([4.25, -0.3, 0])
        cmd_box = box_label("7-DoF 로봇 명령 (≈ 6Hz)", 3.4, 0.64, GREEN, 0.14, 15, "[+0.02, -0.01, +0.05, ..., 닫기]").move_to([4.25, -1.4, 0])

        # Arrows
        a1 = Arrow(cam.get_right(), siglip.get_left(), buff=0.06, color=TEAL, stroke_width=2.2)
        a2 = Arrow(cam.get_right(), dinov2.get_left(), buff=0.06, color=PURPLE, stroke_width=2.2)
        a3 = Arrow(dinov2.get_bottom(), proj.get_top(), buff=0.05, color=BLUE, stroke_width=2.2)
        a4 = Arrow(proj.get_right(), llm.get_left() + UP * 0.25, buff=0.06, color=BLUE, stroke_width=2.2)
        a5 = Arrow(txt.get_right(), llm.get_left() + DOWN * 1.05, buff=0.06, color=YELLOW, stroke_width=2.2)
        a6 = Arrow(llm.get_right() + UP * 0.65, bin_boxes.get_left(), buff=0.08, color=YELLOW, stroke_width=2.4)
        a7 = Arrow(bin_boxes.get_bottom(), detok.get_top(), buff=0.06, color=GREEN, stroke_width=2.2)
        a8 = Arrow(detok.get_bottom(), cmd_box.get_top(), buff=0.06, color=GREEN, stroke_width=2.2)

        cap = caption_bar("1단계 이중 눈: SigLIP(이름·의미) + DINOv2(정밀 공간)를 결합해 로봇용 시각 특징 생성")
        self.play(FadeIn(cam), FadeIn(txt), FadeIn(cap), run_time=0.6)
        self.play(Create(a1), Create(a2), FadeIn(siglip), FadeIn(dinov2), run_time=0.9)
        self.play(Create(a3), FadeIn(proj), run_time=0.6)

        cap2 = caption_bar("2단계 언어 모델 결합: 시각 벡터와 텍스트 명령을 Llama 2 7B에 함께 입력")
        self.play(Transform(cap, cap2), Create(a4), Create(a5), FadeIn(llm), run_time=0.9)

        cap3 = caption_bar("3단계 이산 행동 토큰화: 256개 칸 중 7개 토큰을 순차 출력 → 연속 7-DoF 명령으로 복원!")
        self.play(Transform(cap, cap3), Create(a6), FadeIn(tok_lbl), LaggedStart(*[FadeIn(b, shift=RIGHT * 0.15) for b in bin_boxes], lag_ratio=0.1), run_time=1.2)
        self.play(Create(a7), FadeIn(detok), Create(a8), FadeIn(cmd_box), run_time=0.9)

        cap4 = caption_bar("한계: 1스텝당 토큰 7개를 차례로 생성해 약 6Hz로 느림 → 다음 Step(π0)의 50Hz 연속 생성으로 진화!")
        self.play(Transform(cap, cap4), run_time=0.6)
        self.wait(2.2)
