import time
import board, digitalio

PINS = {
    "up": board.D17, "down": board.D22,
    "left": board.D27, "right": board.D23,
    "center": board.D4,
    "a": board.D5, "b":board.D6
}

btns = {}
for name, pin in PINS.items():
    b = digitalio.DigitalInOut(pin)
    b.direction = digitalio.Direction.INPUT
    b.pull = digitalio.Pull.UP
    btns[name] = b

def read_input():
    pressed = [n for n, b in btns.items() if not b.value]
    if pressed:
        return pressed[0]
    return None