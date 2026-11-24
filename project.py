import time
import config
import display
import control 
import rule

disp = display.init_lcd()
state = rule.start_con()

while True:
    key = control.read_input()

    if key in ("up", "down", "left", "right"):
        rule.joystick(state, key)
    elif key == "a":
        rule.button_a(state)
    elif key == "b":
        rule.button_b(state)

    if state["mode"] == "title":
        img = display.title_display()
    else:
        img = display.field_display(state)

    disp.image(img) 
    time.sleep(0.15)
