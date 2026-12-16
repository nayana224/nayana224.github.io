"""World Models (2018): V(VAE) + M(MDN-RNN) + C(Controller) switching into Dream Training loop (toy example)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
from manim import *
from style import *


class WorldModelsDreamScene(Scene):
    def construct(self):
        hdr = header_title(
            "World Models (2018): V·M·C 3조각과 '꿈속 훈련'",
            "현실 화면을 압축(V)하고 미래를 확률 예측(M)한 뒤, 실제 환경을 끄고 꿈속에서 제어기(C)를 훈련 — toy 예시",
        )
        self.play(FadeIn(hdr, shift=DOWN * 0.12), run_time=0.6)

        env = box_label("실제 환경 (Env)", 2.3, 0.85, ORANGE, 0.18, 17, "픽셀 화면 (64×64×3)").move_to([-4.9, 0.75, 0])

        # World Model dashed container around V and M
        wm_frame = DashedVMobject(
            RoundedRectangle(width=5.8, height=2.55, corner_radius=0.16, stroke_color=BLUE, stroke_width=2.0),
            num_dashes=42,
        ).move_to([-0.25, 0.75, 0])
        wm_lbl = T("World Model (머릿속 시뮬레이터)", 16, BLUE).next_to(wm_frame, UP, buff=0.10)

        v_box = box_label("V (VAE · 눈)", 2.35, 1.05, BLUE, 0.2, 17, "32차원 잠재 $z_t$").move_to([-1.75, 0.75, 0])
        m_box = box_label("M (MDN-RNN · 상상)", 2.75, 1.05, PURPLE, 0.2, 16, "$P(z_{t+1}|a_t,z_t,h_t)$").move_to([1.25, 0.75, 0])

        c_box = box_label("C (Controller)", 2.45, 1.05, GREEN, 0.22, 17, "$a_t=W[z_t,h_t]+b$").move_to([4.85, 0.75, 0])

        a_ev = Arrow(env.get_right(), v_box.get_left(), buff=0.08, color=ORANGE, stroke_width=2.4)
        a_vm = Arrow(v_box.get_right(), m_box.get_left(), buff=0.08, color=BLUE, stroke_width=2.4)
        a_mc = Arrow(m_box.get_right(), c_box.get_left(), buff=0.08, color=PURPLE, stroke_width=2.4)
        z_tag = T("$z_t$", 16, BLUE).next_to(a_vm, UP, buff=0.06)
        h_tag = T("$z_t, h_t$", 15, PURPLE).next_to(a_mc, UP, buff=0.06)

        # Action feedback arrow routed cleanly BELOW wm_frame so it never grazes V or M boxes
        real_fb = CurvedArrow(c_box.get_bottom() + DOWN * 0.12, env.get_bottom() + DOWN * 0.12, angle=-0.46, color=ORANGE, stroke_width=2.4)
        real_fb_lbl = T("행동 $a_t$ (실제 환경 상호작용)", 15, ORANGE).next_to(real_fb, DOWN, buff=0.10)

        cap = caption_bar("1단계 월드 모델 학습: V가 장면을 32개 숫자로 압축하고, M이 다음 장면의 확률 분포를 배움")
        self.play(
            FadeIn(env), Create(wm_frame), FadeIn(wm_lbl),
            FadeIn(v_box), FadeIn(m_box), FadeIn(c_box),
            Create(a_ev), Create(a_vm), Create(a_mc), FadeIn(z_tag), FadeIn(h_tag),
            Create(real_fb), FadeIn(real_fb_lbl), FadeIn(cap),
            run_time=1.4,
        )
        self.wait(1.0)

        # Phase 2: Turn OFF real environment -> Dream Loop between M and C!
        off_badge = box_label("실제 환경 OFF!", 2.1, 0.48, RED, 0.3, 15).move_to(env.get_center())
        dream_fb = CurvedArrow(c_box.get_bottom() + DOWN * 0.05, m_box.get_bottom() + DOWN * 0.05, angle=-0.45, color=GREEN, stroke_width=3.2)
        dream_lbl = T("꿈속 훈련 루프: $a_t \\to M \\to \\hat{z}_{t+1} \\to C$ (안전·초고속!)", 16, GREEN).next_to(wm_frame, DOWN, buff=0.22).shift(RIGHT * 1.4)

        cap2 = caption_bar("2단계 꿈속 훈련(Training Inside a Dream): 실제 환경을 끄고 M이 만든 가상 꿈속에서 C를 수만 번 훈련!")
        self.wait(1.4)
        self.play(FadeOut(cap, shift=DOWN * 0.06), run_time=0.22)
        cap = cap2
        self.play(
            FadeIn(cap, shift=UP * 0.06),
            env.animate.set_opacity(0.25),
            a_ev.animate.set_opacity(0.18),
            FadeOut(real_fb), FadeOut(real_fb_lbl),
            FadeIn(off_badge),
            Create(dream_fb), FadeIn(dream_lbl),
            run_time=1.3,
        )

        # Pulse a dot around the dream loop M -> C -> M twice
        pulse = Dot(m_box.get_right(), radius=0.11, color=YELLOW)
        self.play(FadeIn(pulse), run_time=0.2)
        for _ in range(2):
            self.play(MoveAlongPath(pulse, a_mc), run_time=0.55)
            self.play(MoveAlongPath(pulse, dream_fb), run_time=0.75)
        self.play(FadeOut(pulse), run_time=0.2)
        self.wait(2.8)
