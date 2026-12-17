"""GNN Message Passing: GCN uniform neighbor averaging vs GAT learned edge attention weights."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
import numpy as np
from manim import *
from style import *


class GNNMessagePassingScene(Scene):
    def construct(self):
        hdr = header_title(
            "GNN 핵심 원리: Message Passing (GCN vs GAT)",
            "이웃 노드 특징을 모아 내 표현을 갱신(Aggregate → Update) — 균등 평균 vs 어텐션 가중합",
        )
        self.play(FadeIn(hdr, shift=DOWN * 0.12), run_time=0.6)

        # Left: GCN (uniform degree-normalized aggregation)
        # Right: GAT (learned attention weights alpha_ij)
        l_title = T("GCN (이웃 특징 균등 집계)", 19, BLUE).move_to([-3.35, 1.88, 0])
        r_title = T("GAT (중요한 이웃에 높은 가중치)", 19, TEAL).move_to([3.35, 1.88, 0])
        divider = DashedLine([0, 2.05, 0], [0, -2.35, 0], color=GRID, stroke_width=1.5)

        def build_star(center_pos, accent, weights, widths):
            c = np.array(center_pos)
            offsets = [
                np.array([-1.65,  0.95, 0]),
                np.array([ 1.65,  0.90, 0]),
                np.array([-1.50, -1.00, 0]),
                np.array([ 1.55, -0.95, 0]),
            ]
            names = ["B", "C", "D", "E"]
            cols = [ORANGE, PURPLE, YELLOW, BLUE]

            target_c = Circle(radius=0.34, stroke_color=accent, stroke_width=3.0, fill_color=accent, fill_opacity=0.22).move_to(c)
            target_t = T("A", 20, TXT).move_to(c)
            target = VGroup(target_c, target_t)

            neighbors = VGroup()
            edges = VGroup()
            w_tags = VGroup()
            n_centers = []
            for idx, (off, nm, col, wt, sw) in enumerate(zip(offsets, names, cols, weights, widths)):
                npos = c + off
                n_centers.append(npos)
                nc = Circle(radius=0.27, stroke_color=col, stroke_width=2.4, fill_color=col, fill_opacity=0.20).move_to(npos)
                nt = T(nm, 17, TXT).move_to(npos)
                neighbors.add(VGroup(nc, nt))

                uvec = (c - npos) / np.linalg.norm(c - npos)
                p1 = npos + uvec * 0.30
                p2 = c - uvec * 0.38
                arr = Arrow(p1, p2, buff=0, color=accent if sw > 3.0 else TXT2, stroke_width=sw, max_tip_length_to_length_ratio=0.18)
                edges.add(arr)

                mid = (p1 + p2) / 2
                perp = np.array([-uvec[1], uvec[0], 0]) * (0.28 if idx % 2 == 0 else -0.28)
                wt_lbl = T(wt, 14, GREEN if sw > 3.0 else TXT2).move_to(mid + perp)
                w_tags.add(wt_lbl)

            return target, neighbors, edges, w_tags, n_centers

        gcn_t, gcn_n, gcn_e, gcn_w, gcn_pos = build_star(
            [-3.35, 0.15, 0], BLUE,
            ["1/4", "1/4", "1/4", "1/4"],
            [2.4, 2.4, 2.4, 2.4],
        )
        gat_t, gat_n, gat_e, gat_w, gat_pos = build_star(
            [3.35, 0.15, 0], TEAL,
            ["0.55", "0.25", "0.10", "0.10"],
            [4.8, 3.3, 1.6, 1.6],
        )

        self.play(
            Create(divider), FadeIn(l_title), FadeIn(r_title),
            FadeIn(gcn_t), FadeIn(gcn_n), Create(gcn_e),
            FadeIn(gat_t), FadeIn(gat_n), Create(gat_e),
            run_time=1.1,
        )

        # Stage 1: Messages fly from neighbors -> target node A
        cap = caption_bar("1단계 Message Passing: 이웃 노드 B, C, D, E의 특징 벡터가 중심 노드 A로 전달됨")
        self.play(FadeIn(cap), FadeIn(gcn_w), FadeIn(gat_w), run_time=0.7)

        pulses_l = VGroup(*[Dot(p, radius=0.08, color=BLUE) for p in gcn_pos])
        pulses_r = VGroup(*[Dot(p, radius=0.10 if i == 0 else 0.07, color=GREEN if i < 2 else TXT2) for i, p in enumerate(gat_pos)])
        self.play(
            *[p.animate.move_to([-3.35, 0.15, 0]) for p in pulses_l],
            *[p.animate.move_to([3.35, 0.15, 0]) for p in pulses_r],
            run_time=1.5,
        )
        self.play(
            FadeOut(pulses_l), FadeOut(pulses_r),
            gcn_t[0].animate.set_fill(BLUE, opacity=0.45),
            gat_t[0].animate.set_fill(GREEN, opacity=0.45),
            run_time=0.5,
        )

        # Stage 2: Summary formulas below each graph
        f_gcn = box_label("GCN: $h'_A = \\sigma(\\tilde{D}^{-1/2}\\tilde{A}\\tilde{D}^{-1/2} H W)$", 5.1, 0.62, BLUE, 0.14, 15).move_to([-3.35, -1.85, 0])
        f_gat = box_label("GAT: $h'_A = \\sigma(\\sum_u \\alpha_{Au} W h_u)$", 5.1, 0.62, GREEN, 0.14, 15).move_to([3.35, -1.85, 0])
        cap = swap_caption(self, cap, "2단계: GCN은 연결 차수 기반 고정 가중치, GAT는 노드 간 유사도($\\alpha_{Au}$)를 동적 학습!", GREEN)
        self.play(FadeIn(f_gcn), FadeIn(f_gat), run_time=0.9)
        self.wait(2.6)
