#밭 설정
GRID_S = 3 #3x3 시작 크기
GRID_E = 6 #6x6 최대 크기

#땅 상태 설정
G_NONE = 0
G_TILLED = 1
G_SEED = 2

#작물 수확 기간, 판매값
CROP_DAYS = [2, 3, 4, 5]    
CROP_PRICE = [50, 140, 400, 1200] #직접 해보면서 수정하기

CROP_UNLOCK = [3, 4, 5, 6] #밭 구매에 따라서 작물 상점에 해제

#상점, 직접 해보면서 변경하기. 
SEED_PRICE = [20, 50, 120, 360]
GRID_PRICE = [500, 1200, 5000]
BUCKET_PRICE = [600, 2000, 7000]