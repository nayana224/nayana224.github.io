"""Word2Vec: Skip-gram context window pair extraction + King - Man + Woman = Queen semantic vector space."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import numpy as np
from manim import *
from style import *


class Word2VecScene(Scene):
    def construct(self):
        hdr = header_title(
            "Word2Vec: 주변 문맥 예측이 만드는 의미 벡터 공간",
            "Skip-gram(중심 단어 → 주변 단어 예측)과 임베딩 벡터 연산(King − Man + Woman ≈ Queen)",
        )
        self.play(FadeIn(hdr, shift=DOWN * 0.12), run_time=0.6)

        # Left side: Skip-gram sliding window over sentence
        left_title = T("1) Skip-gram 학습 쌍 추출", 19, BLUE).move_to([-3.45, 1.85, 0])
        words = ["The", "quick", "brown", "fox", "jumps"]
        tok_boxes = VGroup(*[
            box_label(w, 1.02, 0.54, GRID, 0.15, 15) for w in words
        ]).arrange(RIGHT, buff=0.12).move_to([-3.45, 0.85, 0])

        # Right side: 2D semantic vector space
        right_title = T("2) 학습된 의미 벡터 공간", 19, TEAL).move_to([3.35, 1.85, 0])
        space_box = RoundedRectangle(width=5.2, height=3.55, corner_radius=0.14, stroke_color=GRID, fill_color=SURFACE, fill_opacity=0.88).move_to([3.35, -0.15, 0])

        divider = DashedLine([0, 2.05, 0], [0, -2.35, 0], color=GRID, stroke_width=1.5)
        self.play(
            Create(divider), FadeIn(left_title), FadeIn(tok_boxes),
            FadeIn(right_title), FadeIn(space_box),
            run_time=0.9,
        )

        # Highlight center word "brown" and its context neighbors (window=2)
        cap = caption_bar("1단계: 중심 단어('brown')를 입력해 주변 문맥 단어들을 맞히도록 가중치 W를 학습")
        center_ring = SurroundingRectangle(tok_boxes[2], color=YELLOW, stroke_width=3.0, buff=0.05)
        ctx_rings = VGroup(*[
            SurroundingRectangle(tok_boxes[i], color=BLUE, stroke_width=2.2, buff=0.04)
            for i in [0, 1, 3, 4]
        ])
        center_tag = T("중심 단어 w(t)", 14, YELLOW).next_to(center_ring, UP, buff=0.12)

        # Training pairs box below sentence
        pair_box = box_label("(brown → quick), (brown → fox), ...", 5.2, 0.56, BLUE, 0.14, 15).move_to([-3.45, -0.45, 0])
        neg_box = box_label("Negative Sampling: 가짜 단어 5~20개만 비교!", 5.2, 0.58, PURPLE, 0.14, 15).move_to([-3.45, -1.45, 0])
        arr_p = Arrow(tok_boxes[2].get_bottom(), pair_box.get_top(), color=YELLOW, stroke_width=2.2, buff=0.08)

        self.play(
            Create(center_ring), FadeIn(center_tag), Create(ctx_rings), FadeIn(cap),
            run_time=1.0,
        )
        self.play(Create(arr_p), FadeIn(pair_box), run_time=0.8)
        self.play(FadeIn(neg_box), run_time=0.7)
        self.wait(0.7)

        # Stage 2: Semantic vector space parallelogram (King - Man + Woman ≈ Queen)
        cap = swap_caption(self, cap, "2단계: 비슷한 문맥에 등장한 단어들이 가까이 모이며 방향 자체가 '의미'가 됨!")
        sc = space_box.get_center()
        p_man   = sc + np.array([-1.55, -0.95, 0])
        p_woman = sc + np.array([ 1.25, -0.95, 0])
        p_king  = sc + np.array([-1.25,  0.95, 0])
        p_queen = sc + np.array([ 1.55,  0.95, 0])

        d_man   = Dot(p_man, radius=0.09, color=BLUE)
        d_woman = Dot(p_woman, radius=0.09, color=ORANGE)
        d_king  = Dot(p_king, radius=0.09, color=BLUE)
        d_queen = Dot(p_queen, radius=0.10, color=GREEN)

        t_man   = T("Man", 16, BLUE).next_to(d_man, DOWN, buff=0.12)
        t_woman = T("Woman", 16, ORANGE).next_to(d_woman, DOWN, buff=0.12)
        t_king  = T("King", 16, BLUE).next_to(d_king, UP, buff=0.12)
        t_queen = T("Queen", 16, GREEN).next_to(d_queen, UP, buff=0.12)

        self.play(
            FadeIn(d_man), FadeIn(t_man), FadeIn(d_woman), FadeIn(t_woman),
            FadeIn(d_king), FadeIn(t_king),
            run_time=0.9,
        )

        # Gender vector arrow: Man -> Woman, copied to King -> Queen!
        v_gender1 = Arrow(p_man, p_woman, buff=0.12, color=YELLOW, stroke_width=3.0)
        v_lbl1 = T("성별 벡터 (+Woman − Man)", 13, YELLOW).next_to(v_gender1, UP, buff=0.14)
        v_royal1 = DashedLine(p_man, p_king, color=TXT2, stroke_width=1.8)
        v_royal2 = DashedLine(p_woman, p_queen, color=TXT2, stroke_width=1.8)

        self.play(Create(v_gender1), FadeIn(v_lbl1), Create(v_royal1), run_time=0.9)

        v_gender2 = Arrow(p_king, p_queen, buff=0.12, color=GREEN, stroke_width=3.2)
        self.play(Create(v_gender2), Create(v_royal2), FadeIn(d_queen, scale=1.4), FadeIn(t_queen), run_time=1.0)

        cap = swap_caption(self, cap, "King − Man + Woman ≈ Queen : 단어가 의미를 담은 밀집 벡터(Embedding)로 표현됨!", GREEN)
        self.wait(2.6)
