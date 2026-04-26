import sys
from PyQt6.QtWidgets import QApplication, QMainWindow, QLabel
from PyQt6.QtCore import Qt
from PyQt6.QtCore import QTimer

from PyQt6.QtGui import QPixmap, QImage
import io

import animator
import key_watcher
import time

def pil_to_pixmap(pil_image):
    buffer = io.BytesIO()
    pil_image.save(buffer, format="PNG")
    buffer.seek(0)
    qimage = QImage.fromData(buffer.read())
    return QPixmap.fromImage(qimage)

class AvatarWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        # instance variables
        self.current_frame = 0
        self.speed = 0.0
        self.display_speed = 0.0
        self.last_seen_keypress = 0.0
        self.last_seen_enter = 0.0
        self.playing_special = False
        self.special_cooldown = 0.0
        self.last_seen_backspace = 0.0
        self.combo = 0
        self.combo_threshold = 20
        self.idle_start = time.time()

        self.anim_offsets = {
            "idle":  (0, 0),
            "walk":  (0, 0),
            "run":   (0, 0),
            "jump":  (0, -36),
            "dodge": (-150, -36),
            "healing": (0, -36),
            "atk":   (-150, 0),  # shift left to compensate for slash
        }

        # setup timer
        self.timer = QTimer()
        self.timer.timeout.connect(self.tick)
        self.timer.start(60)

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(
            Qt.WidgetAttribute.WA_TranslucentBackground
        )

        self.setFixedSize(
           550, 550
        )

        screen = QApplication.primaryScreen().geometry()         
        self.base_x = screen.width() - 560
        self.base_y = screen.height() - 520
        self.move(self.base_x, self.base_y)

        self.animator = animator.Animator(scale=3)
        self.key_watcher = key_watcher.KeyWatcher()
        self.current_anim = self.animator.idle_frames
        self.label = QLabel(self)
        self.label.setScaledContents(False)
        self.label.setFixedSize(self.width(), self.height())
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        frame = self.animator.idle_frames[0]
        pilled_frame = pil_to_pixmap(frame)
        self.label.setPixmap(pilled_frame)
        self.setCentralWidget(self.label)

    def tick(self):

        if self.last_seen_keypress != self.key_watcher.last_keypress:
            self.speed = min(1.0, self.speed + 0.15)
            self.last_seen_keypress = self.key_watcher.last_keypress
            self.combo += 1

        self.speed *= 0.92

        self.display_speed += (self.speed - self.display_speed) * 0.1

        # Attack Combo Check
        if self.combo >= self.combo_threshold:
            if time.time() - self.special_cooldown > 1.0:
                self.playing_special = True
                self.current_anim = self.animator.atk_frames
                offset = self.anim_offsets["atk"]
                self.current_frame = 0
                self.special_cooldown = time.time()
                self.combo = 0

        # Enter Check
        if self.key_watcher.last_enter != self.last_seen_enter:
            if time.time() - self.special_cooldown > 1.0:
                self.last_seen_enter = self.key_watcher.last_enter
                self.playing_special = True
                self.current_anim = self.animator.jump_frames
                self.current_frame = 0
                self.special_cooldown = time.time()

        # Backspace Check
        if self.key_watcher.last_backspace != self.last_seen_backspace:
            if time.time() - self.special_cooldown > 1.0:
                self.last_seen_backspace = self.key_watcher.last_backspace
                self.playing_special = True
                self.current_anim = self.animator.dodge_frames
                self.current_frame = 0
                self.special_cooldown = time.time()

        # Special Finish Block
        if self.current_frame >= len(self.current_anim) - 1:
            self.playing_special = False
            self.current_frame = 0

        # Advance self.current_frame Block
        if self.playing_special:
            self.current_frame += 1
        else:
            self.current_frame += 0.5 + (self.speed * 12)

        # Speed Animation Block
        if self.playing_special == False:
            if self.display_speed >= 0.5:
                if self.current_anim != self.animator.run_frames:
                    self.current_anim = self.animator.run_frames
                    self.current_frame = 0
            elif self.display_speed >= 0.1:
                if self.current_anim != self.animator.walk_frames:
                    self.current_anim = self.animator.walk_frames
                    self.current_frame = 0
            else:
                if self.current_anim != self.animator.idle_frames:
                    self.current_anim = self.animator.idle_frames
                    self.current_frame = 0
                    self.idle_start = time.time()
                self.combo = 0

        # Healing animation Block
        if time.time() - self.idle_start >= 15:
            if self.playing_special == False and self.current_anim == self.animator.idle_frames:
                self.current_anim = self.animator.healing_frames
                self.current_frame = 0
                self.playing_special = True
                self.idle_start = time.time()


        # Wrap it back 0 when it exceeds the length of self.current_anim
        if self.current_frame >= len(self.current_anim):
            self.current_frame = 0
        # Grab the current frame from self. current_anim
        frame = self.current_anim[int(self.current_frame)]
        # Convert it with pil_to_pixmap and update self.label.setPixmap()
        pilledFrame = pil_to_pixmap(frame)

        # Offset Check Block
        if self.current_anim == self.animator.atk_frames:
            offset = self.anim_offsets["atk"]
        elif self.current_anim == self.animator.healing_frames:
            offset = self.anim_offsets["healing"]
        elif self.current_anim == self.animator.jump_frames:
            offset = self.anim_offsets["jump"]
        elif self.current_anim == self.animator.dodge_frames:
            offset = self.anim_offsets["dodge"]
        else:
            offset = (0, 0)

        self.move(self.base_x + offset[0], self.base_y + offset[1])
        self.label.setPixmap(pilledFrame)

def main():
    import signal
    signal.signal(signal.SIGINT, signal.SIG_DFL)
    app = QApplication(sys.argv)
    window = AvatarWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()