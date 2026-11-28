# engine: manim
from manim import *


class Main(Scene):
    def construct(self):
        judul = Text("Halo Frender")
        bola = Circle(color=YELLOW, fill_opacity=1)
        self.play(Write(judul))
        self.play(judul.animate.shift(UP * 2.5))
        self.play(FadeIn(bola))
        self.play(bola.animate.shift(DOWN * 2))
        self.play(bola.animate.shift(UP * 2))
        self.wait()
