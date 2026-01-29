from kivy.uix.boxlayout import BoxLayout
from kivy.uix.behaviors import ButtonBehavior

class DocumentItem(ButtonBehavior, BoxLayout):
    def __init__(self, id_document = None, title = None, first_page = None, pages = None, on_release = None, **kwargs):
        super().__init__(**kwargs)
        self.id_document = id_document

        if title:
            self.title = title
        if pages:
            self.subtitle = f"Изображений: {pages}"
        if first_page:
            self.first_page = first_page

        if on_release:
            self.bind(on_release = lambda instance: on_release(self))