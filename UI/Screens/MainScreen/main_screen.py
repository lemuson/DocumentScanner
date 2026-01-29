from datetime import datetime

from kivy.app import App
from kivy.factory import Factory
from kivy.uix.screenmanager import Screen

from Storage.app_storage import Database

class MainScreen(Screen):
    database = Database()

    '''ОТОБРАЗИТЬ ДОКУМЕНТЫ'''
    def on_pre_enter(self, *args):
        try:
            documents = self.database.get_documents()
            self.ids.content.clear_widgets()

            for document in documents:
                item = Factory.DocumentItem()
                item.first_page = document['cover'] or ''
                item.id_document = document['ID'] or ''
                item.title = document['title'] or ''
                item.pages = document['pages'] or 0
                item.release_callback = self.open_document

                self.ids.content.add_widget(item)
        except Exception as exception:
            App.get_running_app().message("Ошибка", str(exception))

    '''СОЗДАНИЕ ДОКУМЕНТА'''
    def add_document(self):
        screen = self.manager.get_screen('document')

        screen.on_selection = self.open_document_screen
        screen.add_document(f"Scanner {datetime.now().strftime('%d.%m.%Y %H:%M')}")

    '''ОТКРЫТЬ ДОКУМЕНТ'''
    def open_document(self, document):
        screen = self.manager.get_screen('document')

        screen.on_selection = self.open_document_screen
        screen.show_document(document.id_document)


    '''ПЕРЕХОД К ЭКРАНУ document'''
    def open_document_screen(self):
        self.manager.current = 'document'