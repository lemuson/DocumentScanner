from kivy.uix.boxlayout import BoxLayout

class ImageItem(BoxLayout):
    def __init__(self, id_image = None, path = None, delete = None, download = None, **kwargs):
        super().__init__(**kwargs)
        if id_image:
            self.id_image = id_image
        if path:
            self.path = path

        if delete:
            self.ids.delete.bind(on_release = lambda *args: delete(self))
        if download:
            self.ids.download.bind(on_release = lambda *args: download(self))