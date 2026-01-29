from kivy.app import App
from kivy.clock import mainthread
from kivy.factory import Factory
from kivy.lang import Builder
from kivy.uix.screenmanager import ScreenManager

from UI.Screens.DocumentScreen.document_screen import DocumentScreen
from UI.Screens.MainScreen.main_screen import MainScreen

class DocumentScanner(App):
    def build(self):
        Builder.load_file('UI/Elements/ModalMessage/modal_message.kv')
        Builder.load_file('UI/Elements/RoundButton/round_button.kv')
        Builder.load_file('UI/Elements/DocumentItem/document_item.kv')
        Builder.load_file('UI/Elements/ImageItem/image_item.kv')

        Builder.load_file('UI/Screens/MainScreen/main_screen.kv')
        Builder.load_file('UI/Screens/DocumentScreen/document_screen.kv')

        self.root = ScreenManager()
        self.root.add_widget(MainScreen(name = 'main'))
        self.root.add_widget(DocumentScreen(name = 'document'))

        return self.root

    @mainthread
    def message(self, title, message):
        modal = Factory.ModalMessage()
        modal.title = title
        modal.message = message

        modal.open()
        print(message)

if __name__ == "__main__":
    DocumentScanner().run()