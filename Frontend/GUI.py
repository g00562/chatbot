from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QTextEdit, QStackedWidget, QWidget,
    QVBoxLayout, QHBoxLayout, QPushButton,
    QFrame, QLabel, QSizePolicy
)
from PyQt5.QtGui import QIcon, QMovie, QColor, QTextCharFormat, QFont, QPixmap
from PyQt5.QtCore import Qt, QSize, QTimer
from dotenv import dotenv_values
from pathlib import Path
import sys


# -------------------- PATH SETUP --------------------

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "Frontend"
FILES_DIR = FRONTEND_DIR / "Files"
GRAPHICS_DIR = FRONTEND_DIR / "Graphics"

FILES_DIR.mkdir(parents=True, exist_ok=True)

env_vars = dotenv_values(BASE_DIR / ".env")
Assistantname = env_vars.get("Assistantname", "Assistant")

old_chat_message = ""


# -------------------- TEXT HELPERS --------------------

def AnswerModifier(answer):
    lines = answer.split('\n')
    non_empty = [line.strip() for line in lines if line.strip()]
    return '\n'.join(non_empty)


def QueryModifier(query):
    query = query.lower().strip()
    words = query.split()

    if not words:
        return ""

    question_words = [
        'how', 'what', 'who', 'where', 'when',
        'why', 'which', 'whom', 'can you',
        "what's", "where's", "how's"
    ]

    if any(query.startswith(word) for word in question_words):
        if query[-1] not in ['.', '?', '!']:
            query += "?"
    else:
        if query[-1] not in ['.', '?', '!']:
            query += "."

    return query.capitalize()


# -------------------- PATH HELPERS --------------------

def TempDirectoryPath(filename):
    return str(FILES_DIR / filename)


def GraphicsDirectoryPath(filename):
    return str(GRAPHICS_DIR / filename)


# -------------------- FILE STATUS FUNCTIONS --------------------

def SetMicrophoneStatus(command):
    (FILES_DIR / "Mic.data").write_text(command, encoding="utf-8")


def GetMicrophoneStatus():
    try:
        return (FILES_DIR / "Mic.data").read_text().strip()
    except:
        return "False"


def SetAssistantStatus(status):
    (FILES_DIR / "Status.data").write_text(status, encoding="utf-8")


def GetAssistantStatus():
    try:
        return (FILES_DIR / "Status.data").read_text()
    except:
        return ""


def ShowTextToScreen(text):
    (FILES_DIR / "Responses.data").write_text(text, encoding="utf-8")


# -------------------- CHAT SECTION --------------------

class ChatSection(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 40, 40, 80)

        self.chat_text_edit = QTextEdit()
        self.chat_text_edit.setReadOnly(True)
        self.chat_text_edit.setFrameStyle(QFrame.NoFrame)
        self.chat_text_edit.setStyleSheet("background-color: black; color: white;")
        layout.addWidget(self.chat_text_edit)

        # GIF
        self.gif_label = QLabel()
        gif_path = GRAPHICS_DIR / "Jarvis.gif"
        if gif_path.exists():
            movie = QMovie(str(gif_path))
            movie.setScaledSize(QSize(480, 270))
            self.gif_label.setMovie(movie)
            movie.start()
        layout.addWidget(self.gif_label)

        # Status Label
        self.status_label = QLabel("")
        self.status_label.setStyleSheet("color: white; font-size: 16px;")
        layout.addWidget(self.status_label)

        font = QFont()
        font.setPointSize(13)
        self.chat_text_edit.setFont(font)

        # Timer
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.loadMessages)
        self.timer.timeout.connect(self.loadStatus)
        self.timer.start(200)

    def loadMessages(self):
        global old_chat_message
        try:
            messages = (FILES_DIR / "Responses.data").read_text()
            if messages and messages != old_chat_message:
                self.chat_text_edit.append(messages)
                old_chat_message = messages
        except:
            pass

    def loadStatus(self):
        try:
            status = (FILES_DIR / "Status.data").read_text()
            self.status_label.setText(status)
        except:
            self.status_label.setText("")


# -------------------- INITIAL SCREEN --------------------

class InitialScreen(QWidget):
    def __init__(self):
        super().__init__()

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)

        # GIF
        gif_label = QLabel()
        gif_path = GRAPHICS_DIR / "Jarvis.gif"
        if gif_path.exists():
            movie = QMovie(str(gif_path))
            movie.setScaledSize(QSize(800, 450))
            gif_label.setMovie(movie)
            movie.start()
        layout.addWidget(gif_label)

        # Status Label
        self.status_label = QLabel("")
        self.status_label.setStyleSheet("color: white; font-size: 16px;")
        layout.addWidget(self.status_label)

        # Mic Icon
        self.icon_label = QLabel()
        self.icon_label.setAlignment(Qt.AlignCenter)
        self.toggled = False
        self.toggle_icon()
        self.icon_label.mousePressEvent = self.toggle_icon
        layout.addWidget(self.icon_label)

        self.setStyleSheet("background-color: black;")

        # Timer
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.loadStatus)
        self.timer.start(200)

    def loadStatus(self):
        try:
            status = (FILES_DIR / "Status.data").read_text()
            self.status_label.setText(status)
        except:
            self.status_label.setText("")

    def toggle_icon(self, event=None):
        if self.toggled:
            icon_path = GRAPHICS_DIR / "Mic_off.png"
            SetMicrophoneStatus("True")
        else:
            icon_path = GRAPHICS_DIR / "Mic_on.png"
            SetMicrophoneStatus("False")

        if icon_path.exists():
            pixmap = QPixmap(str(icon_path)).scaled(60, 60)
            self.icon_label.setPixmap(pixmap)

        self.toggled = not self.toggled


# -------------------- MAIN WINDOW --------------------

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle(Assistantname)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Window)

        stacked_widget = QStackedWidget(self)
        stacked_widget.addWidget(InitialScreen())
        stacked_widget.addWidget(ChatSection())

        self.setCentralWidget(stacked_widget)

        # Fullscreen safely
        screen = QApplication.primaryScreen().availableGeometry()
        self.setGeometry(screen)
        self.setStyleSheet("background-color: black;")


# -------------------- RUN GUI --------------------

def GraphicalUserInterface():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    GraphicalUserInterface()