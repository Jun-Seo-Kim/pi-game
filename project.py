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
    elif key == "center":
        rule.button_center(state)

    if state["mode"] == "title":
        img = display.title_display()
    elif state["mode"] == "prologue":
        img = display.text_display(config.PROLOGUE[state["page"]])
    elif state["mode"] == "operate":
        img = display.operate_display(state)
    elif state["mode"] == "ending":
        if state["page"] == 0:
            img = display.text_display([str(state["day_n"]) + "일 만에", "빚을 청산했다!"])
        else:
            img = display.text_display(["True Ending:", "성실한 농부"], "B: 처음 화면으로")
    else:
        img = display.field_display(state)

    disp.image(img) 
    time.sleep(0.15)
