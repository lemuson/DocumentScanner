import mimetypes
import os
import random
import shutil
import string

from kivy.utils import platform

class Storage:
    REQUEST_CODE_SINGLE = 50010
    REQUEST_CODE_MULTIPLE = 50011


    def __init__(self):
        self.callback = None
        self.multiple = None
        self.open_function = None
        self.save_function = None
        self.saved_folder = None

        '''WINDOWS'''
        self.filechooser = None
        def init_open_windows():
            from plyer import filechooser

            self.filechooser = filechooser
            self.open_function = self.open_windows

        def init_save_windows():
            self.saved_folder = os.path.join(os.getcwd(), "DocumentScanner")
            self.save_function = self.save_windows


        '''ANDROID'''
        self.activity = None
        self.mActivity = None
        self.Intent = None
        self.MediaStoreImagesMedia = None
        self.PythonActivity = None
        self.ContentResolver = None
        self.MediaScannerConnection = None
        self.context = None
        def init_open_android():
            from android import activity, mActivity
            from jnius import autoclass

            self.activity = activity
            self.mActivity = mActivity
            self.Intent = autoclass('android.content.Intent')
            self.MediaStoreImagesMedia = autoclass('android.provider.MediaStore$Images$Media')
            self.PythonActivity = autoclass('org.kivy.android.PythonActivity')
            self.ContentResolver = mActivity.getContentResolver()

            self.open_function = self.open_android

        def init_save_android():
            from android import activity, mActivity
            from jnius import autoclass

            self.MediaScannerConnection = autoclass('android.media.MediaScannerConnection')
            self.PythonActivity = autoclass('org.kivy.android.PythonActivity')
            self.context = self.PythonActivity.mActivity

            self.saved_folder = "/storage/emulated/0/Pictures/DocumentScanner"
            self.save_function = self.save_android


        '''INITIALIZE'''
        try:
            match platform:
                case 'android':
                    self.init_open = init_open_android
                    self.init_save = init_save_android
                case 'win':
                    self.init_open = init_open_windows
                    self.init_save = init_save_windows
        except Exception as exception:
            raise Exception(f"Ошибка инициализации: {exception}")


    def open(self, multiple = True, callback = None):
        self.multiple = multiple
        self.callback = callback

        if not self.init_open is None:
            self.init_open()
            self.init_open = None

        if not self.open_function is None:
            self.open_function()

    def save(self, path):
        if not self.init_save is None:
            self.init_save()
            self.init_save = None

        os.makedirs(self.saved_folder, exist_ok = True)
        if not self.save_function is None:
            self.save_function(path)


    '''WINDOWS'''
    def open_windows(self):
        self.filechooser.open_file(
                title = "Выберите изображения",
                filters = [("Изображения", "*.png;*.jpg;*.jpeg;*.bmp;*.gif")],
                multiple = self.multiple,
                on_selection = self.callback
            )

    def save_windows(self, path):
        if path is None or not isinstance(path, str):
            return

        ext = os.path.splitext(path)[1]
        filename = f"Scanned_{''.join(random.choices(string.ascii_letters + string.digits, k = 8))}"
        filename = filename + ext

        dest_path = os.path.join(self.saved_folder, filename)

        shutil.copy(path, dest_path)


    '''ANDROID'''
    def open_android(self):
        try:
            self.activity.bind(on_activity_result = self.on_activity_result)
            intent = self.Intent(self.Intent.ACTION_PICK, self.MediaStoreImagesMedia.EXTERNAL_CONTENT_URI)
            intent.putExtra(self.Intent.EXTRA_ALLOW_MULTIPLE, self.multiple)
            intent.setType("image/*")

            # Выбор через BottomSheet
            # intent = self.Intent(self.Intent.ACTION_GET_CONTENT)
            # intent.setType("image/*")
            # intent.putExtra(self.Intent.EXTRA_ALLOW_MULTIPLE, self.multiple)
            # intent.addCategory(self.Intent.CATEGORY_OPENABLE)

            request_code = self.REQUEST_CODE_MULTIPLE if self.multiple else self.REQUEST_CODE_SINGLE
            self.mActivity.startActivityForResult(intent, request_code)
        except Exception as exception:
            raise Exception(f"Не удалось открыть галерею: {exception}")

    def on_activity_result(self, request_code, result_code, intent):
        self.activity.unbind(on_activity_result = self.on_activity_result)
        if result_code != self.mActivity.RESULT_OK:
            return

        uris = []
        if request_code == self.REQUEST_CODE_SINGLE:
            data_uri = intent.getData()
            if data_uri:
                uris.append(data_uri)
        elif request_code == self.REQUEST_CODE_MULTIPLE:
            clipData = intent.getClipData()
            if clipData:
                for i in range(clipData.getItemCount()):
                    uris.append(clipData.getItemAt(i).getUri())
            else:
                data_uri = intent.getData()
                if data_uri:
                    uris.append(data_uri)

        images = []
        for uri in uris:
            path = self.get_path(uri)
            if path:
                images.append(path)

        if self.callback:
            self.callback(images)

        # if self.callback:
        #     self.callback([(uri.toString()) for uri in uris])

    def get_path(self, uri):
        try:
            projection = ["_data"]
            cursor = self.ContentResolver.query(uri, projection, None, None, None)
            if cursor:
                index = cursor.getColumnIndexOrThrow("_data")
                cursor.moveToFirst()
                path = cursor.getString(index)
                cursor.close()
                return path
        except Exception as exception:
            raise Exception(f"Не удалось получить путь к изображению: {exception}")
        return None

    def save_android(self, path):
        if path is None or not isinstance(path, str):
            return

        ext = os.path.splitext(path)[1]
        filename = f"Scanned_{''.join(random.choices(string.ascii_letters + string.digits, k = 8))}"
        filename = filename + ext

        dest_path = os.path.join(self.saved_folder, filename)

        shutil.copy(path, dest_path)

        mime_type, _ = mimetypes.guess_type(dest_path)
        if mime_type is None:
            mime_type = "image/jpeg"

        self.MediaScannerConnection.scanFile(
            self.context,
            [dest_path],
            [mime_type],
            None
        )