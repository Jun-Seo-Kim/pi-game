import board, digitalio
from PIL import Image, ImageDraw, ImageFont # ImageFont: 기본 글꼴 가독성이 별로라 넣음
from adafruit_rgb_display import st7789
import config

FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 14)

W = H = 240
MAIN_FIELD = 160
TOP_FIELD = 30
SIDE = (W - MAIN_FIELD) // 2 #좌우 여백, 폭 == 40

START = (15, 15, 15) #시작 상태
BACKGROUND = (40, 30, 20)
TEXT = (230, 230, 230) #글자: 하얀색
EQUIP = (70, 55, 40) #장비창
SELECT = (255, 210, 0) #테두리
CHOOSE = (80, 220, 100) #장비 선택
PLANT = (255, 150, 0) #심었을 때 땅 색
WATER = (90, 170, 255) #물 줬을 때 땅 색
GOLD = (210, 170, 60) #돈주머니
TILLED = (90, 60, 30) #괭이로 땅 갈았을 때

def init_lcd():
    cs  = digitalio.DigitalInOut(board.CE0)
    dc  = digitalio.DigitalInOut(board.D25)
    rst = digitalio.DigitalInOut(board.D24)

    bl = digitalio.DigitalInOut(board.D26)
    bl.switch_to_output()
    bl.value = True

    spi = board.SPI()

    disp = st7789.ST7789(spi, width=W, height=H, rotation=180,
                        cs=cs, dc=dc, rst=rst, baudrate=16000000, y_offset=80) #test_display에서 시험했을 때 정상적으로 화면이 나오는 값

    return disp

def draw_cursor(d, x0, y0, x1, y1, color = SELECT, width = 2):  #테두리칸, 얘로 장비 고르고 밭 이동하고 다 함. 
    d.rectangle((x0, y0, x1, y1), outline = color, width = width)

def topbar_display(d, money, debt):   #맨 윗 줄
    text = f"Money: {money} / {debt}"
    x = (W - d.textlength(text, font = FONT)) // 2
    d.text((x, 10), text, font = FONT, fill = TEXT)

def equip_tool(d, i, x, y):   #장비칸 별 도구
     if i == 0:   # 괭이
        d.line((x + 8, y + 28, x + 26, y + 8), fill=TEXT, width=3)
        d.line((x + 20, y + 8, x + 30, y + 8), fill=TEXT, width=3)
     elif i == 1:    # 씨앗 
        for dx, dy in ((12, 24), (24, 24), (18, 12)):
            d.ellipse((x + dx - 3, y + dy - 3, x + dx + 3, y + dy + 3), fill=PLANT)
     elif i == 2:    # 물뿌리개 
        d.polygon([(x + 18, y + 6), (x + 10, y + 20), (x + 26, y + 20)], fill=WATER)
        d.ellipse((x + 10, y + 14, x + 26, y + 30), fill=WATER)
     elif i == 3:    # 스프링클러 
        d.rectangle((x + 14, y + 22, x + 22, y + 30), fill=TEXT)
        for dx in (8, 18, 28):
            d.ellipse((x + dx - 3, y + 8, x + dx + 3, y + 14), fill=WATER)

def bottom_display(d, tool_cursor, selected_tool, sprinkler): #아래쪽 장비창, 고르기 전 노란색, 고르면 초록색
    for i in range(4):
        if i == 3 and sprinkler == 0:
            continue
        x = SIDE + i * 40 + 2
        y = TOP_FIELD + MAIN_FIELD + 7
        d.rectangle((x, y, x + 35, y + 35), fill = EQUIP)
        equip_tool(d, i, x, y)
        if i == selected_tool:
            draw_cursor(d, x, y, x + 35, y + 35, CHOOSE, 1)
        if i == tool_cursor:
            draw_cursor(d, x, y, x + 35, y + 35, SELECT, 2)

def rightside_display(d, tool_cursor):  #오른쪽 공백
    cx = W - SIDE // 2 
    store = TOP_FIELD + 40    #상점 
    next_day = TOP_FIELD + 120   #다음 날 이동

    if tool_cursor == 4:
        draw_cursor(d, cx - 17, store - 17, cx + 17, store + 17)
    if tool_cursor == 5:
        draw_cursor(d, cx - 17, next_day - 17, cx + 17, next_day + 17)

    d.ellipse((cx - 12, store - 8, cx + 12, store + 14), fill=GOLD)
    d.polygon([(cx - 6, store - 8), (cx + 6, store - 8),
               (cx + 9, store - 14), (cx - 9, store - 14)], fill=GOLD)
    d.text((cx - d.textlength("$", font=FONT) // 2, store - 6), "$", font=FONT, fill=BACKGROUND)

    d.text((cx - 14, next_day + 2), "z", font=FONT, fill=TEXT)
    d.text((cx - 5, next_day - 6), "z", font=FONT, fill=TEXT)
    d.text((cx + 4, next_day - 14), "z", font=FONT, fill=TEXT)



def leftside_display(d, day_n):    #왼쪽 공백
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

def  field_display(state):  #한 곳에 정리
    grid = state["grid"]
    if state["mode"] == "field":
        field_cursor = state["cursor"]
        tool_cursor = None
    else:
        field_cursor = None
        tool_cursor = state["tool_cursor"]
    
    img = Image.new("RGB", (W, H), BACKGROUND)
    d = ImageDraw.Draw(img)
    cell = MAIN_FIELD // grid
    left = (W - cell*grid) // 2

    for row in range(grid):
        for col in range(grid):
            x = left + col*cell
            y = TOP_FIELD + row*cell

            tile = state["ground"][row][col]
            if tile == config.G_TILLED:
                color = TILLED
            else:
                color = START
            d.rectangle((x, y, x + cell - 3, y + cell - 3), fill = color)
            
            
            if field_cursor == (row, col):
                draw_cursor(d, x - 1, y - 1, x + cell - 2, y + cell - 2)
    
    topbar_display(d, state["money"], state["debt"])
    leftside_display(d, state["day_n"])
    bottom_display(d, tool_cursor, state["selected_tool"], state["sprinkler"])
    rightside_display(d, tool_cursor)

    return img




