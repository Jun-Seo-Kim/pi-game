#밭 설정
GRID_S = 3 #3x3 시작 크기
GRID_E = 6 #6x6 최대 크기

#땅 상태 설정
G_NONE = 0
G_TILLED = 1
G_SEED = 2

#작물 수확 기간, 판매값
CROP_DAYS = [1, 2, 3, 4]    
CROP_PRICE = [50, 200, 500, 1500] #직접 해보면서 수정하기

CROP_UNLOCK = [3, 4, 5, 6] #밭 구매에 따라서 작물 상점에 해제

#상점, 직접 해보면서 변경하기. 
SEED_PRICE = [20, 50, 120, 360]
GRID_PRICE = [500, 3500, 15000]
BUCKET_PRICE = [1000, 6000, 18000]

#씨뿌리기 노가다 줄이기
SEED_SPREAD = [1, 2, 3, 6]

#무수익 방지
IDLE_PRICE = 2

#양동이 뿌리기 제한 횟수
BUCKET_LIMIT = 1