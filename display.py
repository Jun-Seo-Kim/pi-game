import board, digitalio
from PIL import Image, ImageDraw, ImageFont # ImageFont: 기본 글꼴 가독성이 별로라 넣음
from adafruit_rgb_display import st7789

FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 14)

W = H = 240
MAIN_FIELD = 160
TOP_FIELD = 30
SIDE = (W - MAIN_FIELD) // 2 #좌우 여백, 폭 == 40

START = (15, 15, 15) #시작 상태
BACKGROUND = (40, 30, 20)
TEXT = (230, 230, 230) #글자: 하얀색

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

def topbar_display(d, money, debt):
    text = f"Money: {money} / {debt}"
    x = (W - d.textlength(text, font = FONT)) // 2
    d.text((x, 10), text, font = FONT, fill = TEXT)

def leftside_display(d, day_n):
    cy = TOP_FIELD + MAIN_FIELD // 2
    day_gap = 14
    num_gap = 26
    top = cy - (2 * day_gap + num_gap + 10) // 2
    
    y = top
    for c in "DAY":  # c는 character
        x = (SIDE - d.textlength(c)) // 2
        d.text((x, y), c, font = FONT, fill = TEXT)
        y = y + day_gap

    num = str(day_n)
    x = (SIDE - d.textlength(num, font = FONT)) // 2
    d.text((x, top + 2 * day_gap + num_gap), num, font = FONT, fill = TEXT)



def field_display(grid, money, debt, day_n):
    img = Image.new("RGB", (W, H), BACKGROUND)
    d = ImageDraw.Draw(img)
    cell = MAIN_FIELD // grid
    left = (W - cell*grid) // 2

    for row in range(grid):
        for col in range(grid):
            x = left + col*cell
            y = TOP_FIELD + row*cell

            d.rectangle((x, y, x + cell - 3, y + cell - 3), fill = START)
    
    
    topbar_display(d, money, debt)
    leftside_display(d, day_n)

    return img




