import sys, types, os
import tkinter as tk
from PIL import ImageTk, ImageFont

#하드웨어 모듈이 없는 컴퓨터를 위한 가짜 모듈
for name in ["board", "digitalio", "adafruit_rgb_display", "adafruit_rgb_display.st7789"]:
    m = types.ModuleType(name)
    m.__getattr__ = lambda attr: None
    sys.modules[name] = m
sys.modules["adafruit_rgb_display"].st7789 = sys.modules["adafruit_rgb_display.st7789"]

#파이 전용 글꼴 경로는 윈도우 한글 글꼴로 대체
_orig = ImageFont.truetype
KR = "C:/Windows/Fonts/malgunbd.ttf"
def fake_truetype(path, size, index = 0, **kw):
    if not isinstance(path, str) or os.path.exists(path):
        return _orig(path, size, index = index, **kw)
    return _orig(KR, size)
ImageFont.truetype = fake_truetype

import config, rule, display

state = rule.start_con()
root = tk.Tk()
root.title("Let's Farm! 시뮬레이터")
label = tk.Label(root)
label.pack()

def make_image():
    m = state["mode"]
    if m == "title":
        return display.title_display()
    if m == "prologue":
        return display.text_display(config.PROLOGUE[state["page"]])
    if m == "operate":
        return display.operate_display(state)
    if m == "ending":
        if state["page"] == 0:
            return display.text_display([str(state["day_n"]) + "일 만에", "빚을 청산했다!"])
        return display.text_display(["The End"], "B: 처음 화면으로")
    return display.field_display(state)

def redraw():
    photo = ImageTk.PhotoImage(make_image().resize((480, 480)))
    label.configure(image = photo)
    label.image = photo
    root.after(100, redraw)   #2초 팝업이 사라지도록 계속 다시 그림

def on_key(event):
    k = event.keysym
    if k in ("Up", "Down", "Left", "Right"):
        rule.joystick(state, k.lower())
    elif k == "z":
        rule.button_a(state)
    elif k == "x":
        rule.button_b(state)

root.bind("<Key>", on_key)
redraw()
root.mainloop()