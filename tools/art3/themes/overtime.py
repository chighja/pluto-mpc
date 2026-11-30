import sys; sys.path.insert(0, "/home/claude/work/art3")
import pro
from lib import *
NAME = "Overtime"
STYLE = dict(background="ff0e0f12", accent="ff2a6ed0", text="ffece6d6", muted="ff96a0b2")
NAME_RGB, VAL_RGB = (236, 230, 214), (150, 160, 178)
def knob(bipolar=False): return pro.knob_strip()
def fader(): return pro.fader_strip_v()
def button(state): return pro.led_button(state)
def seg(state, label): return pro.seg_v(state, label)
def bg(titles, used, kinds):
    b = pro.panel_bg(titles, used)
    for r in range(4):
        pass
    return b

_bg0 = bg
def bg(titles, used, kinds):
    b = _bg0(titles, used, kinds).convert('RGBA'); small_logo(b, used, (236, 230, 214), 11, (20, 21, 25)); return b
