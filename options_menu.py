import json
import os
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QSlider, QPushButton, QGroupBox, QSpinBox
)
from PyQt6.QtCore import Qt, pyqtSignal

class OptionsMenu(QWidget):
    # signals so avatar_window can react to changes live
    scale_changed = pyqtSignal(int)
    offset_changed = pyqtSignal(str, int, int)  # slot_name, x, y
    closed = pyqtSignal()

    def __init__(self, animator, character_path, parent=None):
        super().__init__(parent)
        self.animator = animator
        self.character_path = character_path
        self.config_path = os.path.join(character_path, "config.json")

        self.setWindowTitle("Options")
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool |
            Qt.WindowType.BypassWindowManagerHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WidgetAttribute.WA_X11DoNotAcceptFocus)
        self.setFixedWidth(300)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)

        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        self.setLayout(layout)

        # --- Header ---
        header = QLabel("⚙ Options")
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header.setStyleSheet("font-size: 16px; font-weight: bold; padding: 8px;")
        layout.addWidget(header)

        # --- Scale ---
        scale_group = QGroupBox("Scale")
        scale_layout = QHBoxLayout()
        scale_group.setLayout(scale_layout)

        self.scale_label = QLabel(f"{self.animator.scale}x")
        self.scale_label.setFixedWidth(30)

        scale_slider = QSlider(Qt.Orientation.Horizontal)
        scale_slider.setMinimum(1)
        scale_slider.setMaximum(6)
        scale_slider.setValue(self.animator.scale)
        scale_slider.setTickInterval(1)
        scale_slider.valueChanged.connect(self.on_scale_changed)

        scale_layout.addWidget(QLabel("1x"))
        scale_layout.addWidget(scale_slider)
        scale_layout.addWidget(QLabel("6x"))
        scale_layout.addWidget(self.scale_label)
        layout.addWidget(scale_group)

        # --- Offsets ---
        offset_group = QGroupBox("Animation Offsets")
        offset_layout = QVBoxLayout()
        offset_group.setLayout(offset_layout)

        self.offset_spinboxes = {}

        for slot in self.animator.offsets:
            row = QHBoxLayout()
            label = QLabel(slot.replace("_", " ").title())
            label.setFixedWidth(100)

            x_spin = QSpinBox()
            x_spin.setRange(-500, 500)
            x_spin.setValue(self.animator.offsets[slot][0])
            x_spin.setPrefix("X: ")

            y_spin = QSpinBox()
            y_spin.setRange(-500, 500)
            y_spin.setValue(self.animator.offsets[slot][1])
            y_spin.setPrefix("Y: ")

            # connect both spinboxes to the same handler
            x_spin.valueChanged.connect(lambda val, s=slot: self.on_offset_changed(s))
            y_spin.valueChanged.connect(lambda val, s=slot: self.on_offset_changed(s))

            self.offset_spinboxes[slot] = (x_spin, y_spin)

            row.addWidget(label)
            row.addWidget(x_spin)
            row.addWidget(y_spin)
            offset_layout.addLayout(row)

        layout.addWidget(offset_group)

        # --- Save & Close buttons ---
        button_row = QHBoxLayout()

        save_btn = QPushButton("Save to Config")
        save_btn.clicked.connect(self.save_to_config)

        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.on_close)

        button_row.addWidget(save_btn)
        button_row.addWidget(close_btn)
        layout.addLayout(button_row)

        self.adjustSize()

    def on_scale_changed(self, value):
        self.scale_label.setText(f"{value}x")
        self.scale_changed.emit(value)

    def on_offset_changed(self, slot):
        x = self.offset_spinboxes[slot][0].value()
        y = self.offset_spinboxes[slot][1].value()
        self.offset_changed.emit(slot, x, y)

    def save_to_config(self):
        """Write current scale and offsets back to config.json"""
        with open(self.config_path, "r") as f:
            config = json.load(f)

        config["scale"] = self.animator.scale

        for slot, (x_spin, y_spin) in self.offset_spinboxes.items():
            config["offsets"][slot] = [x_spin.value(), y_spin.value()]

        with open(self.config_path, "w") as f:
            json.dump(config, f, indent=4)

        print(f"Saved config to {self.config_path}")

    def on_close(self):
        self.hide()
        self.closed.emit()

    def position_near_avatar(self, avatar_x, avatar_y, avatar_w):
        """Position the menu to the left of the avatar window"""
        x = avatar_x - self.width() - 10
        y = avatar_y
        # make sure it doesn't go off screen left edge
        if x < 0:
            x = avatar_x + avatar_w + 10
        self.move(x, y)
