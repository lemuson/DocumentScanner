from kivy.uix.button import Button

class RoundButton(Button):
    def __init__(self, icon = None, on_release = None, **kwargs):
        super().__init__(**kwargs)

        if icon:
            self.icon = icon
        if on_release:
            self.bind(on_release = self.on_release)