import config

def start_con():    #시작 상태
    return {
        "grid": config.GRID_S,
        "money": 0,
        "debt": 50000,
        "day_n": 1,
        "mode": "field",
        "cursor": (0, 0),
        "tool_cursor": 0,
        "selected_tool": 0,
        "bucket": 0,   #양동이 없는 상태.
        "ground": [[config.G_NONE] * config.GRID_E for _ in range(config.GRID_E)], #땅 
        "crop": [[None] * config.GRID_E for _ in range(config.GRID_E)], #작물
        "selected_crop": 0, #시작 작물(감자)
        "seed": [9, 0, 0, 0], #시작 작물 개수 
        "watering": [[False] * 6 for _ in range(6)],
        "harvest": [[0] * 6 for _ in range(6)], #수확일수
        "crop_seed": 0, #씨앗 칸에서 작물 고르기
        "store_cursor": (0, 0)
    }

def last_tool(state):  # 양동이 구매 했으면 마지막 칸 장비가 양동이, 미구매시 물뿌리개임. 
    if state["bucket"] > 0:
        return 3
    return 2 

def crop_unlocked(state, c): #작물 해금 규칙
    return state["grid"] >= config.CROP_UNLOCK[c]


def joystick(state, key):   #조이스틱 조작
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
        pass
    
    else: #심을 씨앗 고르기
        c = state["crop_seed"]
        if key == "left":
            c = max(c - 1, 0)
        elif key == "right":
            c = min(c + 1, 3)
        state["crop_seed"] = c

def button_a(state):  #밭 / 장비창 전환
    if state["mode"] == "store":
        state["mode"] = "tools"
        return
        
    if state["mode"] == "field":
        state["mode"] = "tools"
        state["tool_cursor"] = state["selected_tool"]
    else:
        state["mode"] = "field"

def button_b(state):  #장비 고르기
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
        c = state["crop_seed"]
        if crop_unlocked(state, c):  #해금 안 한 작물 선택 못하게 함
            state["selected_crop"] = c
            state["mode"] = "field"

    elif state["mode"] == "store":
        pass

    else:
        row, col = state["cursor"]
        tool = state["selected_tool"]
        
        if tool == 0:  #땅 갈아엎음
            if state["ground"][row][col] == config.G_NONE:
                state["ground"][row][col] = config.G_TILLED
        
        elif tool == 1:  #땅에 씨앗 씸기
            c = state["selected_crop"]
            if state["ground"][row][col] == config.G_TILLED and state["seed"][c] > 0:
                state["ground"][row][col] = config.G_SEED
                state["crop"][row][col] = c
                state["seed"][c] = state["seed"][c] - 1

        elif tool == 2:
            if state["ground"][row][col] == config.G_SEED:
                state["watering"][row][col] = True

def next_day(state): #침대버튼, 다음날 이동
    for row in range(config.GRID_E):
        for col in range(config.GRID_E):
            tile = state["ground"][row][col]
            if tile == config.G_TILLED:
                state["ground"][row][col] = config.G_NONE
            elif tile == config.G_SEED and state["watering"][row][col]:  
                state["harvest"][row][col] += 1 #작물 판매금 추가. 
                c = state["crop"][row][col] 
                if state["harvest"][row][col] >= config.CROP_DAYS[c]:
                    state["money"] += config.CROP_PRICE[c]
                    state["ground"][row][col] = config.G_NONE
                    state["crop"][row][col] = None
                    state["harvest"][row][col] = 0
            state["watering"][row][col] = False #다음 날로 이동하면 물 다시 줘야하는 상태(씨앗 심은 상태까진 유지)
    state["day_n"] += 1