import os
import json
import shutil
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QFileDialog, QSpinBox, QStackedWidget,
    QScrollArea, QFrame, QMessageBox, QSpinBox, QSlider
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# -------------------------------------------------------------------
# Animation slot definitions — name, description, required or optional
# -------------------------------------------------------------------
SLOTS = [
    {
        "key":         "idle",
        "label":       "Idle",
        "type":        "strip",
        "required":    True,
        "description": (
            "Plays when you are not typing. This is your character's resting pose. "
            "Should loop smoothly. Most idle strips are a single row of frames. "
            "Count frames left to right — that is your column count. Rows = 1."
        ),
    },
    {
        "key":         "walk",
        "label":       "Walk",
        "type":        "sheet",
        "required":    True,
        "description": (
            "Plays when you type slowly. A gentle walking or light movement animation. "
            "Count the columns across and rows down in your sprite sheet."
        ),
    },
    {
        "key":         "run",
        "label":       "Run",
        "type":        "sheet",
        "required":    True,
        "description": (
            "Plays when you type fast. A running or energetic movement animation. "
            "The faster you type, the faster this animation plays."
        ),
    },
    {
        "key":         "heal",
        "label":       "Idle Rest (Heal)",
        "type":        "sheet",
        "required":    False,
        "description": (
            "Plays automatically after ~30 seconds of no typing. "
            "A relaxed or healing animation — sitting down, meditating, stretching. "
            "Optional but recommended."
        ),
    },
    {
        "key":         "attack",
        "label":       "Attack (Combo)",
        "type":        "sheet",
        "required":    False,
        "description": (
            "Plays when you type fast enough consecutively to build a combo. "
            "A satisfying attack, sword swing, or power move. "
            "Plays once then returns to the speed state. Optional."
        ),
    },
    {
        "key":         "movement",
        "label":       "Movement (F8 Follow Mode)",
        "type":        "sheet",
        "required":    False,
        "description": (
            "Plays while F8 mouse-follow mode is active. The character is being "
            "dragged around the screen. A hurt, tumbling, or carried animation works well. "
            "The animation pauses halfway and resumes when F8 is released. Optional."
        ),
    },
    {
        "key":         "after_movement",
        "label":       "After Movement Recovery",
        "type":        "sheet",
        "required":    False,
        "description": (
            "Plays once after F8 follow mode ends, before returning to idle. "
            "A recovery, landing, or healing animation. Optional — "
            "if skipped the heal animation is used instead."
        ),
    },
    {
        "key":         "caps_lock",
        "label":       "Caps Lock Animation",
        "type":        "sheet",
        "required":    False,
        "description": (
            "Plays when Caps Lock is toggled on. The animation pauses halfway "
            "while Caps Lock is held, then completes when toggled off. "
            "A crouch, power-up, or guard pose works well. Optional."
        ),
    },
    {
        "key":         "backspace",
        "label":       "Backspace Animation",
        "type":        "sheet",
        "required":    False,
        "description": (
            "Plays when Backspace is pressed (max once every 3 seconds). "
            "A dodge, stumble, or flinch animation — reacting to a mistake. Optional."
        ),
    },
    {
        "key":         "enter",
        "label":       "Enter Key Animation",
        "type":        "sheet",
        "required":    False,
        "description": (
            "Plays when Enter is pressed. A jump, celebration, or punctuation move. "
            "Great for marking the end of a line or thought. Optional."
        ),
    },
]


class SlotPage(QWidget):
    """One page of the wizard — configures a single animation slot."""

    def __init__(self, slot_def, parent=None):
        super().__init__(parent)
        self.slot_def = slot_def
        self.file_path = None

        layout = QVBoxLayout()
        layout.setSpacing(12)
        self.setLayout(layout)

        # --- Slot title ---
        required_tag = " *" if slot_def["required"] else " (optional)"
        title = QLabel(slot_def["label"] + required_tag)
        title.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        layout.addWidget(title)

        # --- Type badge ---
        type_label = QLabel(f"Sheet type: {'Single-row strip' if slot_def['type'] == 'strip' else 'Grid sheet'}")
        type_label.setStyleSheet("color: #888; font-size: 11px;")
        layout.addWidget(type_label)

        # --- Description ---
        desc = QLabel(slot_def["description"])
        desc.setWordWrap(True)
        desc.setStyleSheet(
            "background: #f0f4f8; border-radius: 6px; padding: 10px; "
            "color: #333; font-size: 12px; line-height: 1.5;"
        )
        layout.addWidget(desc)

        # --- How to count cols/rows hint ---
        hint = QLabel(
            "💡 How to count: Open your sprite sheet in any image editor.\n"
            "Count frames left→right = Columns.  Count rows top→bottom = Rows."
        )
        hint.setWordWrap(True)
        hint.setStyleSheet("color: #555; font-size: 11px; font-style: italic;")
        layout.addWidget(hint)

        # --- File picker ---
        file_row = QHBoxLayout()
        self.file_label = QLabel("No file selected")
        self.file_label.setStyleSheet(
            "border: 1px dashed #aaa; border-radius: 4px; padding: 6px; color: #666;"
        )
        pick_btn = QPushButton("Browse…")
        pick_btn.setFixedWidth(80)
        pick_btn.clicked.connect(self.pick_file)
        file_row.addWidget(self.file_label, stretch=1)
        file_row.addWidget(pick_btn)
        layout.addLayout(file_row)

        # --- Cols / Rows ---
        grid_row = QHBoxLayout()

        cols_label = QLabel("Columns:")
        self.cols_spin = QSpinBox()
        self.cols_spin.setRange(1, 64)
        self.cols_spin.setValue(4)

        rows_label = QLabel("Rows:")
        self.rows_spin = QSpinBox()
        self.rows_spin.setRange(1, 64)
        self.rows_spin.setValue(1 if slot_def["type"] == "strip" else 4)

        grid_row.addWidget(cols_label)
        grid_row.addWidget(self.cols_spin)
        grid_row.addSpacing(20)
        grid_row.addWidget(rows_label)
        grid_row.addWidget(self.rows_spin)
        grid_row.addStretch()
        layout.addLayout(grid_row)

        layout.addStretch()

    def pick_file(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select Sprite Sheet", "", "Images (*.png *.jpg *.bmp)"
        )
        if path:
            self.file_path = path
            self.file_label.setText(os.path.basename(path))
            self.file_label.setStyleSheet(
                "border: 1px solid #4caf50; border-radius: 4px; "
                "padding: 6px; color: #2e7d32;"
            )

    def get_data(self):
        """Returns dict of this slot's config data, or None if skipped."""
        if not self.file_path:
            return None
        return {
            "file":  os.path.basename(self.file_path),
            "cols":  self.cols_spin.value(),
            "rows":  self.rows_spin.value(),
            "type":  self.slot_def["type"],
            "_src":  self.file_path,   # full source path for copying
        }


class CharacterWizard(QWidget):
    """Multi-step wizard for creating a new character."""

    character_created = pyqtSignal(str)   # emits the new character's folder path

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("New Character Wizard")
        self.setFixedSize(560, 540)
        self.setWindowFlags(
            Qt.WindowType.Window |
            Qt.WindowType.WindowCloseButtonHint
        )

        self.slot_pages = []
        self._build_ui()

    # ------------------------------------------------------------------
    def _build_ui(self):
        root = QVBoxLayout()
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        self.setLayout(root)

        # --- Header bar ---
        header = QFrame()
        header.setFixedHeight(56)
        header.setStyleSheet("background: #1a1a2e;")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(20, 0, 20, 0)

        self.step_label = QLabel("Step 1 of 12")
        self.step_label.setStyleSheet("color: #7ec8e3; font-size: 12px;")

        self.title_label = QLabel("New Character")
        self.title_label.setStyleSheet(
            "color: white; font-size: 16px; font-weight: bold;"
        )

        header_layout.addWidget(self.title_label)
        header_layout.addStretch()
        header_layout.addWidget(self.step_label)
        root.addWidget(header)

        # --- Stacked pages ---
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("background: white;")

        self.stack = QStackedWidget()
        scroll.setWidget(self.stack)
        root.addWidget(scroll, stretch=1)

        # Page 0 — name + scale
        self.stack.addWidget(self._make_name_page())

        # Pages 1-10 — one per slot
        for slot_def in SLOTS:
            page = SlotPage(slot_def)
            self.slot_pages.append(page)
            self.stack.addWidget(page)

        # Page 11 — review
        self.stack.addWidget(self._make_review_page())

        # --- Navigation buttons ---
        nav = QFrame()
        nav.setStyleSheet("background: #f5f5f5; border-top: 1px solid #ddd;")
        nav_layout = QHBoxLayout(nav)
        nav_layout.setContentsMargins(16, 10, 16, 10)

        self.back_btn = QPushButton("← Back")
        self.back_btn.setFixedWidth(90)
        self.back_btn.clicked.connect(self.go_back)
        self.back_btn.setEnabled(False)

        self.skip_btn = QPushButton("Skip")
        self.skip_btn.setFixedWidth(70)
        self.skip_btn.clicked.connect(self.go_next)

        self.next_btn = QPushButton("Next →")
        self.next_btn.setFixedWidth(90)
        self.next_btn.setDefault(True)
        self.next_btn.clicked.connect(self.go_next)

        self.finish_btn = QPushButton("✓ Create Character")
        self.finish_btn.setFixedWidth(160)
        self.finish_btn.setStyleSheet(
            "background: #2e7d32; color: white; font-weight: bold; "
            "border-radius: 4px; padding: 6px;"
        )
        self.finish_btn.clicked.connect(self.finish)
        self.finish_btn.hide()

        nav_layout.addWidget(self.back_btn)
        nav_layout.addStretch()
        nav_layout.addWidget(self.skip_btn)
        nav_layout.addWidget(self.next_btn)
        nav_layout.addWidget(self.finish_btn)

        root.addWidget(nav)
        self._update_nav()

    # ------------------------------------------------------------------
    def _make_name_page(self):
        page = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)
        page.setLayout(layout)

        title = QLabel("Let's set up your character")
        title.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        layout.addWidget(title)

        desc = QLabel(
            "Give your character a name and choose a default scale. "
            "Scale controls how large the sprites appear on screen — "
            "you can always change this later in the Options menu (F9)."
        )
        desc.setWordWrap(True)
        desc.setStyleSheet("color: #555; font-size: 12px;")
        layout.addWidget(desc)

        # Name input
        name_row = QHBoxLayout()
        name_lbl = QLabel("Character Name:")
        name_lbl.setFixedWidth(130)
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("e.g. Samurai, Knight, Zero…")
        name_row.addWidget(name_lbl)
        name_row.addWidget(self.name_input)
        layout.addLayout(name_row)

        # Scale
        scale_row = QHBoxLayout()
        scale_lbl = QLabel("Default Scale:")
        scale_lbl.setFixedWidth(130)
        self.scale_spin = QSpinBox()
        self.scale_spin.setRange(1, 6)
        self.scale_spin.setValue(3)
        scale_hint = QLabel("(1 = original size, 3 = recommended for small sprites)")
        scale_hint.setStyleSheet("color: #888; font-size: 11px;")
        scale_row.addWidget(scale_lbl)
        scale_row.addWidget(self.scale_spin)
        scale_row.addSpacing(10)
        scale_row.addWidget(scale_hint)
        layout.addLayout(scale_row)

        layout.addStretch()
        return page

    # ------------------------------------------------------------------
    def _make_review_page(self):
        page = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(12)
        page.setLayout(layout)

        title = QLabel("Review & Create")
        title.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        layout.addWidget(title)

        self.review_label = QLabel("")
        self.review_label.setWordWrap(True)
        self.review_label.setStyleSheet(
            "background: #f0f4f8; border-radius: 6px; padding: 12px; "
            "font-size: 12px; color: #333;"
        )
        layout.addWidget(self.review_label)

        note = QLabel(
            "All sprite files will be copied into the new character folder automatically. "
            "Offsets default to (0, 0) — use the Options menu (F9) after launch to fine-tune them."
        )
        note.setWordWrap(True)
        note.setStyleSheet("color: #777; font-size: 11px; font-style: italic;")
        layout.addWidget(note)

        layout.addStretch()
        return page

    # ------------------------------------------------------------------
    def _update_nav(self):
        idx = self.stack.currentIndex()
        total = self.stack.count()

        self.step_label.setText(f"Step {idx + 1} of {total}")

        # Back
        self.back_btn.setEnabled(idx > 0)

        # On slot pages, show Skip for optional slots
        on_slot_page = 1 <= idx <= len(SLOTS)
        if on_slot_page:
            slot_def = SLOTS[idx - 1]
            self.skip_btn.setVisible(not slot_def["required"])
        else:
            self.skip_btn.setVisible(False)

        # Last page shows Finish, not Next
        is_last = idx == total - 1
        self.next_btn.setVisible(not is_last)
        self.finish_btn.setVisible(is_last)

        if is_last:
            self._populate_review()

        # Title
        if idx == 0:
            self.title_label.setText("New Character")
        elif on_slot_page:
            self.title_label.setText(SLOTS[idx - 1]["label"])
        else:
            self.title_label.setText("Review")

    # ------------------------------------------------------------------
    def _populate_review(self):
        name = self.name_input.text().strip() or "(unnamed)"
        scale = self.scale_spin.value()
        lines = [f"<b>Name:</b> {name}", f"<b>Scale:</b> {scale}x", ""]

        for i, slot_def in enumerate(SLOTS):
            data = self.slot_pages[i].get_data()
            status = f"✓ {data['file']}  ({data['cols']}×{data['rows']})" if data else "— skipped"
            req = " *" if slot_def["required"] else ""
            lines.append(f"<b>{slot_def['label']}{req}:</b> {status}")

        self.review_label.setText("<br>".join(lines))

    # ------------------------------------------------------------------
    def go_next(self):
        # Validate required slots before moving on
        idx = self.stack.currentIndex()
        if 1 <= idx <= len(SLOTS):
            slot_def = SLOTS[idx - 1]
            page = self.slot_pages[idx - 1]
            if slot_def["required"] and not page.file_path:
                QMessageBox.warning(
                    self, "Required",
                    f"'{slot_def['label']}' is required. Please select a sprite sheet."
                )
                return

        self.stack.setCurrentIndex(idx + 1)
        self._update_nav()

    def go_back(self):
        self.stack.setCurrentIndex(self.stack.currentIndex() - 1)
        self._update_nav()

    # ------------------------------------------------------------------
    def finish(self):
        name = self.name_input.text().strip()
        if not name:
            QMessageBox.warning(self, "Missing Name", "Please enter a character name.")
            self.stack.setCurrentIndex(0)
            self._update_nav()
            return

        # Check required slots
        for i, slot_def in enumerate(SLOTS):
            if slot_def["required"] and not self.slot_pages[i].file_path:
                QMessageBox.warning(
                    self, "Missing Required Slot",
                    f"'{slot_def['label']}' is required. Please go back and add it."
                )
                return

        # Build folder name from character name (lowercase, underscores)
        folder_name = name.lower().replace(" ", "_")
        char_path = os.path.join(BASE_DIR, "characters", folder_name)
        sprites_path = os.path.join(char_path, "sprites")

        # Create folders
        os.makedirs(sprites_path, exist_ok=True)

        # Build config
        config = {
            "name": name,
            "scale": self.scale_spin.value(),
            "sprites": {},
            "offsets": {}
        }

        for i, slot_def in enumerate(SLOTS):
            data = self.slot_pages[i].get_data()
            if data:
                # Copy sprite file into character sprites folder
                src = data["_src"]
                dst = os.path.join(sprites_path, data["file"])
                if os.path.abspath(src) != os.path.abspath(dst):
                    shutil.copy2(src, dst)

                config["sprites"][slot_def["key"]] = {
                    "file": data["file"],
                    "cols": data["cols"],
                    "rows": data["rows"],
                    "type": slot_def["type"],
                }
                config["offsets"][slot_def["key"]] = [0, 0]

        # Write config.json
        config_path = os.path.join(char_path, "config.json")
        with open(config_path, "w") as f:
            json.dump(config, f, indent=4)

        QMessageBox.information(
            self, "Character Created!",
            f"'{name}' has been created and is ready to use.\n\n"
            f"Tip: Use F9 in-game to open Options and tune offsets for each animation."
        )

        self.character_created.emit(char_path)
        self.close()
