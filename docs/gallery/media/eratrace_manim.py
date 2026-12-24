# EraTrace Studio — Editable Manim Community Script
# Run: manim -qm eratrace_manim.py EraTraceMathScene
import numpy as np
from manim import *

class EraTraceMathScene(Scene):
    def construct(self):
        self.camera.background_color = "#0b111e"
        badge = Text("ERATRACE  •  MANIM MATH ENGINE", font_size=20, color=TEAL_B).to_corner(UL, buff=0.45)
        heading = Text("Harmonic Wave Synthesis", font_size=38, weight=BOLD, color=WHITE).next_to(badge, DOWN, aligned_edge=LEFT, buff=0.18)
        axes = Axes(
            x_range=[-4.5, 4.5, 1],
            y_range=[-2.2, 2.2, 1],
            x_length=10.4,
            y_length=4.6,
            axis_config={"color": GREY_B, "include_tip": True},
        ).shift(DOWN * 0.55)
        x_lbl = Text("x", font_size=22, color=GREY_B).next_to(axes.x_axis.get_end(), RIGHT, buff=0.18)
        y_lbl = Text("f(x)", font_size=22, color=GREY_B).next_to(axes.y_axis.get_end(), UP, buff=0.18)
        grid_labels = VGroup(x_lbl, y_lbl)

        self.play(FadeIn(badge, shift=DOWN*0.2), Write(heading), run_time=1.0)
        self.play(Create(axes), FadeIn(grid_labels), run_time=1.3)

        w1 = axes.plot(lambda x: np.sin(x), color=BLUE_C, stroke_width=4)
        w2 = axes.plot(lambda x: np.sin(x) + 0.5 * np.sin(3 * x), color=GOLD_C, stroke_width=4)
        w3 = axes.plot(lambda x: np.sin(x) + 0.5 * np.sin(3 * x) + 0.3 * np.sin(5 * x), color=TEAL_A, stroke_width=5)

        lbl1 = Text("f₁(x) = sin(x)", color=BLUE_C, font_size=26, weight=BOLD).to_corner(UR, buff=0.55)
        lbl2 = Text("f₃(x) = sin(x) + ½ sin(3x)", color=GOLD_C, font_size=26, weight=BOLD).to_corner(UR, buff=0.55)
        lbl3 = Text("f₅(x) = Σ (1/k) sin(kx), k=1,3,5", color=TEAL_A, font_size=24, weight=BOLD).to_corner(UR, buff=0.55)

        self.play(Create(w1), Write(lbl1), run_time=1.8)
        self.wait(0.6)
        self.play(Transform(w1, w2), Transform(lbl1, lbl2), run_time=1.8)
        self.wait(0.6)
        self.play(Transform(w1, w3), Transform(lbl1, lbl3), run_time=1.8)
        self.wait(1.4)
