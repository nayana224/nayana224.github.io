"""DreamerV3: Decoder-free RSSM latent imagination rollout + symlog reward compression (toy example)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
from manim import *
from style import *


class DreamerV3RSSMScene(Scene):
    def construct(self):
        hdr = header_title(
            "DreamerV3: 디코더 없는 잠재 상상(RSSM) + symlog 안정화",
            "픽셀을 다시 그리지 않고 압축 공간에서 15스텝 앞을 상상하며, symlog로 보상 스케일을 자동 통일 — toy 예시",
        )
        self.play(FadeIn(hdr, shift=DOWN * 0.12), run_time=0.6)

        # Top section: Latent imagination chain (x1 -> (h1,z1) -> (h2,z2) -> (h3,z3) -> (h4,z4))
        top_lbl = T("잠재 공간 상상 롤아웃 (디코더 OFF · 픽셀 복원 없음!)", 18, PURPLE).move_to([0, 1.85, 0])
        x1 = box_label("초기 화면 $x_1$", 1.75, 0.72, BLUE, 0.2, 15).move_to([-5.0, 0.9, 0])

        states = VGroup(*[
            box_label(f"$(h_{i}, z_{i})$", 1.55, 0.72, PURPLE if i > 1 else TEAL, 0.22, 16,
                      "실제 인코딩" if i == 1 else f"상상 +{i-1}스텝")
            for i in range(1, 5)
        ]).arrange(RIGHT, buff=0.62).move_to([1.15, 0.9, 0])

        enc_arr = Arrow(x1.get_right(), states[0].get_left(), buff=0.06, color=BLUE, stroke_width=2.4)
        enc_lbl = T("Enc", 13, BLUE).next_to(enc_arr, UP, buff=0.05)
        step_arrs = VGroup(*[
            Arrow(states[i].get_right(), states[i+1].get_left(), buff=0.06, color=PURPLE, stroke_width=2.5)
            for i in range(3)
        ])
        act_lbls = VGroup(*[
            T(f"$a_{i+1}$", 14, YELLOW).next_to(step_arrs[i], UP, buff=0.04)
            for i in range(3)
        ])
        rv_tags = VGroup(*[
            T(f"$\\hat{{r}}_{i+1}, \\hat{{v}}_{i+1}$", 14, GREEN).next_to(states[i], DOWN, buff=0.14)
            for i in range(4)
        ])

        cap = caption_bar("1단계 RSSM 잠재 상상: 첫 화면 $x_1$만 보고 $(h_t, z_t)$ 공간에서 15스텝 앞 보상·가치를 초고속 예측!")
        self.play(FadeIn(top_lbl), FadeIn(x1), Create(enc_arr), FadeIn(enc_lbl), FadeIn(states[0]), FadeIn(rv_tags[0]), FadeIn(cap), run_time=0.9)
        for i in range(3):
            self.play(Create(step_arrs[i]), FadeIn(act_lbls[i]), FadeIn(states[i+1]), FadeIn(rv_tags[i+1]), run_time=0.55)

        # Divider
        div = DashedLine([-6.0, -0.15, 0], [6.0, -0.15, 0], color=GRID, stroke_width=1.4)
        self.play(Create(div), run_time=0.3)

        # Bottom section: symlog(x) = sign(x) * ln(|x| + 1) real computed table/bars
        sym_title = T("핵심 트릭: $\\mathrm{symlog}(x) = \\mathrm{sign}(x)\\ln(|x|+1)$ — 어떤 보상 크기든 같은 스케일로 압축!", 17, TEAL).move_to([0, -0.52, 0])
        raw_vals = [1, 10, 1000, 1_000_000]
        raw_strs = ["1", "10", "1,000", "1,000,000"]
        sym_vals = [np.log(v + 1) for v in raw_vals]  # 0.69, 2.40, 6.91, 13.82

        rows = VGroup()
        for idx, (rs, sv) in enumerate(zip(raw_strs, sym_vals)):
            x_c = -4.2 + idx * 2.8
            card = RoundedRectangle(width=2.45, height=1.28, corner_radius=0.1, stroke_color=GRID, fill_color=SURFACE, fill_opacity=0.88).move_to([x_c, -1.5, 0])
            r_t = T(f"원래 보상: {rs}", 14, ORANGE).move_to([x_c, -1.12, 0])
            arr = T("↓ symlog", 12, TXT2).move_to([x_c, -1.45, 0])
            s_t = T(f"{sv:.2f}", 20, GREEN).move_to([x_c, -1.82, 0])
            rows.add(VGroup(card, r_t, arr, s_t))

        cap2 = caption_bar("2단계 symlog 압축: 보상이 1점이든 100만 점이든 0.69~13.82 범위로 압축 → 튜닝 0번으로 150개 환경 정복!")
        self.wait(1.4)
        self.play(FadeOut(cap, shift=DOWN * 0.06), run_time=0.22)
        cap = cap2
        self.play(
            FadeIn(cap, shift=UP * 0.06),
            FadeIn(sym_title),
            LaggedStart(*[FadeIn(r, shift=UP * 0.2) for r in rows], lag_ratio=0.18),
            run_time=1.3,
        )
        self.wait(2.8)
