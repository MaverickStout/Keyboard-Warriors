import time
import threading
from pynput import keyboard
from pynput.keyboard import Key

class KeyWatcher: 
    def __init__(self):
        self.speed = 0.0
        self.last_keypress = 0.0
        self.last_enter = 0.0
        self.last_backspace = 0.0

        # start listener in background thread
        self.thread = threading.Thread(target=self._start_listener, daemon=True)
        self.thread.start()

    def _start_listener(self):
        with keyboard.Listener(on_press=self.on_press) as listener:
            listener.join()

    def on_press(self, key):
        now = time.time()

        if key == Key.enter:
            self.last_enter = now
        elif key == Key.backspace:
            self.last_backspace = now
        self.last_keypress = now