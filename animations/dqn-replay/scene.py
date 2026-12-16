"""DQN: Experience Replay Buffer + Fixed Target Network stabilizing Q-value updates (toy example)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "common"))
from manim import *
from style import *


class DQNReplayScene(Scene):
    def construct(self):
        hdr = header_title(
            "DQN: 경험 리플레이와 고정 과녁(Target Net)으로 안정 학습",
            "연속 프레임 상관관계를 깨고 벨만 타깃으로 Q-값을 수렴시킨다 — toy 예시",
        )
        self.play(FadeIn(hdr, shift=DOWN * 0.12), run_time=0.6)

        # Left: Replay Buffer shelf with 6 experience cards
        buf_box = RoundedRectangle(width=3.1, height=3.45, corner_radius=0.14, stroke_color=BLUE, fill_color=SURFACE, fill_opacity=0.85).move_to([-4.3, -0.1, 0])
        buf_lbl = T("Replay Buffer $D$", 19, BLUE).next_to(buf_box, UP, buff=0.12)
        cards = VGroup(*[
            box_label(f"t={i+1}: $(s_{i+1}, a_{i+1}, r_{i+1}, s'_{i+1})$", 2.7, 0.42, COLS[i % 4], 0.18, 14)
            for i in range(6)
        ]).arrange(DOWN, buff=0.11).move_to(buf_box.get_center())

        cap = caption_bar("1단계 경험 저장: 매 스텝의 경험 $(s, a, r, s')$을 일기장(Replay Buffer)에 축적")
        self.play(FadeIn(buf_box), FadeIn(buf_lbl), FadeIn(cap), run_time=0.6)
        self.play(LaggedStart(*[FadeIn(c, shift=RIGHT * 0.25) for c in cards], lag_ratio=0.15), run_time=1.0)

        # Center: Random minibatch sampling -> Online Q-Net & Fixed Target Net
        q_online = box_label("Online Q-Net ($\\theta$)", 2.8, 0.72, TEAL, 0.18, 17, "매 스텝 가중치 업데이트").move_to([0.0, 0.9, 0])
        q_target = box_label("Target Q-Net ($\\theta^-$)", 2.8, 0.72, PURPLE, 0.18, 17, "일정 주기마다 고정 복사").move_to([0.0, -0.85, 0])

        cap2 = caption_bar("2단계 무작위 미니배치 추출: 연속 상관관계를 깨고 과거 경험을 여러 번 재활용!")
        self.wait(1.4)
        self.play(FadeOut(cap, shift=DOWN * 0.06), run_time=0.22)
        cap = cap2
        self.play(FadeIn(cap, shift=UP * 0.06), FadeIn(q_online), FadeIn(q_target), run_time=0.7)

        # Highlight 3 non-adjacent cards (0, 3, 5) and send arrows
        picked = [cards[0], cards[3], cards[5]]
        hl_rects = VGroup(*[SurroundingRectangle(c, color=YELLOW, buff=0.03, stroke_width=2.4) for c in picked])
        arr_o = Arrow(buf_box.get_right() + UP * 0.6, q_online.get_left(), buff=0.08, color=YELLOW, stroke_width=2.5)
        arr_t = Arrow(buf_box.get_right() + DOWN * 0.6, q_target.get_left(), buff=0.08, color=PURPLE, stroke_width=2.5)
        self.play(Create(hl_rects), Create(arr_o), Create(arr_t), run_time=0.9)

        # Right: Bellman target update on Q(s, a) bars (Left / Stay / Right)
        ax_title = T("Q(s, a) 예측 → 벨만 타깃 수렴", 18, TXT).move_to([4.15, 1.7, 0])
        target_eq = T("$y = r + \\gamma \\max Q_{\\text{target}} = 1.0 + 0.9\\times 4.0 = 4.6$", 15, GREEN).move_to([4.15, 1.25, 0])

        actions = ["왼쪽", "정지", "오른쪽"]
        q_init = [1.4, 2.1, 2.3]
        q_final = [1.4, 2.1, 4.6]
        t_prog = ValueTracker(0.0)

        base_y = -1.35
        xs = [3.1, 4.15, 5.2]
        scale_h = 0.42

        # Target dashed line at 4.6
        tgt_y = base_y + 4.6 * scale_h
        tgt_line = DashedLine([2.55, tgt_y, 0], [5.75, tgt_y, 0], color=GREEN, stroke_width=2.0)
        tgt_lbl = T("목표 4.6", 14, GREEN).next_to(tgt_line, UP, buff=0.06).align_to(tgt_line, LEFT)

        def make_bars():
            alpha = t_prog.get_value()
            grp = VGroup()
            for idx, (act, x) in enumerate(zip(actions, xs)):
                val = q_init[idx] + alpha * (q_final[idx] - q_init[idx])
                h = max(0.08, val * scale_h)
                col = GREEN if idx == 2 else BLUE
                rect = Rectangle(width=0.62, height=h, stroke_width=0, fill_color=col, fill_opacity=0.85)
                rect.move_to([x, base_y + h / 2, 0])
                v_txt = T(f"{val:.1f}", 15, TXT).next_to(rect, UP, buff=0.06)
                a_txt = T(act, 15, TXT2).move_to([x, base_y - 0.25, 0])
                grp.add(rect, v_txt, a_txt)
            return grp

        bars = always_redraw(make_bars)
        base_line = Line([2.55, base_y, 0], [5.75, base_y, 0], color=GRID, stroke_width=2)

        cap3 = caption_bar("3단계 벨만 업데이트: 고정된 Target Net이 주는 목표점(4.6)을 향해 Q(s, 오른쪽) 수렴!")
        self.wait(1.4)
        self.play(FadeOut(cap, shift=DOWN * 0.06), run_time=0.22)
        cap = cap3
        self.play(
            FadeIn(cap, shift=UP * 0.06),
            FadeIn(ax_title), FadeIn(target_eq), Create(base_line),
            Create(tgt_line), FadeIn(tgt_lbl), FadeIn(bars),
            run_time=0.8,
        )
        self.play(t_prog.animate.set_value(1.0), run_time=2.0, rate_func=smooth)
        self.wait(2.8)
