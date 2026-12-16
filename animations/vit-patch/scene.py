"""ViT: Splitting a 2D image into patches, adding [CLS] + position tags, global layer-1 attention (toy example)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
from manim import *
from style import *


class ViTPatchScene(Scene):
    def construct(self):
        hdr = header_title(
            "ViT: 2D 사진을 16×16 조각으로 잘라 단어처럼 읽다",
            "Patchify → 1D 토큰 시퀀스 + [CLS]·위치번호 → 1층부터 전역 Self-Attention — toy 예시",
        )
        self.play(FadeIn(hdr, shift=DOWN * 0.12), run_time=0.6)

        # 3x3 toy image (9 patches)
        palette = [
            BLUE, BLUE, YELLOW,
            BLUE, ORANGE, ORANGE,
            GREEN, GREEN, TEAL,
        ]
        p_size = 0.72
        img_center = np.array([-4.0, 0.25, 0])
        patches = VGroup()
        nums = VGroup()
        for idx in range(9):
            r, c = divmod(idx, 3)
            pos = img_center + np.array([(c - 1) * p_size, (1 - r) * p_size, 0])
            sq = Square(p_size * 0.94, fill_color=palette[idx], fill_opacity=0.68, stroke_color=TXT, stroke_width=1.8).move_to(pos)
            lb = T(str(idx + 1), 17, TXT).move_to(pos)
            patches.add(VGroup(sq, lb))

        img_lbl = T("입력 이미지 (3×3 패치 예시)", 18, TXT2).next_to(patches, DOWN, buff=0.22)
        cap = caption_bar("1단계 Patchify: 2D 이미지를 바둑판 조각(실제 ViT는 16×16, 총 196개)으로 분할")
        self.play(FadeIn(patches), FadeIn(img_lbl), FadeIn(cap), run_time=0.8)
        self.wait(0.6)

        # Copy patches and fly them into a 1D horizontal token sequence on the right/center
        tokens = VGroup()
        for idx in range(9):
            sq = Square(0.56, fill_color=palette[idx], fill_opacity=0.68, stroke_color=TXT, stroke_width=1.6)
            lb = T(str(idx + 1), 15, TXT).move_to(sq.get_center())
            tokens.add(VGroup(sq, lb))

        cls_sq = Square(0.56, fill_color=PURPLE, fill_opacity=0.82, stroke_color=TXT, stroke_width=2.0)
        cls_lb = T("CLS", 13, TXT).move_to(cls_sq.get_center())
        cls_tok = VGroup(cls_sq, cls_lb)

        seq = VGroup(cls_tok, *tokens).arrange(RIGHT, buff=0.14).move_to([1.65, 0.55, 0])

        cap2 = caption_bar("2단계 일렬 펼치기(Linear Projection) + 맨 앞에 요약 상자 [CLS] 토큰 추가")
        self.wait(1.4)
        self.play(FadeOut(cap, shift=DOWN * 0.06), run_time=0.22)
        cap = cap2
        self.play(FadeIn(cap, shift=UP * 0.06), run_time=0.35)

        flying = patches.copy()
        self.play(
            *[Transform(flying[i], tokens[i]) for i in range(9)],
            FadeIn(cls_tok, shift=DOWN * 0.3),
            run_time=1.3,
        )

        # Position embeddings underneath each token
        pos_tags = VGroup(*[
            T(f"+p{i}", 13, YELLOW).next_to(seq[i], DOWN, buff=0.12)
            for i in range(10)
        ])
        cap3 = caption_bar("3단계 위치 번호표(+p0~p9) 부착: 원래 어느 자리 조각이었는지 Transformer에 알려줌")
        self.wait(1.4)
        self.play(FadeOut(cap, shift=DOWN * 0.06), run_time=0.22)
        cap = cap3
        self.play(FadeIn(cap, shift=UP * 0.06), FadeIn(pos_tags, shift=UP * 0.15), run_time=0.8)
        self.wait(0.6)

        # Transformer Encoder box below + Global attention arcs above
        enc_box = box_label("Transformer Encoder × L (텍스트 모델과 100% 동일!)", 6.8, 0.68, TEAL, 0.16, 17).move_to([1.65, -0.75, 0])
        down_a = Arrow([1.65, -0.02, 0], enc_box.get_top(), buff=0.05, color=TXT2, stroke_width=2)

        # Global attention arcs connecting patch 1 <-> patch 9, patch 3 <-> patch 7, CLS <-> all
        arc1 = CurvedArrow(seq[1].get_top() + UP * 0.05, seq[9].get_top() + UP * 0.05, angle=-0.42, color=ORANGE, stroke_width=2.8, tip_length=0.14)
        arc2 = CurvedArrow(seq[3].get_top() + UP * 0.05, seq[7].get_top() + UP * 0.05, angle=-0.38, color=TEAL, stroke_width=2.2, tip_length=0.12)
        arc3 = CurvedArrow(seq[0].get_top() + UP * 0.05, seq[5].get_top() + UP * 0.05, angle=-0.38, color=PURPLE, stroke_width=2.2, tip_length=0.12)
        arc_lbl = T("1층부터 왼쪽 끝(1) ↔ 오른쪽 끝(9) 직통 Attention!", 16, ORANGE).next_to(arc1, UP, buff=0.06)

        cap4 = caption_bar("CNN은 좁은 이웃만 보지만, ViT는 1층부터 전체 화면을 전역 연결 → VLM·VLA 시각 백본 표준!")
        self.wait(1.4)
        self.play(FadeOut(cap, shift=DOWN * 0.06), run_time=0.22)
        cap = cap4
        self.play(
            FadeIn(cap, shift=UP * 0.06),
            Create(down_a), FadeIn(enc_box),
            Create(arc1), Create(arc2), Create(arc3), FadeIn(arc_lbl),
            run_time=1.3,
        )
        self.wait(2.8)
