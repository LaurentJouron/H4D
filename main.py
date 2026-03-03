import asyncio
import sys
import os


def resource_path(relative_path):
    if getattr(sys, "frozen", False):
        base_path = sys._MEIPASS
    else:
        base_path = os.path.dirname(__file__)
    return os.path.join(base_path, relative_path)


os.chdir(resource_path("."))


async def main():
    try:
        import random
        from kivy import platform
        from kivy.config import Config
        from kivy.core.audio import SoundLoader
        from kivy.lang import Builder
        from kivy.uix.relativelayout import RelativeLayout
        from kivy.core.window import Window
        from kivy.app import App
        from kivy.graphics.context_instructions import Color
        from kivy.graphics.vertex_instructions import Line, Quad, Triangle
        from kivy.properties import (
            NumericProperty,
            Clock,
            ObjectProperty,
            StringProperty,
        )

        print(">>> imports OK")

        Config.set("graphics", "width", "900")
        Config.set("graphics", "height", "400")

        Builder.load_file("menu.kv")
        print(">>> menu.kv OK")

        # Import du widget système solaire
        from solar_system import SolarSystemWidget

        print(">>> solar_system OK")

        class MainWidget(RelativeLayout):
            from transforms import (
                transform,
                transform_2D,
                transform_perspective,
            )
            from user_actions import (
                on_keyboard_up,
                on_keyboard_down,
                keyboard_closed,
                on_touch_up,
                on_touch_down,
            )

            menu_widget = ObjectProperty()
            perspective_point_x = NumericProperty(0)
            perspective_point_y = NumericProperty(0)

            V_NB_LINES = 8
            V_LINES_SPACING = 0.4
            vertical_lines = []

            H_NB_LINES = 8
            H_LINES_SPACING = 0.15
            horizontal_lines = []

            SPEED = 0.8
            current_offset_y = 0
            current_y_loop = 0

            SPEED_X = 3.5
            current_speed_x = 0
            current_offset_x = 0

            NB_TILES = 16
            tiles = []
            tiles_coordinates = []

            SHIP_WIDTH = 0.1
            SHIP_HEIGHT = 0.035
            SHIP_BASE_Y = 0.04
            ship = None
            ship_coordinates = [(0, 0), (0, 0), (0, 0)]

            PLAYLIST = [
                "audio/Come_with_me.ogg",
                "audio/Crash.ogg",
                "audio/Fate-feat_Dan_Palmer(Zebrahead).ogg",
                "audio/Highway.ogg",
                "audio/Hooker.ogg",
                "audio/My_best_friend.ogg",
                "audio/My_way.ogg",
                "audio/Shut_up.ogg",
                "audio/Summer_day.ogg",
                "audio/You.ogg",
                "audio/You_re_gonna_loose_me.ogg",
            ]

            state_game_over = False
            state_game_has_started = False

            menu_title = StringProperty("French Touch")
            menu_button_title = StringProperty("Start")
            score_txt = StringProperty()

            sound_begin = None
            sound_galaxy = None
            sound_gameover_impact = None
            sound_gameover_voice = None
            sound_music1 = None
            sound_restart = None

            def __init__(self, **kwargs):
                print(f">>> platform: {platform}")
                print(f">>> is_desktop: {self.is_desktop()}")
                super(MainWidget, self).__init__(**kwargs)
                print(">>> MainWidget __init__")
                music1 = random.choice(self.PLAYLIST)
                self.init_audio(music1)
                self.init_vertical_lines()
                self.init_horizontal_lines()
                self.init_tiles()
                self.init_ship()
                self.reset_game()

                if self.is_desktop():
                    self._keyboard = Window.request_keyboard(
                        self.keyboard_closed, self
                    )
                    self._keyboard.bind(on_key_down=self.on_keyboard_down)
                    self._keyboard.bind(on_key_up=self.on_keyboard_up)

                Clock.schedule_interval(self.update, 1.0 / 60.0)
                if self.sound_galaxy:
                    self.sound_galaxy.play()
                print(">>> MainWidget init complete")

            def init_audio(self, music1):
                self.sound_begin = SoundLoader.load("audio/begin.ogg")
                self.sound_galaxy = SoundLoader.load("audio/galaxy.ogg")
                self.sound_gameover_impact = SoundLoader.load(
                    "audio/gameover_impact.ogg"
                )
                self.sound_gameover_voice = SoundLoader.load(
                    "audio/gameover_voice.ogg"
                )
                self.sound_music1 = SoundLoader.load(music1)
                self.sound_restart = SoundLoader.load("audio/restart.ogg")

                if self.sound_music1:
                    self.sound_music1.volume = 1
                if self.sound_begin:
                    self.sound_begin.volume = 0.25
                if self.sound_galaxy:
                    self.sound_galaxy.volume = 0.25
                if self.sound_gameover_voice:
                    self.sound_gameover_voice.volume = 0.25
                if self.sound_restart:
                    self.sound_restart.volume = 0.25
                if self.sound_gameover_impact:
                    self.sound_gameover_impact.volume = 0.6
                print(">>> audio OK")

            def reset_game(self):
                self.current_offset_y = 0
                self.current_y_loop = 0
                self.current_speed_x = 0
                self.current_offset_x = 0
                self.tiles_coordinates = []
                self.score_txt = "SCORE: " + str(self.current_y_loop)
                self.pre_fill_tiles_coordinates()
                self.generate_tiles_coordinates()
                self.state_game_over = False

            def is_desktop(self):
                return platform in ("linux", "windows", "macosx", "win")

            def init_ship(self):
                with self.canvas:
                    Color(0, 0.898, 1, 1)  # Vaisseau Bleu Néon
                    self.ship = Triangle()

            def update_ship(self):
                center_x = self.width / 2
                base_y = self.SHIP_BASE_Y * self.height
                half_width = self.SHIP_WIDTH * self.width / 2
                ship_height = self.SHIP_HEIGHT * self.height

                self.ship_coordinates[0] = (center_x - half_width, base_y)
                self.ship_coordinates[1] = (center_x, base_y + ship_height)
                self.ship_coordinates[2] = (center_x + half_width, base_y)

                x1, y1 = self.transform(*self.ship_coordinates[0])
                x2, y2 = self.transform(*self.ship_coordinates[1])
                x3, y3 = self.transform(*self.ship_coordinates[2])
                self.ship.points = [x1, y1, x2, y2, x3, y3]

            def check_ship_collisions(self):
                for i in range(0, len(self.tiles_coordinates)):
                    ti_x, ti_y = self.tiles_coordinates[i]
                    if ti_y > self.current_y_loop + 1:
                        return False
                    if self.check_ship_collision_with_tile(ti_x, ti_y):
                        return True
                return False

            def check_ship_collision_with_tile(self, ti_x, ti_y):
                xmin, ymin = self.get_tile_coordinates(ti_x, ti_y)
                xmax, ymax = self.get_tile_coordinates(ti_x + 1, ti_y + 1)
                for i in range(0, 3):
                    px, py = self.ship_coordinates[i]
                    if xmin <= px <= xmax and ymin <= py <= ymax:
                        return True
                return False

            def init_tiles(self):
                with self.canvas:
                    # Couleur de la piste : Bleu Néon opaque pour masquer les étoiles
                    Color(1, 1, 1, 1)
                    for i in range(0, self.NB_TILES):
                        self.tiles.append(Quad())

            def pre_fill_tiles_coordinates(self):
                for i in range(0, 10):
                    self.tiles_coordinates.append((0, i))

            def generate_tiles_coordinates(self):
                last_x = 0
                last_y = 0

                for i in range(len(self.tiles_coordinates) - 1, -1, -1):
                    if self.tiles_coordinates[i][1] < self.current_y_loop:
                        del self.tiles_coordinates[i]

                if len(self.tiles_coordinates) > 0:
                    last_coordinate = self.tiles_coordinates[-1]
                    last_x = last_coordinate[0]
                    last_y = last_coordinate[1] + 1

                for i in range(len(self.tiles_coordinates), self.NB_TILES):
                    r = random.randint(0, 2)
                    start_index = -int(self.V_NB_LINES / 2) + 1
                    end_index = start_index + self.V_NB_LINES - 1
                    if last_x <= start_index:
                        r = 1
                    if last_x >= end_index:
                        r = 2

                    self.tiles_coordinates.append((last_x, last_y))
                    if r == 1:
                        last_x += 1
                        self.tiles_coordinates.append((last_x, last_y))
                        last_y += 1
                        self.tiles_coordinates.append((last_x, last_y))
                    elif r == 2:
                        last_x -= 1
                        self.tiles_coordinates.append((last_x, last_y))
                        last_y += 1
                        self.tiles_coordinates.append((last_x, last_y))
                    last_y += 1

            def init_vertical_lines(self):
                with self.canvas:
                    # Bleu Néon semi-transparent pour la grille
                    Color(0, 0.898, 1, 0.6)
                    for i in range(0, self.V_NB_LINES):
                        self.vertical_lines.append(Line())

            def get_line_x_from_index(self, index):
                central_line_x = self.perspective_point_x
                spacing = self.V_LINES_SPACING * self.width
                offset = index - 0.5
                line_x = (
                    central_line_x + offset * spacing + self.current_offset_x
                )
                return line_x

            def get_line_y_from_index(self, index):
                spacing_y = self.H_LINES_SPACING * self.height
                line_y = index * spacing_y - self.current_offset_y
                return line_y

            def get_tile_coordinates(self, ti_x, ti_y):
                ti_y = ti_y - self.current_y_loop
                x = self.get_line_x_from_index(ti_x)
                y = self.get_line_y_from_index(ti_y)
                return x, y

            def update_tiles(self):
                for i in range(0, self.NB_TILES):
                    tile = self.tiles[i]
                    tile_coordinates = self.tiles_coordinates[i]
                    xmin, ymin = self.get_tile_coordinates(
                        tile_coordinates[0], tile_coordinates[1]
                    )
                    xmax, ymax = self.get_tile_coordinates(
                        tile_coordinates[0] + 1, tile_coordinates[1] + 1
                    )
                    x1, y1 = self.transform(xmin, ymin)
                    x2, y2 = self.transform(xmin, ymax)
                    x3, y3 = self.transform(xmax, ymax)
                    x4, y4 = self.transform(xmax, ymin)
                    tile.points = [x1, y1, x2, y2, x3, y3, x4, y4]

            def update_vertical_lines(self):
                start_index = -int(self.V_NB_LINES / 2) + 1
                for i in range(0, self.V_NB_LINES):
                    line_x = self.get_line_x_from_index(start_index + i)
                    x1, y1 = self.transform(line_x, 0)
                    x2, y2 = self.transform(line_x, self.height)
                    self.vertical_lines[i].points = [x1, y1, x2, y2]

            def init_horizontal_lines(self):
                with self.canvas:
                    Color(0, 0.898, 1, 0.6)
                    for i in range(0, self.H_NB_LINES):
                        self.horizontal_lines.append(Line())

            def update_horizontal_lines(self):
                start_index = -int(self.V_NB_LINES / 2) + 1
                end_index = start_index + self.V_NB_LINES - 1
                xmin = self.get_line_x_from_index(start_index)
                xmax = self.get_line_x_from_index(end_index)
                for i in range(0, self.H_NB_LINES):
                    line_y = self.get_line_y_from_index(i)
                    x1, y1 = self.transform(xmin, line_y)
                    x2, y2 = self.transform(xmax, line_y)
                    self.horizontal_lines[i].points = [x1, y1, x2, y2]

            def update(self, dt):
                time_factor = dt * 60
                self.update_vertical_lines()
                self.update_horizontal_lines()
                self.update_tiles()
                self.update_ship()

                if not self.state_game_over and self.state_game_has_started:
                    speed_y = self.SPEED * self.height / 100
                    self.current_offset_y += speed_y * time_factor
                    spacing_y = self.H_LINES_SPACING * self.height
                    while self.current_offset_y >= spacing_y:
                        self.current_offset_y -= spacing_y
                        self.current_y_loop += 1
                        self.score_txt = "SCORE: " + str(self.current_y_loop)
                        self.generate_tiles_coordinates()
                    speed_x = self.current_speed_x * self.width / 100
                    self.current_offset_x += speed_x * time_factor

                if (
                    not self.check_ship_collisions()
                    and not self.state_game_over
                    and self.state_game_has_started
                ):
                    self.state_game_over = True
                    self.menu_title = "Game-Over"
                    self.menu_button_title = "Restart"
                    self.menu_widget.opacity = 1
                    if self.sound_music1:
                        self.sound_music1.stop()
                    if self.sound_gameover_impact:
                        self.sound_gameover_impact.play()
                    Clock.schedule_once(self.play_voice_game_over, 3)

            def play_voice_game_over(self, dt):
                if self.state_game_over and self.sound_gameover_voice:
                    self.sound_gameover_voice.play()

            def on_menu_button_pressed(self):
                if self.state_game_over:
                    if self.sound_restart:
                        self.sound_restart.play()
                else:
                    if self.sound_begin:
                        self.sound_begin.play()
                music1 = random.choice(self.PLAYLIST)
                self.init_audio(music1)
                if self.sound_music1:
                    self.sound_music1.play()
                self.reset_game()
                self.state_game_has_started = True
                self.menu_widget.opacity = 0

        class GalaxyApp(App):
            pass

        print(">>> starting GalaxyApp")
        app = GalaxyApp()
        await app.async_run(async_lib="asyncio")

    except Exception as e:
        import traceback

        print(">>> ERREUR FATALE:")
        traceback.print_exc()
        # Garder la boucle active pour voir l'erreur
        while True:
            await asyncio.sleep(1)


if __name__ == "__main__":
    asyncio.run(main())
