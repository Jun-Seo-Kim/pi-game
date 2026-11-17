import config
import display

disp = display.init_lcd()
img = display.field_display(config.GRID_S, 0, 50000, 1, None, 0, 1)
disp.image(img)
