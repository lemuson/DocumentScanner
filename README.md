# DocumentScanner
Кроссплатформенное приложение для сканирования документов, написанное на Python с использованием фреймворка Kivy и библиотеки компьютерного зрения OpenCV. Приложение позволяет организовывать фотографии в документы и улучшать качество изображения для достижения эффекта сканера.


## Установка и запуск
<details>
<summary>Установка и запуск на Windows</summary>

```bash
git clone https://github.com/lemuson/DocumentScanner.git
cd DocumentScanner
pip install kivy opencv-python pillow numpy plyer
```
</details>

<details>
<summary>Сборка на Android</summary>

Необходимо предварительно установить Buildozer и WSL + Ubuntu
```bash
sudo apt update -y
sudo apt install -y python3 python3-pip
sudo apt update -y
sudo apt install -y git zip unzip openjdk-17-jdk python3-pip autoconf libtool
sudo apt install -y pkg-config zlib1g-dev libncurses5-dev libncursesw5-dev
sudo apt install -y cmake libffi-dev libssl-dev
pip install --upgrade buildozer
pip install --upgrade Cython==0.29.33 virtualenv
git clone https://github.com/kivy/buildozer.git
cd buildozer
pip install .
cd ..
```

Инициализация buildozer.spec:
```bash
buildozer init
```
Заполните файл buildozer.spec ([пример](buildozer.spec)) и запустите сборку:
```bash
buildozer android debug
```
</details>

## Технологии
* **Язык:** Python 3.x
* **UI Фреймворк:** [Kivy](https://kivy.org/)
* **Компьютерное зрение:** [OpenCV](https://opencv.org/)
* **Обработка изображений:** [Pillow (PIL)](https://python-pillow.org/)
* **База данных:** SQLite3
* **Системное взаимодействие:** [Pyjnius](https://github.com/kivy/pyjnius) (Android API), [Plyer](https://github.com/kivy/plyer) (Windows FileChooser)

## Структура проекта
```html
├── main.py                 # Точка входа в приложение
├── database_app.db         # Локальная БД SQLite (создается при запуске)
├── Scanner/
│   └── scanner.py          # Логика обработки изображений
├── Storage/
│   ├── app_storage.py      # Класс для работы с SQLite
│   └── device_storage.py   # Логика работы с памятью устройства (Android/Windows)
├── UI/
│   ├── Elements/           # Кастомные виджеты
│   └── Screens/            # Экраны приложения
│       ├── MainScreen/     # Список всех документов
│       └── DocumentScreen/ # Содержимое конкретного документа
└── Assets/                 # Иконки и графические ресурсы
```

## Пример работы

<table style="width: 100%;">
  <tr>
    <td align="center" width="50%">
      <b>Главный экран</b><br>
      <img src="Screenshots/MainScreen.png" width="100%">
    </td>
    <td align="center" width="50%">
      <b>Открытие галереи</b><br>
      <img src="Screenshots/Gallery.png" width="100%">
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <br><b>Экран документа</b><br>
      <img src="Screenshots/DocumentScreen.png" width="100%">
    </td>
    <td align="center" width="50%">
      <br><b>Окно ошибки</b><br>
      <img src="Screenshots/Error.png" width="100%">
    </td>
  </tr>
</table>
