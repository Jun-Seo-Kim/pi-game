import board, digitalio
from PIL import Image, ImageDraw
from adafruit_rgb_display import st7789

W = H = 240
MAIN_FIELD = 160
TOP_FIELD = 40

START = (15, 15, 15) #시작 상태
BACKGROUND = (40, 30, 20)

def init_lcd():
    cs  = digitalio.DigitalInOut(board.CE0)
    dc  = digitalio.DigitalInOut(board.D25)
    rst = digitalio.DigitalInOut(board.D24)

    bl = digitalio.DigitalInOut(board.D26)
    bl.switch_to_output()
    bl.value = True

    spi = board.SPI()

    disp = st7789.ST7789(spi, width=W, height=H, rotation=180,
        cs=cs, dc=dc, rst=rst, baudrate=16000000, y_offset=80)

    return disp

def field_display(grid):
    img = Image.new("RGB", (W, H), BACKGROUND)
    d = ImageDraw.Draw(img)
    cell = MAIN_FIELD // grid
    left = (W - cell*grid) // 2

    for row in range(grid):
        for col in range(grid):
            x = left + col*cell
            y = TOP_FIELD + row*cell

            d.rectangle((x, y, x + cell - 3, y + cell - 3), fill = START)

    return img


