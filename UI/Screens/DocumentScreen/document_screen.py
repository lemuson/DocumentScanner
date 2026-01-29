import os
import random
import string
import threading

from PIL import Image, ImageOps
from kivy.app import App
from kivy.core.image import Image as CoreImage
from kivy.clock import mainthread
from kivy.factory import Factory
from kivy.uix.screenmanager import Screen

from Scanner.scanner import scan_image
from Storage.app_storage import Database
from Storage.device_storage import Storage

class DocumentScreen(Screen):
    database = Database()
    storage = Storage()

    id_document = None
    on_selection = None

    '''======================ДОКУМЕНТЫ======================'''
    '''СОЗДАТЬ ДОКУМЕНТ'''
    @mainthread
    def add_document(self, title = "Scanner"):
        self.id_document = self.database.add_document(title)
        self.ids.title.text = title

        self.add_images()

    '''ПОКАЗАТЬ СОДЕРЖИМОЕ'''
    @mainthread
    def show_document(self, id_document = None):
        self.ids.content.clear_widgets()
        if id_document:
            self.id_document = id_document

        if self.on_selection:
            self.on_selection()
            self.on_selection = None

        try:
            document_data = self.database.get_document(self.id_document)

            self.ids.title.text = document_data['title'] or ''
            for photo in document_data['photos']:
                photo_id = photo['ID'] or ''
                path = photo['path'] or ''

                self.show_image(self.ids.content, path, photo_id)
        except Exception as exception:
            App.get_running_app().message("Ошибка", f"Не удалось загрузить изображение: {exception}")

    '''УДАЛИТЬ ДОКУМЕНТ'''
    def delete_document(self):
        self.database.delete_document(self.id_document)
        self.open_main_screen()

    '''СКАЧАТЬ ДОКУМЕНТ'''
    def download_document(self):
        try:
            photos = self.database.get_images(self.id_document)
            for photo in photos:
                self.download_image(photo['path'] or '')
        except Exception as exception:
            App.get_running_app().message("Ошибка", f"Не удалось скачать изображения: {exception}")

    '''ПЕРЕИМЕНОВАТЬ ДОКУМЕНТ'''
    def rename_document(self, text):
        self.database.update_document(self.id_document, text)
    ''''====================================================='''



    '''=====================ИЗОБРАЖЕНИЯ====================='''
    '''ДОБАВИТЬ ИЗОБРАЖЕНИЕ'''
    @mainthread
    def add_images(self):
        @mainthread
        def on_selection(selected_images):
            if selected_images:
                if self.on_selection:
                    self.on_selection()
                    self.on_selection = None

                save_path = os.path.join(App.get_running_app().user_data_dir, f"temp")
                os.makedirs(save_path, exist_ok = True)
                thread = threading.Thread(
                    target = save_images,
                    args = (selected_images, save_path,),
                    daemon = True
                )
                thread.start()

        def save_images(selected_images, save_path):
            for selected_image_path in selected_images:
                try:
                    processed_image = scan_image(selected_image_path)
                    if processed_image is None:
                        App.get_running_app().message("Ошибка", f"Не удалось обработать {selected_image_path}")
                        continue

                    image_pil = Image.fromarray(processed_image)
                    saved_path = compress(image_pil, save_path)
                    self.database.add_image(self.id_document, saved_path)

                except Exception as image_exception:
                    App.get_running_app().message("Ошибка", str(image_exception))

            self.show_document()

        def compress(image_pil, save_path):
            image_name = f"scan_{''.join(random.choices(string.ascii_letters + string.digits, k = 8))}.jpg"
            image_path = os.path.join(save_path, image_name)

            width, height = image_pil.size
            image_resized = image_pil.resize((int(width * 0.7), int(height * 0.7)), Image.LANCZOS)
            image_resized = ImageOps.exif_transpose(image_resized)

            image_resized.save(image_path, format='JPEG', quality=50)

            return image_path

        """"""""""""""""""""""""""""""""
        try:
            self.storage.open(multiple = True, callback = on_selection)
        except Exception as exception:
            App.get_running_app().message("Ошибка", str(exception))

    '''ОТОБРАЗИТЬ ИЗОБРАЖЕНИЕ'''
    @mainthread
    def show_image(self, content, path, photo_id):
        if not os.path.exists(path):
            return

        image = Factory.ImageItem()
        image.download_callback = self.download_image
        image.delete_callback = self.delete_image
        image.texture = CoreImage(path).texture
        image.id_image = photo_id
        image.path = path

        content.add_widget(image)

    '''УДАЛИТЬ ИЗОБРАЖЕНИЕ'''
    def delete_image(self, image):
        try:
            self.database.delete_image(image.id_image)
            if os.path.exists(image.path):
                os.remove(image.path)

            if image.parent:
                image.parent.remove_widget(image)

        except Exception as exception:
            App.get_running_app().message("Ошибка", f"Не удалось удалить изображение: {exception}")

    '''СКАЧАТЬ ИЗОБРАЖЕНИЕ'''
    def download_image(self, image):
        try:
            if hasattr(image, "path"):
                self.storage.save(image.path)
            else:
                self.storage.save(image)
        except Exception as exception:
            App.get_running_app().message("Ошибка", str(exception))
    '''====================================================='''



    '''ПЕРЕХОД К ЭКРАНУ main'''
    def open_main_screen(self):
        self.ids.content.clear_widgets()
        self.on_selection = None
        self.id_document = None
        self.manager.current = 'main'