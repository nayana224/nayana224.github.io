"""DeepLabV3+: Atrous Convolution dilation + ASPP multi-scale context (toy example)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
from manim import *
from style import *


class DeepLabAtrousScene(Scene):
    def construct(self):
        hdr = header_title(
            "DeepLabV3+: Atrous Conv와 ASPP의 다중 스케일 문맥",
            "파라미터 수(9개)는 그대로 두고 구멍(rate)만 벌려 넓은 시야를 동시에 본다 — toy 예시",
        )
        self.play(FadeIn(hdr, shift=DOWN * 0.12), run_time=0.6)

        # Left: 7x7 feature map grid
        cell = 0.48
        grid_origin = np.array([-3.7, -0.1, 0])
        grid = VGroup()
        centers = {}
        for r in range(7):
            for c in range(7):
                pos = grid_origin + np.array([(c - 3) * cell, (3 - r) * cell, 0])
                sq = Square(cell * 0.92, stroke_color=GRID, stroke_width=1.2, fill_color=SURFACE, fill_opacity=0.75).move_to(pos)
                grid.add(sq)
                centers[(r, c)] = pos

        grid_lbl = T("7×7 Feature Map (파라미터 = 9개 고정)", 18, TXT2).next_to(grid, UP, buff=0.16)
        self.play(FadeIn(grid), FadeIn(grid_lbl), run_time=0.7)

        def kernel_dots(rate, color):
            pts = [centers[(3 + dr * rate, 3 + dc * rate)] for dr in (-1, 0, 1) for dc in (-1, 0, 1)]
            dots = VGroup(*[Dot(p, radius=0.11, color=color) for p in pts])
            span = (2 * rate + 1) * cell
            box = Square(span, stroke_color=color, stroke_width=2.4, fill_color=color, fill_opacity=0.1).move_to(centers[(3, 3)])
            return VGroup(box, dots)

        k1 = kernel_dots(1, BLUE)
        r_tag = T("Standard 3×3 (rate = 1) · 시야 3×3", 18, BLUE).next_to(grid, DOWN, buff=0.16)
        cap = caption_bar("일반 3×3 Conv: 바로 인접한 3×3 픽셀만 좁게 확인")
        self.play(FadeIn(k1), FadeIn(r_tag), FadeIn(cap), run_time=0.8)
        self.wait(0.8)

        k2 = kernel_dots(2, TEAL)
        r_tag2 = T("Atrous 3×3 (rate = 2) · 시야 5×5", 18, TEAL).next_to(grid, DOWN, buff=0.16)
        cap2 = caption_bar("rate = 2: 해상도를 줄이지 않고도 9개 가중치로 5×5 범위를 포착!")
        self.wait(1.4)
        self.play(FadeOut(cap, shift=DOWN * 0.06), run_time=0.22)
        cap = cap2
        self.play(Transform(k1, k2), Transform(r_tag, r_tag2), FadeIn(cap, shift=UP * 0.06), run_time=1.0)
        self.wait(0.8)

        k3 = kernel_dots(3, ORANGE)
        r_tag3 = T("Atrous 3×3 (rate = 3) · 시야 7×7", 18, ORANGE).next_to(grid, DOWN, buff=0.16)
        cap3 = caption_bar("rate = 3: 같은 파라미터 9개로 7×7 전역 문맥까지 한 번에 확인!")
        self.wait(1.4)
        self.play(FadeOut(cap, shift=DOWN * 0.06), run_time=0.22)
        cap = cap3
        self.play(Transform(k1, k3), Transform(r_tag, r_tag3), FadeIn(cap, shift=UP * 0.06), run_time=1.0)
        self.wait(0.6)

        # Right: ASPP parallel branches -> Concat -> Decoder + Low-level
        aspp_title = T("ASPP: 여러 rate를 병렬로 동시에 결합", 19, PURPLE).move_to([2.9, 1.85, 0])
        branches = VGroup(
            box_label("1×1 Conv", 1.85, 0.46, BLUE, 0.18, 15),
            box_label("Atrous r=6", 1.85, 0.46, TEAL, 0.18, 15),
            box_label("Atrous r=12", 1.85, 0.46, ORANGE, 0.18, 15),
            box_label("Atrous r=18", 1.85, 0.46, YELLOW, 0.18, 15),
            box_label("Global Pool", 1.85, 0.46, PURPLE, 0.18, 15),
        ).arrange(DOWN, buff=0.14).move_to([1.55, -0.05, 0])

        concat_box = box_label("Concat\n+ 1×1", 1.35, 0.95, GREEN, 0.2, 16).move_to([3.95, 0.45, 0])
        low_box = box_label("Low-level\n경계 특징", 1.35, 0.72, BLUE, 0.18, 15).move_to([3.95, -0.95, 0])
        dec_box = box_label("Decoder\n(×4 복원)", 1.45, 0.82, GREEN, 0.26, 16).move_to([5.65, -0.25, 0])

        b_arrows = VGroup(*[
            Arrow(b.get_right(), concat_box.get_left(), buff=0.06, stroke_width=1.8, color=TXT2, tip_length=0.12)
            for b in branches
        ])
        d_arr1 = Arrow(concat_box.get_right(), dec_box.get_left() + UP * 0.15, buff=0.06, color=GREEN, stroke_width=2.4)
        d_arr2 = Arrow(low_box.get_right(), dec_box.get_left() + DOWN * 0.15, buff=0.06, color=BLUE, stroke_width=2.4)

        cap4 = caption_bar("ASPP(다중 스케일 문맥) + 경량 Decoder(Low-level 경계) = DeepLabV3+!")
        self.wait(1.3)
        self.play(FadeOut(cap, shift=DOWN * 0.06), run_time=0.22)
        cap = cap4
        self.play(
            FadeIn(cap, shift=UP * 0.06),
            FadeIn(aspp_title), FadeIn(branches),
            run_time=0.8,
        )
        self.play(Create(b_arrows), FadeIn(concat_box), run_time=0.8)
        self.play(FadeIn(low_box), Create(d_arr1), Create(d_arr2), FadeIn(dec_box), run_time=0.9)
        self.wait(2.8)
