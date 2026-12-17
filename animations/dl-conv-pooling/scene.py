"""CNN core operations: 3x3 Convolution sliding dot-product + 2x2 Max Pooling."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import numpy as np
from manim import *
from style import *


def make_grid(mat, cell=0.66, stroke=GRID, fill=SURFACE, txt_color=TXT, font_size=18):
    rows, cols = mat.shape
    cells = VGroup()
    texts = VGroup()
    for r in range(rows):
        for c in range(cols):
            sq = Square(
                side_length=cell, stroke_color=stroke, stroke_width=1.8,
                fill_color=fill, fill_opacity=0.92,
            ).move_to([(c - (cols - 1) / 2) * cell, ((rows - 1) / 2 - r) * cell, 0])
            t = T(str(int(mat[r, c])), font_size, txt_color).move_to(sq.get_center())
            cells.add(sq)
            texts.add(t)
    return VGroup(cells, texts), cells, texts


class ConvPoolingScene(Scene):
    def construct(self):
        hdr = header_title(
            "CNN 핵심 연산: 3×3 Convolution과 2×2 Max Pooling",
            "같은 3×3 필터가 슬라이딩하며 특징을 뽑고(Weight Sharing), Max Pooling으로 압축",
        )
        self.play(FadeIn(hdr, shift=DOWN * 0.12), run_time=0.6)

        inp = np.array([
            [1, 0, 2, 1],
            [0, 2, 1, 0],
            [1, 1, 0, 2],
            [2, 0, 1, 1],
        ])
        ker = np.array([
            [1, 0, 1],
            [0, 1, 0],
            [1, 0, 1],
        ])
        out = np.zeros((2, 2), dtype=int)
        for r in range(2):
            for c in range(2):
                out[r, c] = int((inp[r:r+3, c:c+3] * ker).sum())
        # Verify: (0,0)->1+2+2+1+0=6? Wait: 1*1+2*1+2*1+1*1+0*1=6, (0,1)->0+1+1+1+2=5, (1,0)->0+1+1+2+1=5, (1,1)->2+0+0+0+1=3

        cell = 0.66
        inp_grp, inp_cells, _ = make_grid(inp, cell=cell)
        inp_grp.move_to([-4.1, -0.1, 0])
        inp_lbl = T("입력 이미지 (4×4)", 18, BLUE).next_to(inp_grp, UP, buff=0.25)

        ker_grp, _, _ = make_grid(ker, cell=0.50, stroke=PURPLE, fill="#2d2640", txt_color=PURPLE, font_size=16)
        ker_grp.move_to([-0.75, 0.35, 0])
        ker_lbl = T("3×3 필터 (공유 가중치)", 16, PURPLE).next_to(ker_grp, UP, buff=0.18)
        conv_op = T("*", 28, TXT2).move_to([-2.2, 0.1, 0])
        eq_op = T("=", 26, TXT2).move_to([0.75, 0.1, 0])

        # Output 2x2 feature map (initially empty boxes)
        out_boxes = VGroup()
        for r in range(2):
            for c in range(2):
                sq = Square(
                    side_length=cell, stroke_color=TEAL, stroke_width=2.0,
                    fill_color=SURFACE, fill_opacity=0.9,
                ).move_to([2.1 + (c - 0.5) * cell, -0.1 + (0.5 - r) * cell, 0])
                out_boxes.add(sq)
        out_lbl = T("Feature Map (2×2)", 18, TEAL).next_to(out_boxes, UP, buff=0.25)

        self.play(
            FadeIn(inp_grp), FadeIn(inp_lbl),
            FadeIn(conv_op), FadeIn(ker_grp), FadeIn(ker_lbl),
            FadeIn(eq_op), FadeIn(out_boxes), FadeIn(out_lbl),
            run_time=1.0,
        )

        # Sliding 3x3 highlight frame on input
        cap = caption_bar("1단계 Convolution: 3×3 필터를 겹쳐 원소별 곱한 뒤 모두 더함 (Stride = 1)")
        self.play(FadeIn(cap), run_time=0.4)

        def patch_center(r, c):
            # Center of 3x3 subgrid starting at (r, c) is cell (r+1, c+1)
            return inp_cells[(r + 1) * 4 + (c + 1)].get_center()

        win = Square(
            side_length=cell * 3, stroke_color=BLUE, stroke_width=3.6,
            fill_color=BLUE, fill_opacity=0.16,
        ).move_to(patch_center(0, 0))
        calc_box = box_label("원소별 곱의 합 계산 중...", 3.4, 0.58, BLUE, 0.12, 16).move_to([-0.75, -1.25, 0])
        self.play(Create(win), FadeIn(calc_box), run_time=0.6)

        out_txts = VGroup()
        positions = [(0, 0), (0, 1), (1, 0), (1, 1)]
        for idx, (r, c) in enumerate(positions):
            val = out[r, c]
            if idx > 0:
                self.play(win.animate.move_to(patch_center(r, c)), run_time=0.55)
            new_calc = box_label(f"위치 ({r},{c}) → 합 = {val}", 3.4, 0.58, TEAL, 0.14, 16).move_to([-0.75, -1.25, 0])
            t_val = T(str(val), 20, TEAL).move_to(out_boxes[idx].get_center())
            out_txts.add(t_val)
            self.play(
                FadeOut(calc_box), FadeIn(new_calc),
                out_boxes[idx].animate.set_fill(TEAL, opacity=0.22),
                FadeIn(t_val, scale=1.2),
                run_time=0.65,
            )
            calc_box = new_calc
            self.wait(0.35)

        # Stage 2: 2x2 Max Pooling -> single compressed max cell
        cap = swap_caption(self, cap, "2단계 Max Pooling: 2×2 영역에서 가장 큰 핵심 값(6)만 남겨 크기 축소!")
        pool_arr = Arrow([2.95, -0.1, 0], [3.95, -0.1, 0], color=ORANGE, stroke_width=3.0, buff=0.05)
        pool_tag = VGroup(T("Max Pool", 14, ORANGE), T("2×2", 14, ORANGE)).arrange(DOWN, buff=0.04).next_to(pool_arr, UP, buff=0.10)
        pool_sq = Square(
            side_length=0.82, stroke_color=ORANGE, stroke_width=2.8,
            fill_color=ORANGE, fill_opacity=0.22,
        ).move_to([4.65, -0.1, 0])
        max_val = int(out.max())
        pool_txt = T(str(max_val), 24, ORANGE).move_to(pool_sq.get_center())
        pool_lbl = T("압축 출력", 17, ORANGE).next_to(pool_sq, UP, buff=0.25)

        max_idx = int(np.argmax(out.flatten()))
        max_ring = SurroundingRectangle(out_boxes[max_idx], color=ORANGE, buff=0.03, stroke_width=3.2)

        self.play(
            Create(max_ring), Create(pool_arr), FadeIn(pool_tag),
            FadeIn(pool_sq), FadeIn(pool_lbl), FadeIn(pool_txt, scale=1.25),
            run_time=1.1,
        )
        cap = swap_caption(self, cap, "필터 공유로 파라미터를 아끼고, Max Pooling으로 작은 위치 이동에도 강인해짐!", GREEN)
        self.wait(2.6)
