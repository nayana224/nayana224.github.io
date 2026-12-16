"""OpenVLA: Dual Vision Encoders (DINOv2 + SigLIP) -> Llama 2 7B -> live 256-bin quantization ruler (toy example)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
from manim import *
from style import *


class OpenVLAPipelineScene(Scene):
    def construct(self):
        hdr = header_title(
            "OpenVLA: 이중 시각 눈(DINOv2+SigLIP) → 256-bin 행동 토큰",
            "연속 로봇 이동량(+0.02m)을 256칸 눈금자 위 단어 토큰(bin 153)으로 바꿔 출력 — toy 예시",
        )
        self.play(FadeIn(hdr, shift=DOWN * 0.12), run_time=0.6)

        # Stage 1: Inputs (Left)
        cam = box_label("카메라 이미지", 2.0, 0.78, BLUE, 0.18, 16, "RGB 224×224").move_to([-5.2, 1.0, 0])
        txt = box_label("자연어 지시", 2.0, 0.72, YELLOW, 0.16, 16, '"Put eggplant"').move_to([-5.2, -1.45, 0])

        # Stage 2: Dual Vision Encoders
        siglip = box_label("SigLIP (ViT)", 2.2, 0.72, TEAL, 0.2, 16, "의미: 가지·그릇").move_to([-2.3, 1.5, 0])
        dinov2 = box_label("DINOv2 (ViT)", 2.2, 0.72, PURPLE, 0.2, 16, "공간·윤곽·거리").move_to([-2.3, 0.42, 0])
        proj = box_label("MLP Projector", 2.2, 0.52, BLUE, 0.16, 15).move_to([-2.3, -0.52, 0])

        # Stage 3: Llama 2 7B
        llm = box_label("Llama 2 7B", 2.2, 2.6, ORANGE, 0.18, 19, "시각+언어 토큰\n순차 추론").move_to([0.65, 0.0, 0])

        # Arrows Left -> Center
        a1 = Arrow(cam.get_right(), siglip.get_left(), buff=0.06, color=TEAL, stroke_width=2.2)
        a2 = Arrow(cam.get_right(), dinov2.get_left(), buff=0.06, color=PURPLE, stroke_width=2.2)
        a3 = Arrow(dinov2.get_bottom(), proj.get_top(), buff=0.05, color=BLUE, stroke_width=2.2)
        a4 = Arrow(proj.get_right(), llm.get_left() + UP * 0.22, buff=0.06, color=BLUE, stroke_width=2.2)
        a5 = Arrow(txt.get_right(), llm.get_left() + DOWN * 0.98, buff=0.06, color=YELLOW, stroke_width=2.2)

        cap = caption_bar("1단계 이중 눈: SigLIP(물체 이름·의미) + DINOv2(3D 공간 위치)를 합쳐 시각 특징 생성")
        self.play(FadeIn(cam), FadeIn(txt), FadeIn(cap), run_time=0.6)
        self.play(Create(a1), Create(a2), FadeIn(siglip), FadeIn(dinov2), run_time=0.9)
        self.play(Create(a3), FadeIn(proj), run_time=0.6)
        self.wait(1.2)

        cap = swap_caption(self, cap, "2단계 언어 모델 결합: 시각 특징과 자연어 지시를 Llama 2 7B에 함께 입력")
        self.play(Create(a4), Create(a5), FadeIn(llm), run_time=0.9)
        self.wait(1.0)

        # Stage 4 (Right): Interactive 256-bin quantization ruler + 7 tokens -> 7-DoF command!
        ruler_title = T("256칸 행동 눈금자 (예: $\\Delta x$)", 16, YELLOW).move_to([4.15, 1.65, 0])
        ruler_line = NumberLine(
            x_range=[-0.10, 0.10, 0.05], length=3.6,
            color=TXT2, include_ticks=True, tick_size=0.08,
        ).move_to([4.15, 1.05, 0])
        r_lo = T("-0.10m (0)", 11, TXT2).next_to(ruler_line.get_left(), DOWN, buff=0.16)
        r_hi = T("+0.10m (255)", 11, TXT2).next_to(ruler_line.get_right(), DOWN, buff=0.16)

        val_trk = ValueTracker(-0.04)
        pin = always_redraw(lambda: Dot(ruler_line.n2p(val_trk.get_value()), radius=0.10, color=GREEN))
        pin_lbl = always_redraw(lambda: T(
            f"{val_trk.get_value():+.2f}m → bin {int(round((val_trk.get_value()+0.10)/0.20*255))}",
            14, GREEN,
        ).next_to(ruler_line.n2p(val_trk.get_value()), UP, buff=0.12))

        a6 = Arrow([llm.get_right()[0], 1.05, 0], ruler_line.get_left() + LEFT * 0.14, buff=0.04, color=YELLOW, stroke_width=2.3)

        cap = swap_caption(self, cap, "3단계 256-bin 토큰화: 연속 이동량(+0.02m)을 256칸 중 153번 단어 칸으로 변환!")
        self.play(Create(a6), FadeIn(ruler_title), Create(ruler_line), FadeIn(r_lo), FadeIn(r_hi), FadeIn(pin), FadeIn(pin_lbl), run_time=0.9)
        self.play(val_trk.animate.set_value(0.02), run_time=1.8, rate_func=smooth)
        self.wait(1.0)

        # Show 7 tokens -> De-Tokenizer -> 7-DoF command
        bins_vals = ["153", "098", "201", "128", "126", "131", "255"]
        bin_boxes = VGroup(*[
            VGroup(
                RoundedRectangle(width=0.48, height=0.44, corner_radius=0.06, stroke_color=YELLOW, fill_color=YELLOW, fill_opacity=0.18),
                T(v, 12, TXT),
            )
            for v in bins_vals
        ]).arrange(RIGHT, buff=0.05).move_to([4.15, -0.05, 0])
        for b in bin_boxes:
            b[1].move_to(b[0].get_center())

        detok = box_label("Action De-Tokenizer → 7-DoF (≈6Hz)", 3.7, 0.72, GREEN, 0.18, 14, "[+0.02, -0.02, +0.06, ..., 닫기]").move_to([4.15, -1.25, 0])
        a7 = Arrow(bin_boxes.get_bottom(), detok.get_top(), buff=0.08, color=GREEN, stroke_width=2.2)

        cap = swap_caption(self, cap, "7개 축 토큰을 차례로 뽑아 복원(≈6Hz) → 빠르고 부드러운 50Hz 제어는 다음 Step(π0)에서 해결!")
        self.play(LaggedStart(*[FadeIn(b, shift=RIGHT * 0.12) for b in bin_boxes], lag_ratio=0.1), run_time=1.1)
        self.play(Create(a7), FadeIn(detok), run_time=0.8)
        self.wait(2.4)
