# ============================================================
# CHANGES TO launcher.py to wire in the character wizard
# ============================================================

# 1. ADD to imports at top:
from character_wizard import CharacterWizard

# 2. ADD instance variable in __init__ before init_ui():
self.wizard = None

# 3. ADD a new method to Launcher class:
def open_wizard(self):
    self.wizard = CharacterWizard()
    self.wizard.character_created.connect(self.on_character_created)
    self.wizard.show()

def on_character_created(self, char_path):
    """Called when wizard finishes — reload character list and rebuild grid"""
    # clear existing preview timers
    for timer in self.preview_timers:
        timer.stop()
    self.preview_timers.clear()
    self.preview_frames.clear()
    self.preview_labels.clear()
    self.preview_indices.clear()

    # rescan and rebuild
    self.characters = self.scan_characters()

    # clear old grid layout
    old_layout = self.layout()
    while old_layout.count():
        item = old_layout.takeAt(0)
        if item.widget():
            item.widget().deleteLater()

    self.init_ui()

# 4. In init_ui(), ADD an "Add Character" button below the grid:
#    (add this at the end of init_ui, after the for loop)

add_btn = QPushButton("+ Add New Character")
add_btn.setStyleSheet(
    "background: #1a1a2e; color: white; font-weight: bold; "
    "border-radius: 4px; padding: 8px; font-size: 13px;"
)
add_btn.clicked.connect(self.open_wizard)
layout.addWidget(add_btn, 2, 0, 1, 2)  # spans both columns, row 2

# 5. ADD QPushButton to imports at top of launcher.py:
from PyQt6.QtWidgets import QApplication, QWidget, QGridLayout, QLabel, QVBoxLayout, QPushButton
