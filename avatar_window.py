from PyQt6.QtWidgets import QApplication, QMainWindow, QLabel
from PyQt6.QtCore import Qt
from PyQt6.QtCore import QTimer
from PyQt6.QtGui import QPixmap, QImage
from PyQt6.QtGui import QCursor
from options_menu import OptionsMenu

import sys
import io
import animator
import key_watcher
import time
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def pil_to_pixmap(pil_image):
    buffer = io.BytesIO()
    pil_image.save(buffer, format="PNG")
    buffer.seek(0)
    qimage = QImage.fromData(buffer.read())
    return QPixmap.fromImage(qimage)

class AvatarWindow(QMainWindow):
    def __init__(self, character_path):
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
        self.combo_threshold = 40
        self.idle_start = time.time()
        self.crouch_state = "none" # entering | held | exiting
        self.halfway = 0
        self.prev_display_speed = 0.0
        self.prev_speed = 0
        self.was_running = False
        self.backspace_cooldown = 0.0
        self.last_seen_follow = False
        self.hurt_state = "none"
        self.hurt_halfway = 0

        self.anim_offsets = {
            "idle":           (0, 0),
            "walk":           (0, 0),
            "run":            (0, 0),
            "heal":           (0, -36),
            "attack":         (-150, 0),
            "movement":       (0, 0),
            "after_movement": (0, -36),
            "caps_lock":      (0, 0),
            "backspace":      (-120, -10),
            "enter":          (0, -36)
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

        self.animator = animator.Animator(character_path)
        self.key_watcher = key_watcher.KeyWatcher()
        self.last_seen_caps = self.key_watcher.caps_lock_on
        self.current_anim = self.animator.frames["idle"]
        self.label = QLabel(self)
        self.label.setScaledContents(False)
        self.label.setFixedSize(self.width(), self.height())
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        frame = self.animator.frames["idle"][0]
        pilled_frame = pil_to_pixmap(frame)
        self.label.setPixmap(pilled_frame)
        self.setCentralWidget(self.label)
        self.options_menu = OptionsMenu(self.animator, character_path, parent=self)
        self.options_menu.scale_changed.connect(self.on_scale_changed)
        self.options_menu.offset_changed.connect(self.on_offset_changed)
        self.last_seen_options = False


    def tick(self):

        if self.key_watcher.quit:
            QApplication.quit()

        if self.last_seen_keypress != self.key_watcher.last_keypress:
            self.speed = min(1.0, self.speed + 0.15)
            self.last_seen_keypress = self.key_watcher.last_keypress
            if self.display_speed >= 0.5:
                self.combo += 1

        self.speed *= 0.92

        self.display_speed += (self.speed - self.display_speed) * 0.1

        # Mouse Follow Block
        if self.key_watcher.mouse_follow_on:
            self.base_x = QCursor.pos().x() - self.width() // 2
            self.base_y = QCursor.pos().y() - self.height() // 2
            if self.last_seen_follow != self.key_watcher.mouse_follow_on:
                self.current_anim = self.animator.frames["movement"]
                self.hurt_halfway = len(self.animator.frames["movement"]) // 2
                self.hurt_state = "entering"
                self.current_frame = 0
        elif self.last_seen_follow != self.key_watcher.mouse_follow_on:
            self.hurt_state = "exiting"
            self.current_frame = self.hurt_halfway
            self.current_anim = self.animator.frames["movement"]
        self.last_seen_follow = self.key_watcher.mouse_follow_on

        # Options Menu Block
        if self.key_watcher.options_open != self.last_seen_options:
            self.last_seen_options = self.key_watcher.options_open
            if self.key_watcher.options_open:
                self.options_menu.position_near_avatar(
                    self.base_x, self.base_y, self.width()
                )
                self.options_menu.show()
            else:
                self.options_menu.hide()

        # Attack Combo Check
        if self.combo >= self.combo_threshold and self.crouch_state == "none":
            if time.time() - self.special_cooldown > 1.0:
                self.playing_special = True
                self.current_anim = self.animator.frames["attack"]
                self.current_frame = 0
                self.special_cooldown = time.time()
                self.combo = 0

        # Enter Check
        if self.key_watcher.last_enter != self.last_seen_enter and self.crouch_state == "none":
            if time.time() - self.special_cooldown > 1.0:
                self.last_seen_enter = self.key_watcher.last_enter
                self.playing_special = True
                self.current_anim = self.animator.frames["enter"]
                self.current_frame = 0
                self.special_cooldown = time.time()

        # Backspace Check
        if self.key_watcher.last_backspace != self.last_seen_backspace and self.crouch_state == "none":
            if time.time() - self.backspace_cooldown > 3.0:
                self.last_seen_backspace = self.key_watcher.last_backspace
                self.playing_special = True
                self.current_anim = self.animator.frames["backspace"]
                self.current_frame = 0
                self.special_cooldown = time.time()
                self.backspace_cooldown = time.time()

        # Special Finish Block
        if self.current_frame >= len(self.current_anim) - 1:
            if self.crouch_state == "exiting":
                self.crouch_state = "none"
                self.current_anim = self.animator.frames["idle"]
                self.current_frame = 0
            elif self.hurt_state == "exiting":
                self.hurt_state = "none"
                self.current_anim = self.animator.frames["heal"]
                self.current_frame = 0
                self.playing_special = True
            else:
                self.playing_special = False
                self.current_frame = 0

        if self.hurt_state == "exiting" and self.current_frame >= len(self.animator.frames["movement"]) - 1:
            self.hurt_state = "none"
            self.current_anim = self.animator.frames["heal"]
            self.current_frame = 0
            self.playing_special = True

        # Advance self.current_frame Block
        if self.crouch_state == "held" and self.current_anim == self.animator.frames["caps_lock"]:
            self.current_frame = self.halfway  # freeze here
        elif self.playing_special or self.current_anim == self.animator.frames["caps_lock"] or self.current_anim == self.animator.frames["movement"]:
            self.current_frame += 1
        else:
            self.current_frame += 0.5 + (self.speed * 12)

        if self.crouch_state == "entering" and self.current_frame >= self.halfway:
            self.crouch_state = "held"

        if self.hurt_state == "held":
            self.current_frame = self.hurt_halfway

        if self.hurt_state == "entering" and self.current_frame >= self.hurt_halfway:
            self.hurt_state = "held"

        # Speed Animation Block
        if not self.playing_special and not self.key_watcher.caps_lock_on and not self.key_watcher.mouse_follow_on and self.hurt_state == "none":
            if self.display_speed >= 0.5:
                self.was_running = True
                if self.current_anim != self.animator.frames["run"]:
                    self.current_anim = self.animator.frames["run"]
                    self.current_frame = 0
            elif self.display_speed >= 0.1:
                if self.current_anim != self.animator.frames["walk"]:
                    self.current_anim = self.animator.frames["walk"]
                    self.current_frame = 0
            else:
                if self.current_anim != self.animator.frames["idle"]:
                    self.current_anim = self.animator.frames["idle"]
                    self.current_frame = 0
                    self.idle_start = time.time()
                self.combo = 0

        # Slide animation Block
        #if self.was_running and self.display_speed < 0.25:
        #    if time.time() - self.special_cooldown > 1.0:
        #        self.was_running = False
        #        self.playing_special = True
        #        self.current_anim = self.animator.slide_frames
        #        self.current_frame = 0
        #        self.special_cooldown = time.time()

        # Healing Animation Block
        if time.time() - self.idle_start >= 30 and self.crouch_state == "none":
            if self.playing_special == False and  self.current_anim == self.animator.frames["idle"]:
                self.current_anim = self.animator.frames["heal"]
                self.current_frame = 0
                self.playing_special = True
                self.idle_start = time.time()

        # Crouching Animation Block
        if self.key_watcher.caps_lock_on != self.last_seen_caps:
            self.last_seen_caps = self.key_watcher.caps_lock_on
            if self.key_watcher.caps_lock_on and not self.playing_special:
                halfway = len(self.animator.frames["caps_lock"]) // 2

                self.current_anim = self.animator.frames["caps_lock"]
                self.crouch_state = "entering"
                self.halfway = len(self.animator.frames["caps_lock"]) // 2
                self.hurt_halfway = len(self.animator.frames["movement"]) // 2
                self.current_frame = 0
            
            elif not self.key_watcher.caps_lock_on and self.current_anim == self.animator.frames["caps_lock"]:
                self.crouch_state = "exiting"
                self.current_frame = self.halfway


        # Wrap Around Then Convert Block
        if self.current_frame >= len(self.current_anim):
            self.current_frame = 0
        # Grab the current frame from self.current_anim
        frame = self.current_anim[int(self.current_frame)]
        # Convert it with pil_to_pixmap and update self.label.setPixmap()
        pilledFrame = pil_to_pixmap(frame)

        # Offset Check Block
        if self.current_anim == self.animator.frames["attack"]:
            offset = self.anim_offsets["attack"]
        elif self.current_anim == self.animator.frames["heal"]:
            offset = self.anim_offsets["heal"]
        elif self.current_anim == self.animator.frames["enter"]:
            offset = self.anim_offsets["enter"]
        elif self.current_anim == self.animator.frames["backspace"]:
            offset = self.anim_offsets["backspace"]
        else:
            offset = (0, 0)

        self.move(self.base_x + offset[0], self.base_y + offset[1])
        self.label.setPixmap(pilledFrame)
        self.prev_display_speed = self.display_speed
        self.prev_speed = self.speed

    def on_scale_changed(self, value):
        """Reload all animations at new scale - called live from options menu"""
        import os
        self.animator = animator.Animator(
            os.path.join(BASE_DIR, self.animator.character_path),
            scale_override=value
        )
        self.current_anim = self.animator.frames["idle"]
        self.current_frame = 0
        
    def on_offset_changed(self, slot, x, y):
        """Update offset live - called from options menu spinboxes"""
        self.anim_offsets[slot] = (x, y)
        # also update the animator's own offsets so save works correctly
        self.animator.offsets[slot] = [x, y]


def main():
    import signal
    signal.signal(signal.SIGINT, signal.SIG_DFL)
    app = QApplication(sys.argv)
    window = AvatarWindow(os.path.join(BASE_DIR, "characters/zero2"))
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()