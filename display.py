import board, digitalio
from PIL import Image, ImageDraw, ImageFont # ImageFont: 기본 글꼴 가독성이 별로라 넣음
from adafruit_rgb_display import st7789
import config
import os
import time

FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 14)
POSSESS = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 11) #소지한 씨앗 개수 표시
KO = ImageFont.truetype("/usr/share/fonts/truetype/naver-d2coding/D2Coding-Ver1.3.2-20180524-all.ttc", 11, index = 1)
LABEL = ImageFont.truetype("/usr/share/fonts/truetype/naver-d2coding/D2Coding-Ver1.3.2-20180524-all.ttc", 14, index = 1) #폰트 크기 조정
TITLE = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 40) #시작화면
BIG = ImageFont.truetype("/usr/share/fonts/truetype/naver-d2coding/D2Coding-Ver1.3.2-20180524-all.ttc", 20, index=1)   #프롤로그, 엔딩용 글자 키움

ASSET_DIR = os.path.join(os.path.dirname(__file__), "assets")

def load_icon(name, size = None):
    icon = Image.open(os.path.join(ASSET_DIR, name + ".png")).convert("RGBA")

    if size:
        icon = icon.resize((size, size), Image.NEAREST)
    return icon

def trim_icon(icon, h):  # 이미지 투명 여백 제거 
    icon = icon.crop(icon.getbbox())
    w = icon.width * h // icon.height
    return icon.resize((w, h), Image.NEAREST)

def title_display():  #시작 화면 만들기
    img = Image.new("RGB", (W,H), (110, 190, 235))
    d = ImageDraw.Draw(img)
    d.rectangle((0, 165, W, H), fill = TILLED)

    y = 35
    for title in ["Let's", "Farm!"]:
        box = d.textbbox((0, 0), title, font = TITLE)
        x = (W - (box[2] - box[0])) // 2

        for dx in range(-3, 4):  #글자 테두리         
            for dy in range(-3, 4):
                d.text((x + dx, y + dy), title, font = TITLE, fill = (20, 100, 30)) #초록색
        d.text((x, y), title, font = TITLE, fill = (90, 50, 20))

        if title == "Let's":
            x_L = x
        y += 50

    hoe = ICONS["hoe"].resize((ICONS["hoe"].width * 2, ICONS["hoe"].height * 2), Image.NEAREST)
    img.paste(hoe, (x_L - 30, 5), hoe) #좌측 상단에 괭이 아이콘

    for name, x in [("potato", 22), ("straw_b", 74), ("corn", 126), ("s_muscat", 178)]:   #작물 아이콘들 배치 
        w, h = ICONS[name].size
        icon = ICONS[name].resize((w * 2, h * 2), Image.NEAREST)
        img.paste(icon, (x, 165 - icon.height), icon)

    text = "B버튼: 시작"
    box = d.textbbox((0, 0), text, font = KO)
    d.text(((W - (box[2] - box[0])) // 2, 205), text, font = KO, fill = (255, 255, 255))

    return img

def text_display(lines, footer = "B: 다음"):  
    img = Image.new("RGB", (W, H), (30, 25, 20))
    d = ImageDraw.Draw(img)

    y = (H - len(lines) * 34) // 2   #줄 수에 맞춰 세로 가운데
    for line in lines:
        box = d.textbbox((0, 0), line, font = BIG)
        x = (W - (box[2] - box[0])) // 2
        d.text((x, y), line, font = BIG, fill = TEXT)
        y += 34

    d.text((150, 215), footer, font = KO, fill = (160, 160, 160))
    return img

def operate_display(state):   #조작법 및 기본적인 게임 설명
    img = field_display(state)          
    d = ImageDraw.Draw(img)

    lines = config.OPERATE[state["page"]]
    y = 70
    for line in lines:
        box = d.textbbox((0, 0), line, font = LABEL)
        x = (W - (box[2] - box[0])) // 2

        for dx in range(-1, 2):          #검은 테두리
            for dy in range(-1, 2):
                d.text((x + dx, y + dy), line, font = LABEL, fill = (0, 0, 0))
        d.text((x, y), line, font = LABEL, fill = (255, 255, 255))
        y += 28
    
    d.text((150, 175), "B: 다음", font = KO, fill = (255, 255, 255))
    return img

ICONS = {
    "hoe": load_icon("tool_homie"),
    "water": load_icon("tool_water"),
    "bucket1": load_icon("tool_bronze_bucket"),
    "bucket2": load_icon("tool_silver_bucket"),
    "bucket3": load_icon("tool_gold_bucket"),
    "store": load_icon("tool_store"),
    "sleep": trim_icon(load_icon("tool_bed"), 32), #유독 이미지가 작았음
    "potato": load_icon("crop_potato"),
    "straw_b": load_icon("crop_strawberry"),
    "corn": load_icon("crop_corn"),
    "s_muscat": load_icon("crop_shinemuscat"),
    "seed0": load_icon("shop_seed_potato"),
    "seed1": load_icon("shop_seed_straw"),
    "seed2": load_icon("shop_seed_corn"),
    "seed3": load_icon("shop_seed_muscat"),
    "weather0": load_icon("weather_sun"),
    "weather1": load_icon("weather_cloudy"),
    "weather2": load_icon("weather_rainy"),
}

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
WATERED = (50, 80, 130) #땅에 물 줬을 때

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

def equip_tool(img, i, x, y, bucket, crop):   #장비칸 별 도구
    if i == 0:   # 괭이
        icon = ICONS["hoe"]
    elif i == 1:    # 씨앗 + 작물 선택
        icon = ICONS["seed" + str(crop)]
    elif i == 2:    # 물뿌리개 
        icon = ICONS["water"]
    elif i == 3:    # 양동이
        icon = ICONS["bucket" + str(bucket - 3)]
    
    img.paste(icon, (x + (36 - icon.width) // 2, y + (36 - icon.height) // 2), icon)
    
def bottom_display(img, d, tool_cursor, selected_tool, bucket, seed_possess, crop): #아래쪽 장비창, 고르기 전 노란색, 고르면 초록색
    for i in range(4):
        if i == 3 and bucket == 0:
            continue
        x = SIDE + i * 40 + 2
        y = TOP_FIELD + MAIN_FIELD + 7
        d.rectangle((x, y, x + 35, y + 35), fill = EQUIP)
        equip_tool(img, i, x, y, bucket, crop)
        if i == selected_tool:
            draw_cursor(d, x, y, x + 35, y + 35, CHOOSE, 1)
        if i == tool_cursor:
            draw_cursor(d, x, y, x + 35, y + 35, SELECT, 2)
        if i == 1:
            n = str(seed_possess)
            d.text((x + 34 - d.textlength(n, font = POSSESS), y + 21), n, font = POSSESS, fill = TEXT, stroke_width = 1, stroke_fill = BACKGROUND)

def seed_display(img, d, state):  #씨앗 장비창에서 심을 작물 고르는 새끼 장비창(?) 정도로 이해하면 될듯
    crops = ["potato", "straw_b", "corn", "s_muscat"] #칸 순서
    y = TOP_FIELD + MAIN_FIELD - 40
    for i in range(4):
        x = SIDE + i * 40 + 2
        d.rectangle((x, y, x + 35, y + 35), fill = EQUIP)
        icon = ICONS[crops[i]]
        img.paste(icon, (x + 10, y + 2), icon)
        n = str(state["seed"][i])
        d.text((x + 18 - d.textlength(n, font = POSSESS) // 2, y + 18), n, font = POSSESS, fill = TEXT)
        if i == state["selected_crop"]:  #초록 테두리
            draw_cursor(d, x, y, x + 35, y + 35, CHOOSE, 1)
        if i == state["crop_seed"]:  #노랑 테두리
            draw_cursor(d, x, y, x + 35, y + 35, SELECT, 2)

def store_info(state):
    row, col = state["store_cursor"]
    if row == 0: #씨앗
        return [config.CROP_LIST[col] + " 씨앗", "판매가: " + str(config.CROP_PRICE[col]) + "원"]

    if row == 1: #밭
        n = config.GRID_S + 1 + col
        return ["구매 시 " + str(n) + "x" + str(n) + "칸으로", "확장"]

    if row == 2: #양동이
        n = 4 + col
        return [str(n) + "x" + str(n) + "칸 한 번에 물 주기",
                "하루에 한 번 사용 가능"]
    
def store_display(img, d, state):  #상점
    d.rectangle((0, 0, W, H), fill = BACKGROUND)
    topbar_display(d, state["money"], state["debt"])
    r_cursor, c_cursor = state["store_cursor"]
    for row in range(3):
        n = [4, 2, 3][row]
        y = 34 + row * 54
        names = ["씨앗:", "밭:", "양동이:"]
        d.text((2, y + 10), names[row], font = LABEL, fill = TEXT) #폰트 크기 키움
        for col in range(n):
            x = (W - n * 40) // 2 + col * 40 + 2
            icon = None 
            label = ""
            price = ""
            owned = False
            show = True
            if row == 0:
                icon = ICONS["seed" + str(col)]
                price = str(config.SEED_PRICE[col])
        
            elif row == 1:
                size = 4 + col
                size = config.GRID_S + 1 + col
                label = str(size) + "x" + str(size)
                price = str(config.GRID_PRICE[col])
                owned = state["grid"] >= size

            else: 
                size = 4 + col
                icon = ICONS["bucket" + str(col + 1)]
                price = str(config.BUCKET_PRICE[col])
                owned = state["bucket"] >= size

            if owned: 
                d.rectangle((x, y, x + 35, y + 35), fill = START)
            else:
                d.rectangle((x, y, x + 35, y + 35), fill = EQUIP)
            if icon: 
                img.paste(icon, (x + (36 - icon.width) // 2, y + (36 - icon.height) // 2), icon)
            if label: 
                d.text((x + 18 - d.textlength(label, font = POSSESS) // 2, y + 12), label, font = POSSESS, fill = TEXT)
            if show: 
                if owned: 
                    t = "품절"
                    f = KO
                else: 
                    t = price
                    f = POSSESS
                d.text((x + 18 - d.textlength(t, font = f) // 2, y + 37), t, font = f, fill = TEXT)
            if(row, col) == (r_cursor, c_cursor):
                draw_cursor(d, x, y, x + 35, y + 35)
        lines = store_info(state)
        d.rectangle((0, 194, W, H), fill = (0, 0, 0))   #아래 검은 띠
        y = 197
        for line in lines:
            d.text((8, y), line, font = KO, fill = (255, 255, 255))
            y += 14

        msg = "#5: 닫기   #6: 구매"
        d.text(((W - d.textlength(msg, font = KO)) // 2, 225), msg, font = KO, fill = (200, 200, 200))
    
def rightside_display(img, d, tool_cursor):  #오른쪽 공백
    cx = W - SIDE // 2 
    store = TOP_FIELD + 40    #상점 
    next_day = TOP_FIELD + 120   #다음 날 이동

    if tool_cursor == 4:
        draw_cursor(d, cx - 17, next_day - 17, cx + 17, next_day + 17)
    if tool_cursor == 5:
        draw_cursor(d, cx - 17, store - 17, cx + 17, store + 17)

    icon = ICONS["store"]
    img.paste(icon, (cx - icon.width // 2, store - icon.height // 2), icon)
    icon = ICONS["sleep"]
    img.paste(icon, (cx - icon.width // 2, next_day - icon.height // 2), icon)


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

def weather_display(img, d, weather):  #DAY 아래에 날씨 아이콘
    cx = SIDE // 2
    icon = ICONS["weather" + str(weather)]
    img.paste(icon, (cx - icon.width // 2, 149), icon)

    name = config.WEATHER_LIST[weather]
    d.text((cx - d.textlength(name, font = KO) // 2, 178), name, font = KO, fill = TEXT)

def profit_display(d, state):
    if not state["show_profit"]:
        return

    rows = []
    for c in range(4):
        if state["report"][c] > 0:
            mult = config.CROP_ADJUST[c][state["yes_weather"]]
            rows.append(config.CROP_LIST[c] + " x" + str(mult) + " =" + str(state["report"][c]) +" 원)")
    if not rows: 
        return

    h = 24  + len(rows) * 16
    y0 = (H - h) // 2
    d.rectangle((20, y0, W - 20, y0 + h), fill = (0, 0, 0), outline = SELECT)
    d.text((28, y0 + 5), "수익:", font = KO, fill = TEXT)
    y = y0 + 22
    for row in rows:
        d.text((28, y), row, font = KO, fill = TEXT)
        y += 16
    d.text((W - 28 - d.textlength("B: 닫기", font = KO), y0 + h - 16), "B: 닫기", font = KO, fill = (160, 160, 160))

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
            if tile == config.G_NONE:
                color = START
            elif state["watering"][row][col]:
                color = WATERED
            else:
                color = TILLED
            d.rectangle((x, y, x + cell - 3, y + cell - 3), fill = color)

            if tile == config.G_SEED:
                cx = x + (cell - 3) // 2
                cy = y + (cell - 3) // 2
                gap = cell // 6
                r = max(2, cell // 14)
                for dx, dy in ((-gap, gap), (gap, -gap)):  #숫자 하나만 고치면 모양 바꾸기 가능
                    d.ellipse((cx + dx - r, cy + dy - r, cx + dx + r, cy + dy + r), fill = PLANT)
            
            if field_cursor == (row, col):
                draw_cursor(d, x - 1, y - 1, x + cell - 2, y + cell - 2)
    
    topbar_display(d, state["money"], state["debt"])
    leftside_display(d, state["day_n"])
    weather_display(img, d, state["weather"])
    bottom_display(img, d, tool_cursor, state["selected_tool"], state["bucket"], state["seed"][state["selected_crop"]], state["selected_crop"])
    rightside_display(img, d, tool_cursor)

    if state["mode"] == "crop":
        seed_display(img, d, state)

    if state["mode"] == "store":
        store_display(img, d, state)

    if state["mode"] in ("field", "tools"):
        profit_display(d, state)

    return img