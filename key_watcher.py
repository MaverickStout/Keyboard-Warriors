import time
import threading
import ctypes
from pynput import keyboard
from pynput.keyboard import Key


class KeyWatcher: 
    def __init__(self):
        # Instance Variables
        self.speed = 0.0
        self.last_keypress = 0.0
        self.last_enter = 0.0
        self.last_backspace = 0.0
        self.caps_lock_on = bool(ctypes.WinDLL("User32.dll").GetKeyState(0x14) & 1)
        self.mouse_follow_on = False
        self.quit = False
        self.options_open = False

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
        elif key == Key.caps_lock:
            self.caps_lock_on = not self.caps_lock_on
        elif key == Key.f8:
            self.mouse_follow_on = not self.mouse_follow_on
        elif key == Key.f9:
            self.options_open = not self.options_open
        elif key == Key.f10:
            self.quit = True
        self.last_keypress = now