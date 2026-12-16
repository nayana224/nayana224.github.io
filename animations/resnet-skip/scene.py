"""ResNet: Skip Connection forward (F(x)+x) and backward gradient highway (toy example)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
from manim import *
from style import *


class ResNetSkipScene(Scene):
    def construct(self):
        hdr = header_title(
            "ResNet: 지름길(+) 하나가 152층을 살리는 원리",
            "Plain 신경망(기울기 소실) vs Residual 블록(역전파 고속도로) — toy 예시",
        )
        self.play(FadeIn(hdr, shift=DOWN * 0.15), run_time=0.7)

        # Left: Plain 4-layer stack
        left_lbl = T("Plain 신경망 (지름길 없음)", 21, ORANGE).move_to([-3.4, 1.85, 0])
        p_boxes = VGroup(*[
            box_label(f"Layer {i+1}", 1.5, 0.52, ORANGE, 0.14, 16)
            for i in range(4)
        ]).arrange(RIGHT, buff=0.35).scale(0.82).move_to([-3.4, 0.6, 0])
        p_arrows = VGroup(*[
            Arrow(p_boxes[i].get_right(), p_boxes[i+1].get_left(), buff=0.04,
                  stroke_width=2, max_tip_length_to_length_ratio=0.25, color=TXT2)
            for i in range(3)
        ])

        # Right: ResNet 4-block stack with skip curves
        right_lbl = T("ResNet (Skip Connection: $F(x)+x$)", 21, TEAL).move_to([3.3, 1.85, 0])
        r_boxes = VGroup(*[
            box_label(f"Block {i+1}", 1.5, 0.52, TEAL, 0.14, 16)
            for i in range(4)
        ]).arrange(RIGHT, buff=0.35).scale(0.82).move_to([3.3, 0.6, 0])
        r_arrows = VGroup(*[
            Arrow(r_boxes[i].get_right(), r_boxes[i+1].get_left(), buff=0.04,
                  stroke_width=2, max_tip_length_to_length_ratio=0.25, color=TXT2)
            for i in range(3)
        ])
        skips = VGroup(*[
            CurvedArrow(
                b.get_left() + LEFT * 0.12 + UP * 0.05,
                b.get_right() + RIGHT * 0.12 + UP * 0.05,
                angle=-0.95, color=GREEN, stroke_width=2.6, tip_length=0.14
            )
            for b in r_boxes
        ])
        plus_tags = VGroup(*[
            T("+", 16, GREEN).next_to(skips[i], UP, buff=0.02)
            for i in range(4)
        ])

        divider = DashedLine([0, 2.1, 0], [0, -2.5, 0], color=GRID, stroke_width=1.5)
        self.play(
            Create(divider),
            FadeIn(left_lbl), FadeIn(p_boxes), FadeIn(p_arrows),
            FadeIn(right_lbl), FadeIn(r_boxes), FadeIn(r_arrows),
            Create(skips), FadeIn(plus_tags),
            run_time=1.2,
        )

        cap = caption_bar("1단계 순전파: $x=10$, 목표 $10.5$ → ResNet은 차이($+0.5$)만 학습")
        self.play(FadeIn(cap), run_time=0.5)

        # Forward numeric example callouts
        fwd_l = box_label("전체 출력 10.5를 매번 새로 생성", 4.7, 0.58, ORANGE, 0.1, 16).move_to([-3.4, -0.45, 0])
        fwd_r = box_label("$x=10$은 직통, $F(x)=+0.5$만 학습!", 4.9, 0.58, TEAL, 0.1, 16).move_to([3.3, -0.45, 0])
        self.play(FadeIn(fwd_l), FadeIn(fwd_r), run_time=0.8)
        self.wait(1.0)

        # Backward gradient comparison bars (real computed values: 0.4^k vs 1 + 0.4)
        cap2 = caption_bar("2단계 역전파: 각 층 미분값이 $0.4$일 때 앞층까지 도달하는 기울기 크기")
        self.wait(1.4)
        self.play(FadeOut(cap, shift=DOWN * 0.06), run_time=0.22)
        cap = cap2
        self.play(FadeIn(cap, shift=UP * 0.06), run_time=0.35)

        p_grads = [1.0, 0.4, 0.16, 0.064, 0.026]
        r_grads = [1.0, 1.0, 1.0, 1.0, 1.0]  # lower bound via +1 identity path

        p_bar_bg = VGroup()
        p_bars = VGroup()
        p_vals = VGroup()
        r_bar_bg = VGroup()
        r_bars = VGroup()
        r_vals = VGroup()

        for i in range(4):
            x_p = p_boxes[i].get_center()[0]
            bg_p = Rectangle(width=0.5, height=1.25, stroke_color=GRID, fill_color=SURFACE, fill_opacity=0.8).move_to([x_p, -1.65, 0])
            val_p = p_grads[4 - i]
            h_p = max(0.05, 1.2 * val_p)
            bar_p = Rectangle(width=0.44, height=h_p, stroke_width=0, fill_color=RED if val_p < 0.2 else ORANGE, fill_opacity=0.92)
            bar_p.move_to([x_p, bg_p.get_bottom()[1] + h_p / 2 + 0.02, 0])
            lbl_p = T(f"{val_p:.2f}", 14, RED if val_p < 0.2 else TXT).next_to(bg_p, DOWN, buff=0.08)
            p_bar_bg.add(bg_p); p_bars.add(bar_p); p_vals.add(lbl_p)

            x_r = r_boxes[i].get_center()[0]
            bg_r = Rectangle(width=0.5, height=1.25, stroke_color=GRID, fill_color=SURFACE, fill_opacity=0.8).move_to([x_r, -1.65, 0])
            bar_r = Rectangle(width=0.44, height=1.18, stroke_width=0, fill_color=GREEN, fill_opacity=0.88)
            bar_r.move_to([x_r, bg_r.get_bottom()[1] + 1.18 / 2 + 0.02, 0])
            lbl_r = T("≥1.0", 14, GREEN).next_to(bg_r, DOWN, buff=0.08)
            r_bar_bg.add(bg_r); r_bars.add(bar_r); r_vals.add(lbl_r)

        self.play(FadeIn(p_bar_bg), FadeIn(r_bar_bg), run_time=0.4)

        # Animate backward pulse from layer 4 -> layer 1
        for i in reversed(range(4)):
            dot_p = Dot(p_boxes[i].get_center(), color=RED, radius=0.09)
            dot_r = Dot(skips[i].get_top(), color=GREEN, radius=0.09)
            self.play(
                FadeIn(dot_p), FadeIn(dot_r),
                GrowFromEdge(p_bars[i], DOWN), FadeIn(p_vals[i]),
                GrowFromEdge(r_bars[i], DOWN), FadeIn(r_vals[i]),
                run_time=0.65,
            )
            self.play(FadeOut(dot_p), FadeOut(dot_r), run_time=0.2)

        formula = T(r"$\frac{\partial(F(x)+x)}{\partial x} = \frac{\partial F(x)}{\partial x} + 1 \;\Rightarrow\;$ 기울기가 소실 없이 맨 앞층까지 직통!", 19, GREEN).to_edge(DOWN, buff=0.20)
        self.wait(1.4)
        self.play(FadeOut(cap, shift=DOWN * 0.06), run_time=0.22)
        cap = formula
        self.play(FadeIn(cap, shift=UP * 0.06), run_time=0.35)
        self.wait(2.8)
