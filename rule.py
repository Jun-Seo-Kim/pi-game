import config
import random
import time

def start_con():    #시작 상태
    return {
        "grid": config.GRID_S,
        "money": 0,
        "debt": 100000,
        "day_n": 1,
        "mode": "title",
        "cursor": (0, 0),
        "tool_cursor": 0,
        "selected_tool": 0,
        "bucket": 0,   #양동이 없는 상태.
        "ground": [[config.G_NONE] * config.GRID_E for _ in range(config.GRID_E)], #땅 
        "crop": [[None] * config.GRID_E for _ in range(config.GRID_E)], #작물
        "selected_crop": 0, #시작 작물(감자)
        "seed": [4, 4, 4, 4], #시작 작물 개수 
        "weather": random.randint(0, 2),
        "report": [0, 0, 0, 0],
        "yes_weather": 0,
        "show_profit": False, #수익금 및 배율 표시 
        "watering": [[False] * 6 for _ in range(6)],
        "harvest": [[0] * 6 for _ in range(6)], #수확일수
        "crop_seed": 0, #씨앗 칸에서 작물 고르기
        "store_cursor": (0, 0),
        "bucket_use": 0,
        "page": 0,
        "keys": [], #최근에 누른 키 확인
    }

def last_tool(state):  # 양동이 구매 했으면 마지막 칸 장비가 양동이, 미구매시 물뿌리개임. 
    if state["bucket"] > 0:
        return 3
    return 2 

def store_cols(state, row):
    if row == 0:
        return 4
    if row == 1:
        return 2
    return 3

def joystick(state, key):   #조이스틱 조작
    if state["show_profit"]:
        return
    if state["mode"] in ("title", "prologue", "operate", "ending"):
        return
    if state["mode"] == "field":
        row, col = state["cursor"]
        last = state["grid"] - 1
        if key == "up":
            row = max(row - 1, 0)
        elif key == "down":
            row = min(row + 1, last)
        elif key == "left":
            col = max(col - 1, 0)
        elif key == "right":
            col = min(col + 1, last)
        state["cursor"] = (row, col)
    
    elif state["mode"] == "tools":
        t = state["tool_cursor"]
        if t <= 3:
            if key == "left":
                t = max(t - 1, 0)
            elif key == "right":
                if t == last_tool(state):
                    t = 4
                else: 
                    t = t + 1

        else:   # 오른쪽 칸 조작
            if key == "down":     
                t = 4
            elif key == "up":
                t = 5
            elif key == "left":
                t = last_tool(state)
        state["tool_cursor"] = t

    elif state["mode"] == "store":
        row, col = state["store_cursor"]
        if key == "up":
            row = max(row - 1, 0)
        elif key == "down":
            row = min(row + 1, 2)
        elif key == "left":
            col = max(col - 1, 0)
        elif key == "right":
            col = min(col + 1, store_cols(state, row) - 1)
        col = min(col, store_cols(state, row) - 1)
        state["store_cursor"] = (row, col)
    
    else: #심을 씨앗 고르기
        c = state["crop_seed"]
        if key == "left":
            c = max(c - 1, 0)
        elif key == "right":
            c = min(c + 1, 3)
        state["crop_seed"] = c

def button_a(state):  #밭 / 장비창 전환
    if state["show_profit"]:
        return
    if state["mode"] in ("title", "prologue", "operate", "ending"):
        return
    
    if state["mode"] == "store":
        state["mode"] = "tools"
        return
        
    if state["mode"] == "field":
        state["mode"] = "tools"
        state["tool_cursor"] = state["selected_tool"]
    else:
        state["mode"] = "field"

def button_b(state):  
    if state["show_profit"]:   #수익 팝업 닫기
        state["show_profit"] = False
        return
    if state["mode"] == "title":
        state["mode"] = "prologue"
        state["page"] = 0
        return
   
    if state["mode"] == "prologue":
        state["page"] += 1
        if state["page"] >= len(config.PROLOGUE):
            state["mode"] = "operate"
            state["page"] = 0
        return
    
    if state["mode"] == "operate":
        state["page"] += 1
        if state["page"] >= len(config.OPERATE):
            state["mode"] = "field"
        return
    
    if state["mode"] == "ending":
        state["page"] += 1
        if state["page"] >= 2:
            state.update(start_con())   #처음부터 다시 시작
        return
    
    if state["mode"] == "tools":
        t = state["tool_cursor"]
        if t <= 3:
            state["selected_tool"] = t  #초록 테두리 옮겨짐
            
            if t == 1:    # 추가된 조건(씨앗 고르기)
                state["mode"] = "crop"
                state["crop_seed"] = state["selected_crop"]
            else:
                state["mode"] = "field"

        elif t == 4:
            next_day(state) # 다음 날 이동. 

        elif t == 5:
            state["mode"] = "store"
            state["store_cursor"] = (0, 0)

    elif state["mode"] == "crop":
        state["selected_crop"] = state["crop_seed"]
        state["mode"] = "field"

    elif state["mode"] == "store":
        buy(state)

    else:
        row, col = state["cursor"]
        tool = state["selected_tool"]
        
        if tool == 0:  #땅 갈아엎음
            if state["ground"][row][col] == config.G_NONE:
                state["ground"][row][col] = config.G_TILLED
        
        elif tool == 1:  #땅에 씨앗 씸기
            c = state["selected_crop"]
            for i in range(col + 1):
                if state["ground"][row][i] == config.G_TILLED and state["seed"][c] > 0:
                    state["ground"][row][i] = config.G_SEED
                    state["crop"][row][i] = c
                    state["seed"][c] = state["seed"][c] - 1

        elif tool == 2: #물 뿌리기
            if state["ground"][row][col] == config.G_SEED:
                state["watering"][row][col] = True

        elif tool == 3: #양동이 누른 칸 기준 nxn 물 뿌려짐, 하루에 한 번 사용 가능(장비 업그레이드 유도) 
           if state["bucket_use"] < config.BUCKET_LIMIT:
                n = min(state["bucket"], state["grid"])
                top = max(0, min(row - n // 2, state["grid"] - n))
                left = max(0, min(col - n // 2, state["grid"] - n))

                for r in range(top, top + n):
                    for c in range(left, left + n):
                        if state["ground"][r][c] != config.G_NONE:
                            state["watering"][r][c] = True
                state["bucket_use"] += 1    

def next_day(state): #침대버튼, 다음날 이동
    if state["money"] >= state["debt"]: #엔딩조건
        state["mode"] =  "ending"
        state["page"] = 0
        return

    state["report"] = [0, 0, 0, 0]   #수익 기록 초기화
    planted = False #씨앗 안 심어져 있음
    for row in range(config.GRID_E):
        for col in range(config.GRID_E):
            if state["ground"][row][col] == config.G_SEED:
                planted = True 
            if state["ground"][row][col] == config.G_SEED and state["watering"][row][col]:
                state["harvest"][row][col] += 1
                c = state["crop"][row][col]
                if state["harvest"][row][col] >= config.CROP_DAYS[c]:
                    income = round(config.CROP_PRICE[c] * config.CROP_ADJUST[c][state["weather"]])
                    state["money"] += income
                    state["report"][c] += income
                    state["ground"][row][col] = config.G_TILLED
                    state["crop"][row][col] = None
                    state["harvest"][row][col] = 0
            state["watering"][row][col] = False #다음 날로 이동하면 물 다시 줘야하는 상태(씨앗 심은 상태까진 유지)

    if not planted and sum(state["seed"]) == 0 and state["money"] < config.SEED_PRICE[0]: #씨앗 없고 감자 씨앗 살 돈도 없는 상태, 다음 날 이동할 때 마다 2원씩 들어옴.
        state["money"] += config.IDLE_PRICE 
    state["bucket_use"] = 0
    state["yes_weather"] = state["weather"]   #오늘 날씨를 기억해 둠
    state["weather"] = random.randint(0, 2)   #내일 날씨는 수확 계산 뒤에 뽑음
    state["show_profit"] = sum(state["report"]) > 0  #수익금 팝업
    state["day_n"] += 1

def buy(state): #물건 구매
    row, col = state["store_cursor"]
    if row == 0: #씨앗
        price = config.SEED_PRICE[col]
       
        if state["money"] >= price:
            state["money"] -= price
            state["seed"][col] += 1

    elif row == 1: #밭
        size = config.GRID_S + 1 + col
        price = config.GRID_PRICE[col]

        if state["grid"] < size and state ["money"] >= price:
            state["money"] -= price
            state["grid"] = size

    else: #양동이
        size = 4 + col
        price = config.BUCKET_PRICE[col]
        if state["bucket"] < size and state["money"] >= price:
            state["money"] -= price
            state["bucket"] = size