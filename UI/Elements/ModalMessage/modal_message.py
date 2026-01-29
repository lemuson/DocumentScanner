from kivy.uix.modalview import ModalView

class ModalMessage(ModalView):
    def __init__(self, title, message, **kwargs):
        super().__init__(**kwargs)

        if title:
            self.title = title
        if message:
            self.message = message