from kivy.config import Config
Config.set('kivy', 'keyboard_mode', 'multi')
Config.set('kivy', 'keyboard_type', 'virtual')

import os
import json
import random
import math
import threading

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.widget import Widget
from kivy.uix.scrollview import ScrollView
from kivy.uix.slider import Slider
from kivy.uix.image import AsyncImage
from kivy.uix.popup import Popup
from kivy.uix.screenmanager import ScreenManager, Screen, SlideTransition
from kivy.uix.gridlayout import GridLayout
from kivy.uix.behaviors import ButtonBehavior
from kivy.graphics import Color, Line, Triangle, Rectangle, RoundedRectangle
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.utils import get_color_from_hex
from kivy.animation import Animation
from kivy.core.audio import SoundLoader

try:
    import requests
except ImportError:
    requests = None

try:
    from plyer import vibrator
except Exception:
    vibrator = None

MAX_ITEMS = 100

THEMES = {
    "dark": {
        "BG": (0.07, 0.07, 0.10, 1),
        "CARD": (0.12, 0.13, 0.18, 1),
        "CARD_LIGHT": (0.16, 0.17, 0.24, 1),
        "TEXT": (0.95, 0.95, 1.0, 1),
        "TEXT_DIM": (0.6, 0.62, 0.7, 1),
    },
    "light": {
        "BG": (0.95, 0.95, 0.98, 1),
        "CARD": (0.85, 0.85, 0.92, 1),
        "CARD_LIGHT": (0.78, 0.78, 0.88, 1),
        "TEXT": (0.1, 0.1, 0.15, 1),
        "TEXT_DIM": (0.4, 0.4, 0.5, 1),
    },
}

ACCENT = (0.55, 0.45, 1.0, 1)
ACCENT2 = (0.25, 0.65, 0.95, 1)
GREEN = (0.25, 0.75, 0.45, 1)
RED = (0.85, 0.3, 0.3, 1)
GOLD = (1.0, 0.85, 0.35, 1)


def get_clipboard_text():
    try:
        import pyperclip
        return pyperclip.paste() or ""
    except Exception:
        pass
    try:
        import tkinter as tk
        r = tk.Tk(); r.withdraw()
        text = r.clipboard_get(); r.destroy()
        return text or ""
    except Exception:
        pass
    try:
        from kivy.core.clipboard import Clipboard
        return Clipboard.get("text") or ""
    except Exception:
        return ""


def set_clipboard_text(text):
    try:
        import pyperclip
        pyperclip.copy(text)
        return True
    except Exception:
        pass
    try:
        from kivy.core.clipboard import Clipboard
        Clipboard.put(text, "text")
        return True
    except Exception:
        return False


def data_path(filename="wheels.json"):
    try:
        from android.storage import app_storage_path  # noqa
        base = app_storage_path()
    except Exception:
        base = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, filename)


def load_state():
    p = data_path()
    if os.path.exists(p):
        try:
            with open(p, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict) and "wheels" in data:
                    return data
        except Exception:
            pass
    return {"wheels": [{"name": "Аниме", "items": []}], "theme": "dark", "sound": True}


def save_state(state):
    with open(data_path(), "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)


PALETTE = [
    "#FF5252", "#FF4081", "#E040FB", "#7C4DFF", "#536DFE",
    "#448AFF", "#40C4FF", "#18FFFF", "#64FFDA", "#69F0AE",
    "#B2FF59", "#EEFF41", "#FFFF00", "#FFD740", "#FFAB40",
    "#FF6E40",
]


class RoundButton(Button):
    def __init__(self, bg_color=ACCENT, radius=dp(10), **kwargs):
        super().__init__(background_normal="", background_down="",
                         background_color=(0, 0, 0, 0), **kwargs)
        self._radius = radius
        with self.canvas.before:
            self._bg = Color(*bg_color)
            self._rect = RoundedRectangle(pos=self.pos, size=self.size,
                                          radius=[self._radius])
        self.bind(pos=self._upd, size=self._upd)

    def _upd(self, *args):
        self._rect.pos = self.pos
        self._rect.size = self.size
        self._rect.radius = [self._radius]

    def set_bg(self, color):
        self._bg.rgba = color


class IconButton(Button):
    def __init__(self, icon="back", bg_color=(0.16, 0.17, 0.24, 1), **kwargs):
        super().__init__(background_normal="", background_down="",
                         background_color=(0, 0, 0, 0), text="", **kwargs)
        self.icon = icon
        self._bg_color = bg_color

        with self.canvas.before:
            self._bg = Color(*bg_color)
            self._bg_rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(12)])
        with self.canvas.after:
            self._stroke = Color(0.95, 0.95, 1, 1)
            self._line1 = Line(points=[], width=dp(2.4))
            self._line2 = Line(points=[], width=dp(2.4))
            self._line3 = Line(points=[], width=dp(2.4))

        self.bind(pos=self._redraw, size=self._redraw)
        self._redraw()

    def _redraw(self, *args):
        x, y, w, h = self.pos[0], self.pos[1], self.width, self.height
        self._bg_rect.pos = (x, y)
        self._bg_rect.size = (w, h)
        self._bg_rect.radius = [dp(12)]
        cx, cy = x + w / 2, y + h / 2

        if self.icon == "back":
            ax = x + w * 0.30
            ay = cy
            length = w * 0.38
            self._line1.points = [ax, ay, ax + length, ay]
            self._line2.points = [ax, ay, ax + w * 0.16, ay + h * 0.16]
            self._line3.points = [ax, ay, ax + w * 0.16, ay - h * 0.16]
        else:
            start_x = x + w * 0.22
            start_y = y + h * 0.30
            end_x = x + w * 0.78
            end_y = y + h * 0.70
            self._line1.points = [start_x, start_y, end_x, end_y]
            tip_x, tip_y = end_x, end_y
            self._line2.points = [tip_x, tip_y, tip_x - w * 0.16, tip_y - h * 0.02]
            self._line3.points = [tip_x, tip_y, tip_x - w * 0.02, tip_y - h * 0.16]


class WheelTile(ButtonBehavior, BoxLayout):
    def __init__(self, name, count, bg_color, on_long_press=None, **kwargs):
        super().__init__(orientation="vertical", size_hint_y=None,
                         height=dp(110), padding=dp(8), **kwargs)
        self.on_long_press = on_long_press
        self._long_press_event = None
        self._is_long_pressed = False

        with self.canvas.before:
            self._bg_color = Color(*bg_color)
            self._rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(12)])
        self.bind(pos=self._upd, size=self._upd)

        self.add_widget(Label(
            text=name, font_size="16sp", bold=True, color=(0.95, 0.95, 1, 1),
            text_size=(dp(140), dp(50)), halign="center", valign="middle", shorten=True
        ))
        self.add_widget(Label(
            text=f"{count} вариантов", font_size="12sp", color=(0.9, 0.9, 0.9, 0.8)
        ))

    def _upd(self, *args):
        self._rect.pos = self.pos
        self._rect.size = self.size

    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos):
            self._is_long_pressed = False
            self._long_press_event = Clock.schedule_once(self._trigger_long_press, 0.6)
            return super().on_touch_down(touch)
        return super().on_touch_down(touch)

    def on_touch_up(self, touch):
        if self._long_press_event:
            self._long_press_event.cancel()
            self._long_press_event = None
        return super().on_touch_up(touch)

    def _trigger_long_press(self, dt):
        self._is_long_pressed = True
        if self.on_long_press:
            self.on_long_press()


class CheckBoxWidget(BoxLayout):
    def __init__(self, text="", on_toggle=None, checked=False, **kwargs):
        super().__init__(orientation="horizontal", size_hint_y=None,
                         height=dp(36), spacing=dp(10), **kwargs)
        self.checked = checked
        self.on_toggle = on_toggle
        self._box_size = dp(26)

        self.box = Widget(size_hint=(None, None), size=(self._box_size, self._box_size))
        with self.box.canvas:
            self._bg_color = Color(0.18, 0.19, 0.25, 1)
            self._bg_rect = RoundedRectangle(pos=self.box.pos, size=self.box.size, radius=[dp(6)])
            self._border = Color(0.45, 0.47, 0.6, 1)
            self._border_rect = Line(rectangle=(self.box.x, self.box.y, self.box.width, self.box.height), width=dp(1.2))
            self._check_color = Color(1, 1, 1, 0)
            self._check1 = Line(points=[], width=dp(2.4))
            self._check2 = Line(points=[], width=dp(2.4))
        self.box.bind(pos=self._update_box, size=self._update_box)
        self._update_box()

        self.label = Label(text=text, font_size="14sp", halign="left", valign="middle", color=(0.95, 0.95, 1, 1))
        self.label.bind(size=lambda *_: setattr(self.label, "text_size", (self.label.width, None)))
        self.label.text_size = (self.label.width, None)

        self.add_widget(self.box)
        self.add_widget(self.label)
        self._apply_visual()

    def _update_box(self, *args):
        b = self.box
        self._bg_rect.pos = b.pos
        self._bg_rect.size = b.size
        self._bg_rect.radius = [dp(6)]
        self._border_rect.rectangle = (b.x, b.y, b.width, b.height)
        x, y, w, h = b.x, b.y, b.width, b.height
        self._check1.points = [x + w * 0.2, y + h * 0.5, x + w * 0.42, y + h * 0.25]
        self._check2.points = [x + w * 0.42, y + h * 0.25, x + w * 0.8, y + h * 0.75]

    def _apply_visual(self):
        if self.checked:
            self._bg_color.rgba = GREEN
            self._check_color.rgba = (1, 1, 1, 1)
            self._border.rgba = GREEN
        else:
            self._bg_color.rgba = (0.18, 0.19, 0.25, 1)
            self._check_color.rgba = (1, 1, 1, 0)
            self._border.rgba = (0.45, 0.47, 0.6, 1)

    def toggle(self):
        self.checked = not self.checked
        self._apply_visual()
        if self.on_toggle:
            self.on_toggle(self.checked)

    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos):
            touch.grab(self)
            return True
        return super().on_touch_down(touch)

    def on_touch_up(self, touch):
        if touch.grab_current is self:
            touch.ungrab(self)
            if self.collide_point(*touch.pos):
                self.toggle()
            return True
        return super().on_touch_up(touch)


class PullSlider(Slider):
    def __init__(self, on_release_cb=None, **kwargs):
        super().__init__(orientation="vertical", **kwargs)
        self.on_release_cb = on_release_cb
        self._dragging = False

    def on_touch_down(self, touch):
        if self.disabled:
            return False
        if self.collide_point(*touch.pos):
            self._dragging = True
            touch.grab(self)
            self._set_from_touch(touch)
            return True
        return super().on_touch_down(touch)

    def on_touch_move(self, touch):
        if self._dragging and touch.grab_current is self:
            self._set_from_touch(touch)
            return True
        return super().on_touch_move(touch)

    def on_touch_up(self, touch):
        if self._dragging and touch.grab_current is self:
            self._dragging = False
            touch.ungrab(self)
            if self.on_release_cb:
                self.on_release_cb(self.value)
            return True
        return super().on_touch_up(touch)

    def _set_from_touch(self, touch):
        if self.height <= 0:
            return
        rel = (touch.y - self.y) / self.height
        rel = max(0.0, min(1.0, rel))
        self.value = self.min + rel * (self.max - self.min)


class Wheel(Widget):
    angle = 0.0

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.items = []
        self.bind(pos=self.redraw, size=self.redraw)

    def set_items(self, items):
        self.items = items
        self.redraw()

    def redraw(self, *args):
        self.canvas.clear()
        if not self.items:
            return

        cx, cy = self.center
        radius = min(self.width, self.height) / 2 - dp(26)
        n = len(self.items)
        step = 360.0 / n
        start = self.angle

        with self.canvas:
            for i in range(n):
                a0 = math.radians(start + i * step)
                a1 = math.radians(start + (i + 1) * step)
                Color(*get_color_from_hex(PALETTE[i % len(PALETTE)]))
                x0 = cx + radius * math.cos(a0)
                y0 = cy + radius * math.sin(a0)
                x1 = cx + radius * math.cos(a1)
                y1 = cy + radius * math.sin(a1)
                Triangle(points=[cx, cy, x0, y0, x1, y1])

            Color(0.9, 0.9, 1.0, 0.9)
            Line(circle=(cx, cy, radius), width=dp(2.5))
            Color(0.9, 0.9, 1.0, 0.9)
            Line(circle=(cx, cy, dp(18)), width=dp(2))

            tip_y = cy + radius - dp(2)
            base_y = tip_y + dp(36)
            half_w = dp(17)
            Color(1, 0.25, 0.3, 1)
            Triangle(points=[cx, tip_y, cx - half_w, base_y, cx + half_w, base_y])
            Color(1, 1, 1, 0.9)
            Line(points=[cx - half_w, base_y, cx, tip_y, cx + half_w, base_y, cx - half_w, base_y], width=dp(1.5))

        self.clear_widgets()
        if n <= 20:
            for i, item in enumerate(self.items):
                a = math.radians(start + (i + 0.5) * step)
                tx = cx + radius * 0.62 * math.cos(a)
                ty = cy + radius * 0.62 * math.sin(a)
                name_only = item.split("|")[0]
                lbl = Label(
                    text=name_only[:18] + ("…" if len(name_only) > 18 else ""),
                    font_size="12sp", color=(0.08, 0.08, 0.12, 1),
                    size_hint=(None, None), size=(dp(120), dp(24)),
                    pos=(tx - dp(60), ty - dp(12)),
                    halign="center", valign="middle", bold=True,
                )
                self.add_widget(lbl)

    def spin_to(self, target_index, duration=3.0, turns=4, on_finish=None):
        n = len(self.items)
        if n == 0:
            return
        step = 360.0 / n
        desired = 90 - (target_index + 0.5) * step
        current = self.angle % 360
        delta = (desired - current) % 360 + 360 * turns
        final = self.angle + delta

        start_angle = self.angle
        t0 = Clock.get_time()

        def tick(dt):
            elapsed = Clock.get_time() - t0
            p = min(elapsed / duration, 1.0)
            e = 1 - (1 - p) ** 3
            self.angle = start_angle + (final - start_angle) * e
            self.redraw()
            if p >= 1 and on_finish:
                on_finish()
            return p < 1

        Clock.schedule_interval(tick, 1 / 60)


class MainScreen(Screen):
    def __init__(self, app, **kwargs):
        super().__init__(**kwargs)
        self.app = app
        self._update_event = None
        self.remove_after_spin = False
        self._spinning = False
        self._sound = None

        root = BoxLayout(orientation="vertical", padding=dp(8), spacing=dp(5))

        nav_row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        menu_btn = IconButton(icon="back", size_hint=(None, 1), width=dp(44))
        menu_btn.bind(on_release=self.go_to_menu)
        nav_row.add_widget(menu_btn)

        self.wheel_name_label = Label(text="", font_size="18sp", bold=True,
                                      color=(0.95, 0.95, 1, 1),
                                      halign="center", valign="middle")
        self.wheel_name_label.bind(size=lambda *_: setattr(self.wheel_name_label, "text_size", (self.wheel_name_label.width, None)))
        nav_row.add_widget(self.wheel_name_label)

        share_btn = IconButton(icon="share", size_hint=(None, 1), width=dp(44))
        share_btn.bind(on_release=self.on_share)
        nav_row.add_widget(share_btn)
        root.add_widget(nav_row)

        # СПИСОК (только чтение — без всплывающей клавиатуры)
        input_wrap = BoxLayout(size_hint_y=None, height=dp(85))
        with input_wrap.canvas.before:
            Color(0.16, 0.17, 0.24, 1)
            self._input_bg = RoundedRectangle(pos=input_wrap.pos, size=input_wrap.size, radius=[dp(12)])
        input_wrap.bind(pos=lambda w, *_: setattr(self._input_bg, "pos", w.pos),
                        size=lambda w, *_: setattr(self._input_bg, "size", w.size))
        input_scroll = ScrollView(bar_width=0, bar_color=(0, 0, 0, 0))
        self.input = TextInput(
            text="", hint_text="Нажми «Вставить» или «Изменить»",
            multiline=True, size_hint_y=None, font_size="14sp",
            background_color=(0, 0, 0, 0), foreground_color=(0.95, 0.95, 1, 1),
            cursor_color=ACCENT, hint_text_color=(0.6, 0.62, 0.7, 1),
            padding=[dp(12), dp(8)],
            readonly=True,
        )
        self.input.bind(minimum_height=self.input.setter("height"))
        self.input.bind(text=self.on_text_change)
        input_scroll.add_widget(self.input)
        input_wrap.add_widget(input_scroll)
        root.add_widget(input_wrap)

        # КНОПКИ
        btn_row1 = BoxLayout(size_hint_y=None, height=dp(38), spacing=dp(6))
        paste_btn = RoundButton(text="Вставить", font_size="12sp", bg_color=ACCENT2, color=(0.95, 0.95, 1, 1))
        paste_btn.bind(on_release=self.on_paste)
        edit_btn = RoundButton(text="Изменить", font_size="12sp", bg_color=ACCENT, color=(0.95, 0.95, 1, 1))
        edit_btn.bind(on_release=self.open_edit_popup)
        clear_btn = RoundButton(text="Очистить", font_size="12sp", bg_color=RED, color=(0.95, 0.95, 1, 1))
        clear_btn.bind(on_release=self.on_clear)
        btn_row1.add_widget(paste_btn); btn_row1.add_widget(edit_btn); btn_row1.add_widget(clear_btn)
        root.add_widget(btn_row1)

        btn_row2 = BoxLayout(size_hint_y=None, height=dp(38), spacing=dp(6))
        shuffle_btn = RoundButton(text="Перемешать", font_size="12sp", bg_color=ACCENT, color=(0.95, 0.95, 1, 1))
        shuffle_btn.bind(on_release=self.on_shuffle)
        save_btn = RoundButton(text="Сохранить", font_size="12sp", bg_color=GREEN, color=(0.95, 0.95, 1, 1))
        save_btn.bind(on_release=self.save_current_wheel)
        btn_row2.add_widget(shuffle_btn); btn_row2.add_widget(save_btn)
        root.add_widget(btn_row2)

        self.counter_label = Label(text="В списке: 0", font_size="12sp", color=(0.6, 0.62, 0.7, 1),
                                   size_hint_y=None, height=dp(16))
        root.add_widget(self.counter_label)

        self.dup_label = Label(text="", font_size="11sp", color=(1, 0.6, 0.3, 1),
                               size_hint_y=None, height=dp(16))
        root.add_widget(self.dup_label)

        result_wrap = BoxLayout(size_hint_y=None, height=dp(80))
        self.result = Label(
            text="Потяни ползунок", font_size="24sp", bold=True, color=GOLD,
            halign="center", valign="middle", text_size=(Window.width - dp(24), dp(75)),
            shorten=False, max_lines=3, line_height=1.1,
        )
        result_wrap.add_widget(self.result)
        root.add_widget(result_wrap)
        Window.bind(width=self._update_result_width)

        self.poster = AsyncImage(source="", size_hint_y=None, height=0,
                                 allow_stretch=True, keep_ratio=True, opacity=0)
        root.add_widget(self.poster)

        mid = BoxLayout(orientation="horizontal", spacing=dp(6),
                        size_hint=(1, 1), height=dp(280))
        self.wheel = Wheel(size_hint=(0.82, 1))
        mid.add_widget(self.wheel)

        slider_wrap = BoxLayout(orientation="vertical", size_hint=(0.18, 1), spacing=dp(4))
        self.power_label = Label(text="0%", font_size="18sp", bold=True, color=ACCENT,
                                 size_hint_y=None, height=dp(26), halign="center", valign="middle")
        slider_wrap.add_widget(self.power_label)

        self.slider = PullSlider(on_release_cb=self.on_pull_release, min=0, max=100, value=100,
                                 size_hint=(1, 1), cursor_size=(dp(34), dp(34)))
        self.slider.bind(value=self.on_slider_value)
        slider_wrap.add_widget(self.slider)
        mid.add_widget(slider_wrap)
        root.add_widget(mid)

        bottom = BoxLayout(size_hint_y=None, height=dp(36), padding=(dp(4), 0, 0, 0))
        self.checkbox = CheckBoxWidget(text="Удалять выпавшее", checked=False, on_toggle=self.on_checkbox_toggle)
        bottom.add_widget(self.checkbox)
        bottom.add_widget(Widget())
        root.add_widget(bottom)

        self.add_widget(root)
        self._load_sound()

    def _load_sound(self):
        p = data_path("tick.wav")
        if os.path.exists(p):
            try:
                self._sound = SoundLoader.load(p)
            except Exception:
                self._sound = None

    def go_to_menu(self, *_):
        self.manager.transition.direction = 'right'
        self.manager.current = 'menu'

    def refresh_ui(self):
        wheel_data = self.app.wheels[self.app.current_index]
        self.wheel_name_label.text = wheel_data["name"]
        self.input.unbind(text=self.on_text_change)
        self.input.text = "\n".join(wheel_data["items"])
        self.input.bind(text=self.on_text_change)
        self.wheel.set_items(wheel_data["items"] if wheel_data["items"] else ["Пусто"])
        self._set_result("Готово")
        self.poster.source = ""
        self.poster.opacity = 0
        self.poster.height = 0
        self._update_counter()

    def _update_counter(self):
        txt = self.input.text.strip()
        n = len(txt.splitlines()) if txt else 0
        self.counter_label.text = f"В списке: {n}"

    def _check_duplicates(self):
        raw = self.input.text
        items = [line.strip() for line in raw.splitlines() if line.strip()]
        names = [x.split("|")[0] for x in items]
        seen, dups = set(), set()
        for n in names:
            if n in seen:
                dups.add(n)
            seen.add(n)
        if dups:
            self.dup_label.text = f"Дубли: {', '.join(list(dups)[:3])}" + ("..." if len(dups) > 3 else "")
        else:
            self.dup_label.text = ""

    def save_current_wheel(self, *_):
        raw = self.input.text
        items = [line.strip() for line in raw.splitlines() if line.strip()]
        self.app.wheels[self.app.current_index]["items"] = items[:MAX_ITEMS]
        save_state(self.app.state)
        self._set_result("Сохранено")
        self._check_duplicates()

    def on_paste(self, *_):
        text = get_clipboard_text()
        if not text:
            self._set_result("Буфер пуст")
            return
        current = self.input.text.strip()
        new_text = (current + "\n" + text) if current else text
        # временно разрешаем изменение, чтобы записать текст
        self.input.readonly = False
        self.input.text = new_text
        self.input.readonly = True
        self._set_result("Вставлено")

    def on_clear(self, *_):
        self.input.readonly = False
        self.input.text = ""
        self.input.readonly = True
        self._set_result("Очищено")

    def on_shuffle(self, *_):
        raw = self.input.text
        items = [line.strip() for line in raw.splitlines() if line.strip()]
        random.shuffle(items)
        self.input.readonly = False
        self.input.text = "\n".join(items)
        self.input.readonly = True
        self._set_result("Перемешано")

    def on_share(self, *_):
        ok = set_clipboard_text(self.input.text)
        self._set_result("Скопировано в буфер" if ok else "Не удалось скопировать")

    # === ОКНО РЕДАКТИРОВАНИЯ СПИСКА ===
    def open_edit_popup(self, *_):
        current_items = [line.strip() for line in self.input.text.splitlines() if line.strip()]

        content = BoxLayout(orientation="vertical", spacing=dp(8), padding=dp(8))

        scroll = ScrollView()
        list_box = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(5))
        list_box.bind(minimum_height=list_box.setter("height"))

        rows = []  # список (row_layout, textinput)

        def make_row(text=""):
            row = BoxLayout(size_hint_y=None, height=dp(38), spacing=dp(6))
            ti = TextInput(text=text, multiline=False, font_size="14sp",
                           size_hint_y=None, height=dp(38),
                           background_color=(0.16, 0.17, 0.24, 1),
                           foreground_color=(0.95, 0.95, 1, 1))
            del_btn = Button(text="✕", font_size="14sp", size_hint=(None, 1), width=dp(38),
                             background_normal="", background_color=(0.85, 0.3, 0.3, 1),
                             color=(1, 1, 1, 1))
            row.add_widget(ti)
            row.add_widget(del_btn)
            list_box.add_widget(row)
            rows.append((row, ti))

            def do_del(*_):
                if row in list_box.children:
                    list_box.remove_widget(row)
                if (row, ti) in rows:
                    rows.remove((row, ti))

            del_btn.bind(on_release=do_del)

        for it in current_items:
            make_row(it)
        if not rows:
            make_row("")

        scroll.add_widget(list_box)
        content.add_widget(scroll)

        # кнопки внизу окна
        bottom = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(6))
        add_btn = Button(text="+ Добавить", background_normal="", background_color=ACCENT2,
                         color=(0.95, 0.95, 1, 1))
        save_btn = Button(text="Сохранить", background_normal="", background_color=GREEN,
                          color=(0.95, 0.95, 1, 1))
        cancel_btn = Button(text="Отмена", background_normal="", background_color=RED,
                            color=(0.95, 0.95, 1, 1))
        bottom.add_widget(add_btn)
        bottom.add_widget(save_btn)
        bottom.add_widget(cancel_btn)
        content.add_widget(bottom)

        popup = Popup(title="Редактировать список", content=content,
                      size_hint=(0.95, 0.85))

        def do_add(*_):
            if len(rows) >= MAX_ITEMS:
                return
            make_row("")

        def do_save(*_):
            new_items = []
            for _, ti in rows:
                v = ti.text.strip()
                if v:
                    new_items.append(v)
            new_items = new_items[:MAX_ITEMS]
            self.input.readonly = False
            self.input.text = "\n".join(new_items)
            self.input.readonly = True
            self.app.wheels[self.app.current_index]["items"] = new_items
            save_state(self.app.state)
            self.wheel.set_items(new_items if new_items else ["Пусто"])
            self._update_counter()
            self._check_duplicates()
            self._set_result("Сохранено")
            popup.dismiss()

        add_btn.bind(on_release=do_add)
        save_btn.bind(on_release=do_save)
        cancel_btn.bind(on_release=popup.dismiss)
        popup.open()

    def _update_result_width(self, *args):
        self.result.text_size = (Window.width - dp(24), dp(75))

    def _set_result(self, text):
        self.result.text = text
        self._fit_result_font(text)

    def _fit_result_font(self, text):
        base, min_size = 24, 13
        length = len(text)
        if length <= 12: size = base
        elif length <= 24: size = 20
        elif length <= 40: size = 17
        else: size = min_size
        self.result.font_size = f"{size}sp"

    def on_checkbox_toggle(self, checked):
        self.remove_after_spin = checked

    def on_text_change(self, *_):
        if self._update_event:
            self._update_event.cancel()
        self._update_event = Clock.schedule_once(self._apply_live, 0.4)

    def _apply_live(self, dt):
        raw = self.input.text
        items = [line.strip() for line in raw.splitlines() if line.strip()]
        if len(items) > MAX_ITEMS:
            items = items[:MAX_ITEMS]
        self.wheel.set_items(items if items else ["Пусто"])
        self._update_counter()
        self._check_duplicates()

    def on_slider_value(self, slider, value):
        strength = (100 - value) / 100.0
        pct = int(round(strength * 100))
        self.power_label.text = f"{pct}%"
        g, r = 1 - strength, strength
        self.power_label.color = (1.0, 0.4 + 0.6 * g, 0.3 + 0.7 * g, 1)

    def _weighted_choice(self, items):
        weights = []
        for it in items:
            parts = it.split("|")
            try:
                w = int(parts[1]) if len(parts) > 1 else 1
            except Exception:
                w = 1
            weights.append(max(1, w))
        return random.choices(items, weights=weights, k=1)[0]

    def fetch_poster(self, title):
        if requests is None:
            print("[POSTER] requests не установлен — постеры недоступны")
            return
        wheel = self.app.wheels[self.app.current_index]
        cache = wheel.setdefault("posters", {})
        if title in cache:
            Clock.schedule_once(lambda dt: self._set_poster(cache[title]), 0)
            return

        def worker():
            try:
                url = "https://api.jikan.moe/v4/anime"
                params = {"q": title, "limit": 1}
                resp = requests.get(url, params=params, timeout=8)
                if resp.status_code != 200:
                    return
                data = resp.json().get("data", [])
                if not data:
                    return
                img = data[0]["images"]["jpg"]["image_url"]
                cache[title] = img
                save_state(self.app.state)
                Clock.schedule_once(lambda dt: self._set_poster(img), 0)
            except Exception:
                pass

        threading.Thread(target=worker, daemon=True).start()

    def _set_poster(self, img_url):
        self.poster.source = img_url
        self.poster.opacity = 1
        self.poster.height = dp(100)

    def _vibrate(self):
        if vibrator is None:
            return
        try:
            vibrator.vibrate(0.1)
        except Exception:
            pass

    def on_pull_release(self, value):
        if self._spinning:
            Animation(value=100, d=0.2, t="out_quad").start(self.slider)
            return
        strength = (100 - value) / 100.0
        spring_duration = max(0.18, 1.0 - 0.8 * strength)

        current_items = self.app.wheels[self.app.current_index]["items"]
        if strength < 0.05 or not current_items:
            Animation(value=100, d=spring_duration, t="out_back").start(self.slider)
            self.power_label.text = "0%"
            return

        duration = 1.5 + 6.5 * strength
        turns = 3 + int(12 * strength)

        chosen_full = self._weighted_choice(current_items)
        idx = current_items.index(chosen_full)
        chosen = chosen_full.split("|")[0]

        self._set_result("Крутим...")
        self.poster.source = ""
        self.poster.opacity = 0
        self.poster.height = 0
        self._spinning = True

        if self._sound and self.app.state.get("sound", True):
            try:
                self._sound.play()
            except Exception:
                pass

        Animation(value=100, d=spring_duration, t="out_back").start(self.slider)

        def on_finish():
            self._spinning = False
            self._set_result(chosen)
            self._vibrate()
            self.fetch_poster(chosen)

            if self.remove_after_spin:
                try:
                    current_items.remove(chosen_full)
                except ValueError:
                    pass
                self.app.wheels[self.app.current_index]["items"] = current_items
                save_state(self.app.state)
                self.input.unbind(text=self.on_text_change)
                self.input.readonly = False
                self.input.text = "\n".join(current_items)
                self.input.readonly = True
                self.input.bind(text=self.on_text_change)
                self.wheel.set_items(current_items if current_items else ["Пусто"])
                self._update_counter()

        self.wheel.spin_to(idx, duration=duration, turns=turns, on_finish=on_finish)


class MenuScreen(Screen):
    def __init__(self, app, **kwargs):
        super().__init__(**kwargs)
        self.app = app
        self.build_ui()

    def build_ui(self):
        self.clear_widgets()
        root = BoxLayout(orientation="vertical", padding=dp(10), spacing=dp(8))

        head_row = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(8))
        back_btn = IconButton(icon="back", size_hint=(None, 1), width=dp(44))
        back_btn.bind(on_release=self.go_back)
        add_btn = RoundButton(text="+ Создать", font_size="15sp", bg_color=GREEN, color=(0.95, 0.95, 1, 1))
        add_btn.bind(on_release=self.add_wheel_popup)

        head_row.add_widget(back_btn)
        head_row.add_widget(Label(text="Мои колёса", font_size="20sp", bold=True, color=(0.95, 0.95, 1, 1)))
        head_row.add_widget(add_btn)
        root.add_widget(head_row)

        hint = Label(text="Удерживайте плитку: переименовать / удалить",
                     font_size="12sp", color=(0.6, 0.62, 0.7, 1),
                     size_hint_y=None, height=dp(20))
        root.add_widget(hint)

        theme_row = BoxLayout(size_hint_y=None, height=dp(36), spacing=dp(8))
        theme_btn = RoundButton(text="Тема: тёмная", font_size="13sp",
                                bg_color=(0.16, 0.17, 0.24, 1), color=(0.95, 0.95, 1, 1))
        theme_btn.bind(on_release=self.toggle_theme)
        self.theme_btn = theme_btn
        theme_row.add_widget(theme_btn)
        root.add_widget(theme_row)

        scroll = ScrollView()
        self.grid = GridLayout(cols=2, spacing=dp(10), size_hint_y=None, padding=dp(4))
        self.grid.bind(minimum_height=self.grid.setter("height"))
        scroll.add_widget(self.grid)
        root.add_widget(scroll)

        self.add_widget(root)

    def toggle_theme(self, *_):
        cur = self.app.state.get("theme", "dark")
        new = "light" if cur == "dark" else "dark"
        self.app.state["theme"] = new
        save_state(self.app.state)
        self.theme_btn.text = f"Тема: {'светлая' if new == 'light' else 'тёмная'}"
        Window.clearcolor = THEMES[new]["BG"]

    def go_back(self, *_):
        self.manager.transition.direction = 'left'
        self.manager.current = 'main'

    def on_enter(self):
        self.grid.clear_widgets()
        for i, w in enumerate(self.app.wheels):
            color = get_color_from_hex(PALETTE[i % len(PALETTE)])
            tile = WheelTile(
                name=w["name"], count=len(w["items"]), bg_color=color,
                on_long_press=lambda idx=i: self.wheel_actions_popup(idx),
            )
            tile.bind(on_release=lambda inst, idx=i: self.select_wheel(idx))
            self.grid.add_widget(tile)
        cur = self.app.state.get("theme", "dark")
        self.theme_btn.text = f"Тема: {'светлая' if cur == 'light' else 'тёмная'}"

    def select_wheel(self, index):
        self.app.save_current_from_ui()
        self.app.current_index = index
        self.manager.get_screen("main").refresh_ui()
        self.manager.transition.direction = 'left'
        self.manager.current = "main"

    def wheel_actions_popup(self, index):
        wheel = self.app.wheels[index]
        content = BoxLayout(orientation="vertical", spacing=dp(10), padding=dp(10))
        content.add_widget(Label(text=wheel["name"], color=(0.95, 0.95, 1, 1), bold=True,
                                 size_hint_y=None, height=dp(30)))
        btn_row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        rename_btn = Button(text="Переименовать", background_color=(0.25, 0.65, 0.95, 1))
        delete_btn = Button(text="Удалить", background_color=(0.85, 0.3, 0.3, 1))
        btn_row.add_widget(rename_btn); btn_row.add_widget(delete_btn)
        content.add_widget(btn_row)
        popup = Popup(title="Действия", content=content, size_hint=(0.8, 0.35),
                      title_color=(0.95, 0.95, 1, 1))

        def do_rename(instance):
            popup.dismiss()
            self.rename_wheel_popup(index)

        def do_delete(instance):
            popup.dismiss()
            self.delete_wheel(index)

        rename_btn.bind(on_release=do_rename)
        delete_btn.bind(on_release=do_delete)
        popup.open()

    def delete_wheel(self, index):
        if len(self.app.wheels) <= 1:
            return
        content = BoxLayout(orientation="vertical", spacing=dp(10), padding=dp(10))
        content.add_widget(Label(text=f"Удалить «{self.app.wheels[index]['name']}»?",
                                 color=(0.95, 0.95, 1, 1)))
        btn_row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        yes = Button(text="Удалить", background_color=(0.85, 0.3, 0.3, 1))
        no = Button(text="Отмена", background_color=(0.25, 0.65, 0.95, 1))
        btn_row.add_widget(yes); btn_row.add_widget(no)
        content.add_widget(btn_row)
        popup = Popup(title="Подтверждение", content=content, size_hint=(0.8, 0.3))

        def do_yes(instance):
            del self.app.wheels[index]
            if self.app.current_index >= len(self.app.wheels):
                self.app.current_index = 0
            save_state(self.app.state)
            self.on_enter()
            popup.dismiss()

        yes.bind(on_release=do_yes)
        no.bind(on_release=popup.dismiss)
        popup.open()

    def rename_wheel_popup(self, index):
        wheel = self.app.wheels[index]
        content = BoxLayout(orientation="vertical", spacing=dp(10), padding=dp(10))
        content.add_widget(Label(text="Новое название:", color=(0.95, 0.95, 1, 1),
                                 size_hint_y=None, height=dp(30)))
        name_input = TextInput(text=wheel["name"], multiline=False, size_hint_y=None, height=dp(40))
        content.add_widget(name_input)
        btn_row = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(10))
        ok_btn = Button(text="Сохранить", background_color=GREEN)
        cancel_btn = Button(text="Отмена", background_color=RED)
        btn_row.add_widget(ok_btn); btn_row.add_widget(cancel_btn)
        content.add_widget(btn_row)
        popup = Popup(title="Переименовать", content=content, size_hint=(0.8, 0.4),
                      title_color=(0.95, 0.95, 1, 1))

        def save(instance):
            new_name = name_input.text.strip()
            if new_name:
                self.app.wheels[index]["name"] = new_name
                save_state(self.app.state)
                self.on_enter()
                if self.app.current_index == index:
                    self.manager.get_screen("main").refresh_ui()
            popup.dismiss()

        ok_btn.bind(on_release=save)
        cancel_btn.bind(on_release=popup.dismiss)
        popup.open()

    def add_wheel_popup(self, *_):
        content = BoxLayout(orientation="vertical", spacing=dp(10), padding=dp(10))
        content.add_widget(Label(text="Название нового колеса:", color=(0.95, 0.95, 1, 1),
                                 size_hint_y=None, height=dp(30)))
        name_input = TextInput(text="Новое колесо", multiline=False, size_hint_y=None, height=dp(40))
        content.add_widget(name_input)
        btn_row = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(10))
        ok_btn = Button(text="Создать", background_color=GREEN)
        cancel_btn = Button(text="Отмена", background_color=RED)
        btn_row.add_widget(ok_btn); btn_row.add_widget(cancel_btn)
        content.add_widget(btn_row)
        popup = Popup(title="Новое колесо", content=content, size_hint=(0.8, 0.4),
                      title_color=(0.95, 0.95, 1, 1))

        def create(instance):
            name = name_input.text.strip() or "Без названия"
            self.app.wheels.append({"name": name, "items": []})
            save_state(self.app.state)
            self.on_enter()
            popup.dismiss()

        ok_btn.bind(on_release=create)
        cancel_btn.bind(on_release=popup.dismiss)
        popup.open()


class FortuneApp(App):
    def build(self):
        Window.clearcolor = THEMES["dark"]["BG"]
        self.state = load_state()
        self.wheels = self.state["wheels"]
        self.current_index = 0

        sm = ScreenManager(transition=SlideTransition(duration=0.35))
        sm.add_widget(MenuScreen(self, name="menu"))
        sm.add_widget(MainScreen(self, name="main"))
        sm.current = "main"

        Clock.schedule_once(lambda dt: sm.get_screen("main").refresh_ui(), 0.1)
        return sm

    def save_current_from_ui(self):
        main_screen = self.root.get_screen("main")
        raw = main_screen.input.text
        items = [line.strip() for line in raw.splitlines() if line.strip()]
        self.wheels[self.current_index]["items"] = items[:MAX_ITEMS]
        save_state(self.state)

    def on_stop(self):
        try:
            self.save_current_from_ui()
        except Exception:
            pass


if __name__ == "__main__":
    FortuneApp().run()