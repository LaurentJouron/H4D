import math
import random
from kivy.uix.widget import Widget
from kivy.graphics import Color, Ellipse, Line
from kivy.clock import Clock
from kivy.metrics import dp


class SolarSystemWidget(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.tilt_factor = 0.18

        self.planets_data = [
            ["mercury", 70, 4.15, 4, (0.7, 0.7, 0.7)],
            ["venus", 100, 1.62, 8, (0.9, 0.8, 0.6)],
            ["earth", 140, 1.0, 9, (0.2, 0.6, 0.9)],
            ["mars", 180, 0.53, 7, (0.9, 0.3, 0.2)],
            ["jupiter", 260, 0.08, 22, (0.8, 0.7, 0.5)],
            ["saturn", 350, 0.03, 19, (0.9, 0.8, 0.7)],
        ]

        # Voie Lactée : 1200 micro-étoiles en bande diagonale
        self.milky_way = []
        for _ in range(1200):
            rx = random.random()
            dist_from_center = random.gauss(0, 0.06)  # Bande très serrée
            ry = (rx * 0.35) + 0.32 + dist_from_center
            # Tailles minuscules : 0.5 à 2.5 px
            size = random.uniform(0.5, 2.5)
            # Opacité variable pour profondeur
            opacity = random.uniform(0.1, 0.6)
            # Blanc pur avec légère variation chaude/froide
            r = random.uniform(0.85, 1.0)
            g = random.uniform(0.85, 1.0)
            b = random.uniform(0.90, 1.0)
            self.milky_way.append([rx, ry, size, opacity, (r, g, b)])

        # 600 étoiles de fond scintillantes
        self.stars = [
            [random.random(), random.random(), random.random()]
            for _ in range(600)
        ]
        self.time = 0
        Clock.schedule_interval(self.update, 1.0 / 60.0)

    def update(self, dt):
        self.time += dt
        self.canvas.before.clear()

        with self.canvas.before:
            # 1. LA VOIE LACTÉE (Effet Nébuleuse)
            for p in self.milky_way:
                Color(*p[4], p[3])
                s = dp(p[2])
                Ellipse(
                    pos=(p[0] * self.width, p[1] * self.height),
                    size=(s, s),
                )

            # 2. PETITES ÉTOILES (Scintillantes)
            for s in self.stars:
                # Calcul d'opacité variable pour le scintillement
                flicker = 0.3 + 0.7 * abs(math.sin(self.time * 2 + s[2] * 10))
                Color(1, 1, 1, flicker * 0.6)
                Ellipse(
                    pos=(s[0] * self.width, s[1] * self.height),
                    size=(dp(1), dp(1)),
                )

            # 3. LE SOLEIL (Horizon à 75%)
            cx, cy = self.width / 2, self.height * 0.75

            # Halo Glow
            for i in range(6, 0, -1):
                Color(0, 0.8, 1, 0.05)  # Lueur bleue néon à l'horizon
                s_size = dp(50 + i * 40)
                Ellipse(
                    pos=(cx - s_size / 2, cy - s_size / 2),
                    size=(s_size, s_size),
                )

            Color(1, 0.9, 0.6, 1)
            Ellipse(pos=(cx - dp(12), cy - dp(12)), size=(dp(24), dp(24)))

            # 4. ORBITES ET PLANÈTES
            for name, orbit_r, speed, p_size, col in self.planets_data:
                r_scaled = dp(orbit_r)
                Color(0, 0.8, 1, 0.15)  # Orbites style néon
                Line(
                    ellipse=(
                        cx - r_scaled,
                        cy - r_scaled * self.tilt_factor,
                        r_scaled * 2,
                        r_scaled * 2 * self.tilt_factor,
                    ),
                    width=1.1,
                )

                angle = self.time * speed * 0.3
                px = cx + math.cos(angle) * r_scaled
                py = cy + math.sin(angle) * r_scaled * self.tilt_factor

                Color(*col, 1)
                ps = dp(p_size)
                Ellipse(pos=(px - ps / 2, py - ps / 2), size=(ps, ps))
