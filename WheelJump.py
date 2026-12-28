import tkinter as tk
from tkinter import ttk
import threading
import time

from pynput import mouse
from pynput.keyboard import Controller, Key


class WheelJumpApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Wheel Jump")
        self.root.geometry("310x190")
        self.root.resizable(False, False)

        self.keyboard = Controller()
        self.lock = threading.Lock()
        self.enabled = False
        self.pending_presses = 0
        self.stop_event = threading.Event()

        ttk.Label(
            root, text="Wheel Jump", font=("Segoe UI", 16, "bold")
        ).pack(pady=(14, 5))

        self.status = tk.StringVar(value="Выключено")
        ttk.Label(root, textvariable=self.status).pack(pady=3)

        buttons = ttk.Frame(root)
        buttons.pack(pady=8)

        self.toggle_button = ttk.Button(
            buttons, text="Включить", command=self.toggle, width=13
        )
        self.toggle_button.pack(side="left", padx=5)

        ttk.Button(
            buttons, text="Выход", command=self.close, width=10
        ).pack(side="left", padx=5)

        self.queue_label = tk.StringVar(value="В очереди: 0 нажатий")
        ttk.Label(root, textvariable=self.queue_label).pack(pady=4)

        ttk.Label(
            root,
            text="5 пробелов на прокрутку · максимум 25 в секунду",
            font=("Segoe UI", 8)
        ).pack(pady=(3, 0))

        self.listener = mouse.Listener(on_scroll=self.on_scroll)
        self.listener.start()

        self.worker = threading.Thread(target=self.press_worker, daemon=True)
        self.worker.start()

        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self.update_ui()

    def toggle(self):
        with self.lock:
            self.enabled = not self.enabled
            if not self.enabled:
                self.pending_presses = 0
        self.status.set("Включено" if self.enabled else "Выключено")
        self.toggle_button.config(
            text="Выключить" if self.enabled else "Включить"
        )
        self.update_queue_label()

    def on_scroll(self, x, y, dx, dy):
        # Один полученный системный scroll-event добавляет пять нажатий.
        if dy == 0:
            return
        with self.lock:
            if self.enabled:
                # Счётчик объединяет все события; очередь не хранит отдельные объекты.
                self.pending_presses += 5

    def press_worker(self):
        while not self.stop_event.is_set():
            do_press = False
            with self.lock:
                if self.enabled and self.pending_presses > 0:
                    self.pending_presses -= 1
                    do_press = True

            if do_press:
                try:
                    self.keyboard.press(Key.space)
                    time.sleep(0.01)
                    self.keyboard.release(Key.space)
                except Exception:
                    try:
                        self.keyboard.release(Key.space)
                    except Exception:
                        pass

                # Не более 25 нажатий в секунду (интервал 40 мс).
                time.sleep(0.03)
            else:
                time.sleep(0.005)

    def update_queue_label(self):
        with self.lock:
            count = self.pending_presses
        self.queue_label.set(f"В очереди: {count} нажатий")

    def update_ui(self):
        self.update_queue_label()
        if not self.stop_event.is_set():
            self.root.after(100, self.update_ui)

    def close(self):
        self.stop_event.set()
        with self.lock:
            self.enabled = False
            self.pending_presses = 0
        try:
            self.listener.stop()
        except Exception:
            pass
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = WheelJumpApp(root)
    root.mainloop()
