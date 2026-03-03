from kivy.uix.relativelayout import RelativeLayout


def keyboard_closed(self):
    # Correction : on doit utiliser les mêmes noms que lors du bind dans main.py
    # Enlever le "_" devant "on_keyboard_down" et "on_keyboard_up"
    self._keyboard.unbind(on_key_down=self.on_keyboard_down)
    self._keyboard.unbind(on_key_up=self.on_keyboard_up)
    self._keyboard = None


def on_keyboard_down(self, keyboard, keycode, text, modifiers):
    # Debug : ceci affichera exactement ce que ton clavier envoie
    print(f"Touche pressée: {keycode}")

    # keycode est souvent un tuple comme (276, 'left')
    # On vérifie si la chaîne de caractères (index 1) correspond
    if keycode[1] == "left":
        self.current_speed_x = self.SPEED_X
    elif keycode[1] == "right":
        self.current_speed_x = -self.SPEED_X
    return True


def on_keyboard_up(self, keyboard, keycode):
    print(f"Touche relâchée: {keycode}")
    self.current_speed_x = 0
    return True


def on_touch_down(self, touch):
    # Attention : ton code actuel gère le mouvement clavier ET souris
    # Le super() est nécessaire pour que Kivy continue de propager les événements tactiles
    if not self.state_game_over and self.state_game_has_started:
        if touch.x < self.width / 2:
            self.current_speed_x = self.SPEED_X
        else:
            self.current_speed_x = -self.SPEED_X
    return super(RelativeLayout, self).on_touch_down(touch)


def on_touch_up(self, touch):
    self.current_speed_x = 0
    return super(RelativeLayout, self).on_touch_up(touch)
