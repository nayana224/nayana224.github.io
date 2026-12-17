"""AE vs VAE: Scattered isolated latent points vs smooth N(0,I) regularized latent space."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import numpy as np
from manim import *
from style import *


class AEVsVAEScene(Scene):
    def construct(self):
        hdr = header_title(
            "AE vs VAE: 왜 VAE는 새 데이터를 생성할 수 있을까?",
            "고립된 점으로 압축(AE) vs 매끄러운 확률분포로 정돈(VAE + KL Divergence)",
        )
        self.play(FadeIn(hdr, shift=DOWN * 0.12), run_time=0.6)

        # Two side-by-side 2D latent space boxes
        l_box = RoundedRectangle(width=4.9, height=3.45, corner_radius=0.14, stroke_color=GRID, fill_color=SURFACE, fill_opacity=0.88).move_to([-3.35, 0.15, 0])
        r_box = RoundedRectangle(width=4.9, height=3.45, corner_radius=0.14, stroke_color=GRID, fill_color=SURFACE, fill_opacity=0.88).move_to([3.35, 0.15, 0])
        l_title = T("Auto-Encoder (AE) 잠재 공간", 19, ORANGE).next_to(l_box, UP, buff=0.22)
        r_title = T("Variational AE (VAE) 잠재 공간", 19, TEAL).next_to(r_box, UP, buff=0.22)

        divider = DashedLine([0, 2.05, 0], [0, -2.35, 0], color=GRID, stroke_width=1.5)
        self.play(Create(divider), FadeIn(l_box), FadeIn(l_title), FadeIn(r_box), FadeIn(r_title), run_time=0.8)

        # Left: AE scattered isolated clusters with huge empty dead gaps
        lc = l_box.get_center()
        rng = np.random.default_rng(7)
        ae_clusters = [
            (lc + np.array([-1.65, 0.95, 0]), BLUE, "숫자 1"),
            (lc + np.array([1.55, 0.78, 0]), PURPLE, "숫자 4"),
            (lc + np.array([-0.15, -1.12, 0]), YELLOW, "숫자 7"),
        ]
        ae_dots = VGroup()
        ae_lbls = VGroup()
        for pos, col, name in ae_clusters:
            for _ in range(7):
                off = rng.normal(0, 0.15, 2)
                ae_dots.add(Dot(pos + np.array([off[0], off[1], 0]), radius=0.055, color=col))
            ae_lbls.add(T(name, 13, col).next_to(pos, UP, buff=0.24))

        # Right: VAE overlapping Gaussian clouds inside N(0, I) prior circle (generous top margin!)
        rc = r_box.get_center() + np.array([0.0, -0.22, 0.0])
        prior_circle = DashedVMobject(
            Circle(radius=1.22, stroke_color=GREEN, stroke_width=2.2), num_dashes=26
        ).move_to(rc)
        prior_lbl = T("기준 분포 $\\mathcal{N}(0, I)$ (KL 규제)", 14, GREEN).next_to(prior_circle, UP, buff=0.14)

        vae_clusters = [
            (rc + np.array([-0.46, 0.30, 0]), BLUE, "1"),
            (rc + np.array([0.48, 0.24, 0]), PURPLE, "4"),
            (rc + np.array([0.02, -0.44, 0]), YELLOW, "7"),
        ]
        vae_clouds = VGroup()
        vae_lbls = VGroup()
        for pos, col, name in vae_clusters:
            outer = Circle(radius=0.62, stroke_color=col, stroke_width=1.4, fill_color=col, fill_opacity=0.18).move_to(pos)
            inner = Circle(radius=0.33, stroke_width=0, fill_color=col, fill_opacity=0.28).move_to(pos)
            mu_dot = Dot(pos, radius=0.05, color=col)
            vae_clouds.add(VGroup(outer, inner, mu_dot))
            vae_lbls.add(T(name, 14, TXT).move_to(pos + np.array([0, 0.16, 0])))

        cap = caption_bar("1단계: AE는 제멋대로 흩어진 점으로 압축, VAE는 $\\mathcal{N}(0,I)$ 안에 분포로 정돈")
        self.play(
            FadeIn(ae_dots), FadeIn(ae_lbls),
            Create(prior_circle), FadeIn(prior_lbl),
            FadeIn(vae_clouds), FadeIn(vae_lbls),
            FadeIn(cap),
            run_time=1.2,
        )
        self.wait(1.0)

        # Stage 2: Sample from empty gap in AE vs overlapping region in VAE
        cap = swap_caption(self, cap, "2단계: 잠재 공간의 빈 지점을 샘플링해서 Decoder에 넣으면?")

        ae_sample = Dot(lc + np.array([0.05, 0.22, 0]), radius=0.11, color=RED)
        ae_q = T("? (빈 공간)", 14, RED).next_to(ae_sample, RIGHT, buff=0.10)
        ae_res = box_label("AE 출력: 의미 없는 깨진 노이즈!", 4.7, 0.56, RED, 0.14, 15).move_to([-3.35, -2.02, 0])

        vae_sample = Dot(rc + np.array([0.04, 0.08, 0]), radius=0.11, color=GREEN)
        # Clean pill callout outside circle pointing to green sample dot
        vae_tag_bg = RoundedRectangle(width=1.85, height=0.42, corner_radius=0.08, stroke_color=GREEN, stroke_width=1.5, fill_color=BG, fill_opacity=0.95).move_to([rc[0] + 1.48, rc[1] - 0.95, 0])
        vae_tag_txt = T("$z=\\mu+\\sigma\\odot\\epsilon$", 13, GREEN).move_to(vae_tag_bg.get_center())
        vae_tag_line = Line(vae_sample.get_center(), vae_tag_bg.get_top() + LEFT * 0.3, color=GREEN, stroke_width=1.6)
        vae_res = box_label("VAE 출력: 매끄러운 새 이미지 생성!", 4.7, 0.56, GREEN, 0.14, 15).move_to([3.35, -2.02, 0])

        self.play(
            FadeIn(ae_sample, scale=1.4), FadeIn(ae_q),
            FadeIn(vae_sample, scale=1.4), Create(vae_tag_line), FadeIn(vae_tag_bg), FadeIn(vae_tag_txt),
            run_time=0.9,
        )
        self.play(FadeIn(ae_res), FadeIn(vae_res), run_time=0.8)
        self.wait(0.8)

        cap = swap_caption(self, cap, "Reparameterization($z = \\mu + \\sigma \\odot \\epsilon$)으로 노이즈를 분리해 Encoder까지 역전파 완성!", GREEN)
        self.wait(2.6)
