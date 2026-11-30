W, H = 1280, 628
PX = [56, 648]; PY = [14, 322]; PW, PH = 576, 292
SLOT_W, SLOT_H = 136, 230
KNOB = 132; FADER_W, FADER_H = 100, 156; BTN_W, BTN_H = 76, 56; SEG_W, SEG_H, SEG_GAP = 120, 34, 4
def panel_rect(r): return PX[r % 2], PY[r // 2], PW, PH
def slot_xy(r, c): px, py, _, _ = panel_rect(r); return px + 16 + c * SLOT_W, py + 34
# offsets of each element inside a slot (shared by the generator, the art and the previews)
KNOB_OFF = ((SLOT_W - KNOB) // 2, 12)
FADER_OFF = ((SLOT_W - FADER_W) // 2 - 10, 6)
BTN_OFF = ((SLOT_W - BTN_W) // 2, 54)
def seg_off(n, j): tot = n * SEG_H + (n - 1) * SEG_GAP; return ((SLOT_W - SEG_W) // 2, 6 + (156 - tot) // 2 + j * (SEG_H + SEG_GAP))
NAME_Y, VALUE_Y = 164, 190      # label boxes (top y, height 24 each) inside a slot
FRAMES = 100   # film-strip frames (keeps every strip under the 16384 px texture limit)
