import sys
import os
import json
from PyQt6.QtWidgets import QApplication, QWidget, QGridLayout, QLabel, QVBoxLayout
from PyQt6.QtCore import QTimer, Qt
from PyQt6.QtGui import QPixmap, QImage
import io
from PIL import Image
from animator import Animator

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def pil_to_pixmap(pil_image):
    buffer = io.BytesIO()
    pil_image.save(buffer, format="PNG")
    buffer.seek(0)
    qimage = QImage.fromData(buffer.read())
    return QPixmap.fromImage(qimage)

class Launcher(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Keyboard Warriors")
        self.setFixedSize(600, 400)
        self.characters = self.scan_characters()
        self.selected_character = None
        # initialize lists
        self.preview_frames =[]
        self.preview_timers = []
        self.preview_labels = []
        self.preview_indices = []
        # build the grid
        self.init_ui()

    def scan_characters(self):
        # scan characters/ folder
        characters = []
        for entry in os.scandir(os.path.join(BASE_DIR, "characters")):
            if entry.is_dir():
                config_path = os.path.join(entry.path, "config.json")
                if os.path.exists(config_path):
                    with open(config_path, "r") as f:
                        config = json.load(f)
                    character_name = config["name"]
                    character_path = entry.path
                    characters.append({"name": character_name, "path":character_path})
        return characters
    
    def on_select(self, character):
        from avatar_window import AvatarWindow
        self.avatar = AvatarWindow(character["path"])
        self.avatar.show()
        QTimer.singleShot(200, self.hide)

    def init_ui(self):
        # build the 2x2 grid of character cards
        layout = QGridLayout()
        self.setLayout(layout)
        
        for i, character in enumerate(self.characters):
            row = i // 2
            col = i % 2
            card = self.create_card(character)
            layout.addWidget(card, row, col)

    def create_card(self, character):
        card = QWidget()
        card.setFixedSize(250, 180)

        # layout to stack preview and name vertically
        layout = QVBoxLayout()
        card.setLayout(layout)

        # preview label
        self.preview_labels.append(QLabel())
        frames = self.load_preview_frames(character["path"])
        self.preview_frames.append(frames)
        self.preview_indices.append(0)
        self.preview_labels[-1].setFixedSize(200, 130)
        self.preview_labels[-1].setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.preview_labels[-1])

        # name label
        name_label = QLabel(character["name"])
        name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(name_label)

        # click handler
        card.mousePressEvent = lambda event: self.on_select(character)

        # animation timer block
        timer = QTimer()
        index = len(self.preview_frames) - 1
        timer.timeout.connect(lambda: self. advance_preview(index))
        timer.start(100)
        self.preview_timers.append(timer)

        return card

    def load_preview_frames(self, character_path):
        temp = Animator(character_path)
        frames = temp.frames["idle"]
        # scale down to fit preview box
        preview_height = 120
        frames = [
            f.resize(
                (int(f.width * preview_height / f.height), preview_height),
                Image.NEAREST
            )
            for f in frames
        ]
        return frames

    def advance_preview(self, index):
        self.preview_indices[index] += 1
        if self.preview_indices[index] >= len(self.preview_frames[index]):
            self.preview_indices[index] = 0
        # Grab the current frame from self.current_anim
        frame = self.preview_frames[index][self.preview_indices[index]]
        # Convert it with pil_to_pixmap and update self.label.setPixmap()
        pilledFrame = pil_to_pixmap(frame)
        self.preview_labels[index].setPixmap(pilledFrame)

def main():
    app = QApplication(sys.argv)
    launcher = Launcher()
    launcher.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()