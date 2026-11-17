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
        "sprinkler": 0,   #스프링클러 없는 상태.
        "ground": [[config.G_NONE] * config.GRID_E for _ in range(config.GRID_E)], #땅 
    }

def last_tool(state):    # 스프링클러 구매 했으면 마지막 칸 장비가 스프링클러, 미구매시 물뿌리개임. 
    if state["sprinkler"] > 0:
        return 3
    return 2 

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
    else:
        t = state["tool_cursor"]
        if t <= 3:
            if key == "left":
                t = max(t - 1, 0)
            elif key == "right":
                 if t == last_tool(state):
                    t = 4
                 else: 
                    t = t + 1

        else:     # 오른쪽 칸 조작
            if key == "up":     
                t = 4
            elif key == "down":
                t = 5
            elif key == "left":
                t = last_tool(state)
        state["tool_cursor"] = t

def button_a(state):  #밭 / 장비창 전환
    if state["mode"] == "field":
        state["mode"] = "tools"
        state["tool_cursor"] = state["selected_tool"]
    else:
        state["mode"] = "field"

def button_b(state):  #장비 고르기
    if state["mode"] == "tools":
        t = state["tool_cursor"]
        if t <= 3:
            state["selected_tool"] = t  #초록 테두리 옮김
            state["mode"] = "field"
    else:
        row, col = state["cursor"]
        tool = state["selected_tool"]
        if tool == 0:
            if state["ground"][row][col] == config.G_NONE:
                state["ground"][row][col] = config.G_TILLED