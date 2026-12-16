"""UniSim: Action-conditioned Video Diffusion branching future frames from motor, text, and camera actions (toy example)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
from manim import *
from style import *


class UniSimVideoScene(Scene):
    def construct(self):
        hdr = header_title(
            "UniSim: 행동에 실시간 반응하는 비디오 월드 모델 시뮬레이터",
            "3D 물리 엔진 코딩 없이 모터·언어·카메라 명령을 조건으로 미래 프레임을 직접 생성 — toy 예시",
        )
        self.play(FadeIn(hdr, shift=DOWN * 0.12), run_time=0.6)

        # Left: Initial observation o_0
        o0 = box_label("초기 화면 $o_0$", 2.15, 1.35, BLUE, 0.2, 17, "로봇 팔 + 식탁\n(실제 카메라)").move_to([-5.0, 0.1, 0])

        # Center: UniSim Video Diffusion Model
        unisim = box_label("UniSim\n(Video Diffusion)", 2.7, 2.2, PURPLE, 0.22, 18, "인터넷·인간손·로봇\n통합 사전학습").move_to([-1.25, 0.1, 0])
        a_in = Arrow(o0.get_right(), unisim.get_left(), buff=0.08, color=BLUE, stroke_width=2.6)

        cap = caption_bar("1단계 통합 학습: 인터넷 영상 + 인간 조작 + 로봇 데이터를 하나의 조건부 비디오 확산 모델에 학습")
        self.play(FadeIn(o0), Create(a_in), FadeIn(unisim), FadeIn(cap), run_time=0.9)

        # Right: 3 parallel action condition -> generated next-frame branches
        branches = [
            ("저수준 모터 $a_0$", "$\\Delta x_1, \\Delta \\omega_1$", "미래 $o_1$: 팔 정밀 이동", BLUE, 1.45),
            ("고수준 언어 $a_1$", '"wipe table"', "미래 $o_1$: 식탁 닦기 영상", TEAL, 0.10),
            ("카메라 제어 $a_2$", "<zoom 1.5, 90°>", "미래 $o_1$: 시점 확대 회전", ORANGE, -1.25),
        ]

        cap2 = caption_bar("2단계 행동 분기 생성: 어떤 형태의 행동 조건을 주든 그에 맞는 미래 영상 프레임을 실시간 생성!")
        self.wait(1.4)
        self.play(FadeOut(cap, shift=DOWN * 0.06), run_time=0.22)
        cap = cap2
        self.play(FadeIn(cap, shift=UP * 0.06), run_time=0.35)

        for cond_title, cond_sub, out_txt, col, y in branches:
            cond_b = box_label(cond_title, 2.25, 0.82, col, 0.18, 15, cond_sub).move_to([1.95, y, 0])
            out_b = box_label(out_txt, 2.55, 0.82, GREEN, 0.18, 14).move_to([4.95, y, 0])
            ar1 = Arrow(unisim.get_right() + UP * (y * 0.35), cond_b.get_left(), buff=0.06, color=col, stroke_width=2.2)
            ar2 = Arrow(cond_b.get_right(), out_b.get_left(), buff=0.06, color=GREEN, stroke_width=2.2)
            self.play(Create(ar1), FadeIn(cond_b), Create(ar2), FadeIn(out_b), run_time=0.68)

        # Bottom summary badge
        cap3 = caption_bar("3단계 활용: UniSim 안에서 RL·VLM 정책을 훈련한 뒤 추가 학습 없이 실제 로봇에 Zero-shot 전이!")
        self.wait(1.4)
        self.play(FadeOut(cap, shift=DOWN * 0.06), run_time=0.22)
        cap = cap3
        self.play(FadeIn(cap, shift=UP * 0.06), run_time=0.35)
        self.wait(2.8)
