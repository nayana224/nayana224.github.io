"""ResNet: Skip Connection forward (F(x)+x) and backward gradient highway (toy example)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
from manim import *
from style import *


def make_skip_path(start_pt, end_top_pt, arch_y, color=GREEN):
    """Build a crisp rounded-corner highway skip arrow arching well above a block."""
    sx, sy = start_pt[0], start_pt[1]
    ex, ey = end_top_pt[0], end_top_pt[1]
    r = 0.16
    path = VMobject(color=color, stroke_width=2.6)
    # Up from wire -> rounded corner -> horizontal bridge -> rounded corner -> down into (+)
    pts = [
        [sx, sy, 0],
        [sx, arch_y - r, 0],
        [sx, arch_y, 0],
        [sx + r, arch_y, 0],
        [ex - r, arch_y, 0],
        [ex, arch_y, 0],
        [ex, arch_y - r, 0],
        [ex, ey + 0.08, 0],
    ]
    path.set_points_smoothly(pts)
    tip = Triangle(fill_color=color, fill_opacity=1.0, stroke_width=0).scale(0.075)
    tip.rotate(PI)  # point downward into (+) node
    tip.move_to([ex, ey + 0.06, 0])
    return VGroup(path, tip), path


class ResNetSkipScene(Scene):
    def construct(self):
        hdr = header_title(
            "ResNet: 지름길(+) 하나가 152층을 살리는 원리",
            "Plain 신경망(기울기 소실) vs Residual 블록(역전파 고속도로) — toy 예시",
        )
        self.play(FadeIn(hdr, shift=DOWN * 0.15), run_time=0.7)

        y_row = 0.45

        # Left: Plain 4-layer stack
        left_lbl = T("Plain 신경망 (지름길 없음)", 21, ORANGE).move_to([-3.45, 1.85, 0])
        p_boxes = VGroup(*[
            box_label(f"Layer {i+1}", 1.38, 0.50, ORANGE, 0.14, 15)
            for i in range(4)
        ]).arrange(RIGHT, buff=0.34).scale(0.84).move_to([-3.45, y_row, 0])
        p_arrows = VGroup(*[
            Arrow(p_boxes[i].get_right(), p_boxes[i+1].get_left(), buff=0.04,
                  stroke_width=2, max_tip_length_to_length_ratio=0.25, color=TXT2)
            for i in range(3)
        ])

        # Right: ResNet 4-block stack with dedicated (+) merge nodes and clean high skip bridges
        right_lbl = T("ResNet (Skip Connection: $F(x)+x$)", 21, TEAL).move_to([3.35, 1.85, 0])

        r_boxes = VGroup()
        plus_nodes = VGroup()
        r_wires = VGroup()
        skip_groups = VGroup()
        skip_curves = []

        # Layout 4 blocks + 4 (+) nodes across x in [0.65, 6.20]
        # Each unit: tap_x -> [Block] -> (+)
        step = 1.38
        x0 = 0.62
        box_w = 0.88
        box_h = 0.46
        plus_r = 0.13
        arch_y = y_row + 0.68  # high above box top (y_row + 0.23), zero overlap!

        # Entry stub before Block 1
        in_stub = Line([x0 - 0.28, y_row, 0], [x0 + 0.12, y_row, 0], color=TXT2, stroke_width=2)
        r_wires.add(in_stub)

        for i in range(4):
            tap_x = x0 + i * step
            bx_center = tap_x + 0.56
            plus_x = tap_x + 1.20

            blk = box_label(f"B{i+1}", box_w, box_h, TEAL, 0.14, 15).move_to([bx_center, y_row, 0])
            r_boxes.add(blk)

            # (+) circle node right after Block i
            circle = Circle(radius=plus_r, stroke_color=GREEN, stroke_width=2.2,
                            fill_color=BG, fill_opacity=1.0).move_to([plus_x, y_row, 0])
            plus_txt = T("+", 15, GREEN).move_to(circle.get_center())
            pnode = VGroup(circle, plus_txt)
            plus_nodes.add(pnode)

            # Horizontal wire tap -> Block -> (+)
            w_in = Arrow(
                [tap_x, y_row, 0], blk.get_left(), buff=0.02,
                stroke_width=2, max_tip_length_to_length_ratio=0.35, color=TXT2
            )
            w_out = Arrow(
                blk.get_right(), circle.get_left(), buff=0.02,
                stroke_width=2, max_tip_length_to_length_ratio=0.35, color=TXT2
            )
            r_wires.add(w_in, w_out)

            # Connect (+) to next tap_x (if not last)
            if i < 3:
                next_tap = x0 + (i + 1) * step
                w_link = Line(circle.get_right(), [next_tap, y_row, 0], color=TXT2, stroke_width=2)
                r_wires.add(w_link)

            # Small junction dot at skip takeoff point
            tap_dot = Dot([tap_x, y_row, 0], radius=0.042, color=GREEN)
            skip_grp, skip_curve = make_skip_path(
                [tap_x, y_row, 0],
                circle.get_top(),
                arch_y,
                color=GREEN,
            )
            skip_groups.add(VGroup(tap_dot, skip_grp))
            skip_curves.append(skip_curve)

        skip_lbl = T("Skip Connection (원본 $x$ 직통)", 13, GREEN).move_to([3.35, arch_y + 0.24, 0])

        divider = DashedLine([0, 2.1, 0], [0, -2.5, 0], color=GRID, stroke_width=1.5)
        self.play(
            Create(divider),
            FadeIn(left_lbl), FadeIn(p_boxes), FadeIn(p_arrows),
            FadeIn(right_lbl), FadeIn(r_boxes), FadeIn(r_wires), FadeIn(plus_nodes),
            Create(skip_groups), FadeIn(skip_lbl),
            run_time=1.3,
        )

        cap = caption_bar("1단계 순전파: $x=10$, 목표 $10.5$ → ResNet은 차이($+0.5$)만 학습")
        self.play(FadeIn(cap), run_time=0.5)

        # Forward numeric example callouts
        fwd_l = box_label("전체 출력 10.5를 매번 새로 생성", 4.7, 0.56, ORANGE, 0.1, 16).move_to([-3.45, -0.45, 0])
        fwd_r = box_label("$x=10$은 직통, $F(x)=+0.5$만 학습!", 4.9, 0.56, TEAL, 0.1, 16).move_to([3.35, -0.45, 0])
        self.play(FadeIn(fwd_l), FadeIn(fwd_r), run_time=0.8)
        self.wait(1.0)

        # Backward gradient comparison bars (real computed values: 0.4^k vs >= 1.0 via +1 identity path)
        cap2 = caption_bar("2단계 역전파: 각 층 미분값이 $0.4$일 때 앞층까지 도달하는 기울기 크기")
        self.wait(1.2)
        self.play(FadeOut(cap, shift=DOWN * 0.06), run_time=0.22)
        cap = cap2
        self.play(FadeIn(cap, shift=UP * 0.06), run_time=0.35)

        p_grads = [1.0, 0.4, 0.16, 0.064, 0.026]

        p_bar_bg = VGroup()
        p_bars = VGroup()
        p_vals = VGroup()
        r_bar_bg = VGroup()
        r_bars = VGroup()
        r_vals = VGroup()

        for i in range(4):
            x_p = p_boxes[i].get_center()[0]
            bg_p = Rectangle(width=0.5, height=1.22, stroke_color=GRID, fill_color=SURFACE, fill_opacity=0.8).move_to([x_p, -1.65, 0])
            val_p = p_grads[4 - i]
            h_p = max(0.05, 1.16 * val_p)
            bar_p = Rectangle(width=0.44, height=h_p, stroke_width=0, fill_color=RED if val_p < 0.2 else ORANGE, fill_opacity=0.92)
            bar_p.move_to([x_p, bg_p.get_bottom()[1] + h_p / 2 + 0.02, 0])
            lbl_p = T(f"{val_p:.2f}", 14, RED if val_p < 0.2 else TXT).next_to(bg_p, DOWN, buff=0.08)
            p_bar_bg.add(bg_p); p_bars.add(bar_p); p_vals.add(lbl_p)

            x_r = r_boxes[i].get_center()[0]
            bg_r = Rectangle(width=0.5, height=1.22, stroke_color=GRID, fill_color=SURFACE, fill_opacity=0.8).move_to([x_r, -1.65, 0])
            bar_r = Rectangle(width=0.44, height=1.14, stroke_width=0, fill_color=GREEN, fill_opacity=0.88)
            bar_r.move_to([x_r, bg_r.get_bottom()[1] + 1.14 / 2 + 0.02, 0])
            lbl_r = T("≥1.0", 14, GREEN).next_to(bg_r, DOWN, buff=0.08)
            r_bar_bg.add(bg_r); r_bars.add(bar_r); r_vals.add(lbl_r)

        self.play(FadeIn(p_bar_bg), FadeIn(r_bar_bg), run_time=0.4)

        # Animate backward pulse from layer 4 -> layer 1 along the skip highway
        for i in reversed(range(4)):
            dot_p = Dot(p_boxes[i].get_center(), color=RED, radius=0.09)
            dot_r = Dot(plus_nodes[i].get_top(), color=GREEN, radius=0.09)
            self.play(
                FadeIn(dot_p), FadeIn(dot_r),
                MoveAlongPath(dot_r, skip_curves[i].copy().reverse_direction()),
                GrowFromEdge(p_bars[i], DOWN), FadeIn(p_vals[i]),
                GrowFromEdge(r_bars[i], DOWN), FadeIn(r_vals[i]),
                run_time=0.75,
            )
            self.play(FadeOut(dot_p), FadeOut(dot_r), run_time=0.18)

        formula = T(r"$\frac{\partial(F(x)+x)}{\partial x} = \frac{\partial F(x)}{\partial x} + 1 \;\Rightarrow\;$ 기울기가 소실 없이 맨 앞층까지 직통!", 19, GREEN).to_edge(DOWN, buff=0.20)
        self.wait(1.4)
        self.play(FadeOut(cap, shift=DOWN * 0.06), run_time=0.22)
        cap = formula
        self.play(FadeIn(cap, shift=UP * 0.06), run_time=0.35)
        self.wait(2.8)
