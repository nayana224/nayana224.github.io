"""U-Net: Contracting/Expanding path + Skip Connection restoring sharp boundaries (toy example)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
from manim import *
from style import *


class UNetSkipScene(Scene):
    def construct(self):
        hdr = header_title(
            "U-Net: 문맥(압축)과 경계(Skip Connection)를 동시에 잡다",
            "Encoder에서 문맥을 압축하고, Decoder 복원 시 고해상도 위치 정보를 직통 전달 — toy 예시",
        )
        self.play(FadeIn(hdr, shift=DOWN * 0.12), run_time=0.6)

        # U-shaped blocks: Enc1, Enc2, Enc3, Bottleneck, Dec3, Dec2, Dec1
        enc1 = box_label("Enc 1", 1.7, 0.72, BLUE, 0.22, 17, "64×64 · 64ch").move_to([-4.6, 1.35, 0])
        enc2 = box_label("Enc 2", 1.6, 0.68, BLUE, 0.22, 17, "32×32 · 128ch").move_to([-3.2, 0.15, 0])
        enc3 = box_label("Enc 3", 1.5, 0.64, BLUE, 0.22, 17, "16×16 · 256ch").move_to([-1.8, -1.0, 0])
        bot  = box_label("Bottleneck", 1.8, 0.64, PURPLE, 0.24, 17, "8×8 · 512ch").move_to([0.0, -2.0, 0])
        dec3 = box_label("Dec 3", 1.5, 0.64, TEAL, 0.22, 17, "16×16 · 256ch").move_to([1.8, -1.0, 0])
        dec2 = box_label("Dec 2", 1.6, 0.68, TEAL, 0.22, 17, "32×32 · 128ch").move_to([3.2, 0.15, 0])
        dec1 = box_label("Dec 1", 1.7, 0.72, TEAL, 0.22, 17, "64×64 · 64ch").move_to([4.6, 1.35, 0])

        down_arrows = VGroup(
            Arrow(enc1.get_bottom(), enc2.get_top(), buff=0.06, color=ORANGE, stroke_width=2.5),
            Arrow(enc2.get_bottom(), enc3.get_top(), buff=0.06, color=ORANGE, stroke_width=2.5),
            Arrow(enc3.get_bottom(), bot.get_left() + UP * 0.1, buff=0.06, color=ORANGE, stroke_width=2.5),
        )
        up_arrows = VGroup(
            Arrow(bot.get_right() + UP * 0.1, dec3.get_bottom(), buff=0.06, color=GREEN, stroke_width=2.5),
            Arrow(dec3.get_top(), dec2.get_bottom(), buff=0.06, color=GREEN, stroke_width=2.5),
            Arrow(dec2.get_top(), dec1.get_bottom(), buff=0.06, color=GREEN, stroke_width=2.5),
        )

        cap = caption_bar("1단계 Contracting Path: 해상도를 줄여가며 넓은 문맥(무엇인지)을 파악")
        self.play(FadeIn(cap), run_time=0.4)
        self.play(FadeIn(enc1), run_time=0.45)
        self.play(Create(down_arrows[0]), FadeIn(enc2), run_time=0.45)
        self.play(Create(down_arrows[1]), FadeIn(enc3), run_time=0.45)
        self.play(Create(down_arrows[2]), FadeIn(bot), run_time=0.5)

        # Expanding without skip first
        cap2 = caption_bar("2단계 Expanding Path: 업샘플링만 하면 압축 때 잃은 세밀한 경계가 흐려짐")
        self.wait(1.4)
        self.play(FadeOut(cap, shift=DOWN * 0.06), run_time=0.22)
        cap = cap2
        self.play(FadeIn(cap, shift=UP * 0.06), run_time=0.35)
        self.play(Create(up_arrows[0]), FadeIn(dec3), run_time=0.4)
        self.play(Create(up_arrows[1]), FadeIn(dec2), run_time=0.4)
        self.play(Create(up_arrows[2]), FadeIn(dec1), run_time=0.4)

        # Show blurry blob + label side-by-side inside center pill (clear of skip1 y=1.35 and skip2 y=0.15)
        mask_box = RoundedRectangle(width=4.0, height=0.78, corner_radius=0.12, stroke_color=GRID, fill_color=SURFACE, fill_opacity=0.94).move_to([0, 0.75, 0])
        blur_circle = Circle(radius=0.23, fill_color=ORANGE, fill_opacity=0.35, stroke_color=ORANGE, stroke_width=6, stroke_opacity=0.4).move_to([-1.42, 0.75, 0])
        mask_lbl = T("Skip 없음: 경계 흐림", 15, ORANGE).move_to([0.36, 0.75, 0])
        self.play(FadeIn(mask_box), FadeIn(blur_circle), FadeIn(mask_lbl), run_time=0.7)
        self.wait(0.8)

        # Shoot skip connections across!
        skip1 = Arrow(enc1.get_right(), dec1.get_left(), buff=0.1, color=YELLOW, stroke_width=3.2)
        skip2 = Arrow(enc2.get_right(), dec2.get_left(), buff=0.1, color=YELLOW, stroke_width=3.2)
        skip3 = Arrow(enc3.get_right(), dec3.get_left(), buff=0.1, color=YELLOW, stroke_width=3.2)
        skip_tag = T("Skip Connection (고해상도 특징 Concat)", 16, YELLOW).next_to(skip1, UP, buff=0.06)

        cap3 = caption_bar("3단계 Skip Connection: Encoder의 고해상도 경계 정보를 같은 층 Decoder에 직접 합침!")
        self.wait(1.4)
        self.play(FadeOut(cap, shift=DOWN * 0.06), run_time=0.22)
        cap = cap3
        self.play(
            FadeIn(cap, shift=UP * 0.06),
            Create(skip3), Create(skip2), Create(skip1), FadeIn(skip_tag),
            run_time=1.3,
        )

        # Snap blurry circle into crisp cell boundary
        sharp_circle = Circle(radius=0.23, fill_color=TEAL, fill_opacity=0.28, stroke_color=GREEN, stroke_width=3.0).move_to([-1.42, 0.75, 0])
        sharp_lbl = T("Skip 결합: 정밀 경계 복원!", 15, GREEN).move_to([0.36, 0.75, 0])
        self.play(
            Transform(blur_circle, sharp_circle),
            FadeOut(mask_lbl, shift=DOWN * 0.05),
            run_time=0.45,
        )
        self.play(FadeIn(sharp_lbl, shift=UP * 0.05), run_time=0.45)
        self.wait(2.8)
