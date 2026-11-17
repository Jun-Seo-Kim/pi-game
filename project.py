import config
import display

disp = display.init_lcd()
img = display.field_display(config.GRID_S)
disp.image(img)
