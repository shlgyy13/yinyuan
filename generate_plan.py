#!/usr/bin/env python3
"""Recreate 商城路901弄16号502室 floor plan as a 1:1 millimetre DXF."""

from __future__ import annotations

from pathlib import Path

import ezdxf
from ezdxf import colors
from ezdxf.enums import TextEntityAlignment

ROOT = Path(__file__).resolve().parent
DXF_PATH = ROOT / "output" / "shangchenglu_901_16_502.dxf"

PLOT_SCALE = 60.0

W_EXT = 240.0
W_MID = 210.0
W_INT = 200.0

L_W = 3070.0
L_TOP = 880.0
L_H = 3950.0
R_W = 3100.0
LOW_L_H = 2260.0
LOW_R_H = 1920.0

KIT_INSET = 1600.0
KIT_W = 1470.0
LR_INSET = 920.0
COL_DEPTH = 240.0
LEFT_DOOR_X = 2190.0
LEFT_DOOR_W = 810.0
RIGHT_DOOR_X = 80.0
RIGHT_DOOR_W = 830.0
KIT_OPEN_H = 190.0
KIT_OPEN_FROM_TOP = 880.0
COUNTER_L = 760.0
COUNTER_D = 200.0
BOTTOM_WIN_X = 840.0
BOTTOM_WIN_W = 800.0
BUMP_W = 140.0
BUMP_H = 240.0

Y_STEP = -L_TOP
Y_MAIN_BOT = -(L_TOP + L_H)
Y_LOW_TOP = Y_MAIN_BOT - W_MID
Y_KIT_BOT = Y_LOW_TOP - LOW_L_H
Y_LR_BOT = Y_LOW_TOP - LOW_R_H

X_PART_R = L_W + W_EXT
X_R_R = X_PART_R + R_W
X_KIT_L = KIT_INSET
X_KIT_R = X_KIT_L + KIT_W
X_LR_L = X_PART_R + LR_INSET
X_LR_R = X_R_R


def p(mm_on_paper: float) -> float:
    return mm_on_paper * PLOT_SCALE


def add_layers(doc) -> None:
    specs = {
        "WALL": colors.WHITE,
        "WINDOW": colors.CYAN,
        "DIM": colors.YELLOW,
        "TEXT": colors.WHITE,
        "TITLE": colors.WHITE,
        "ELEV": colors.GREEN,
        "LOGO": colors.WHITE,
        "COMPANY": colors.RED,
        "FIXTURE": 8,
        "SHEET": colors.YELLOW,
    }
    for name, color in specs.items():
        if name not in doc.layers:
            doc.layers.add(name, color=color)


def add_styles(doc) -> None:
    if "CN" not in doc.styles:
        doc.styles.add("CN", font="simsun.ttc")
    doc.header["$INSUNITS"] = 4
    doc.header["$MEASUREMENT"] = 1
    doc.header["$LUNITS"] = 2
    doc.header["$LUPREC"] = 0
    doc.header["$DIMLFAC"] = 1.0
    if "PLAN" not in doc.dimstyles:
        doc.dimstyles.add("PLAN")
    ds = doc.dimstyles.get("PLAN")
    ds.dxf.dimlfac = 1.0
    ds.dxf.dimscale = 1.0
    ds.dxf.dimtxt = p(2.0)
    ds.dxf.dimasz = p(1.4)
    ds.dxf.dimexe = p(1.0)
    ds.dxf.dimexo = p(0.6)
    ds.dxf.dimgap = p(0.5)
    ds.dxf.dimdec = 0
    ds.dxf.dimzin = 8
    ds.dxf.dimtad = 1
    ds.dxf.dimtih = 0
    ds.dxf.dimtoh = 0
    ds.dxf.dimclrd = colors.YELLOW
    ds.dxf.dimclre = colors.YELLOW
    ds.dxf.dimclrt = colors.YELLOW
    ds.dxf.dimtxsty = "CN"


def line(msp, a, b, layer="WALL"):
    msp.add_line(a, b, dxfattribs={"layer": layer})


def rect(msp, x1, y1, x2, y2, layer="WALL"):
    xa, xb = sorted((x1, x2))
    ya, yb = sorted((y1, y2))
    msp.add_lwpolyline(
        [(xa, ya), (xb, ya), (xb, yb), (xa, yb)],
        close=True,
        dxfattribs={"layer": layer},
    )


def text(msp, content, insert, height, layer="TEXT", align="LEFT", rotation=0, color=None):
    attribs = {"layer": layer, "style": "CN", "height": height, "rotation": rotation}
    if color is not None:
        attribs["color"] = color
    entity = msp.add_text(content, dxfattribs=attribs)
    align_map = {
        "LEFT": TextEntityAlignment.LEFT,
        "CENTER": TextEntityAlignment.CENTER,
        "RIGHT": TextEntityAlignment.RIGHT,
        "MIDDLE": TextEntityAlignment.MIDDLE_CENTER,
        "MIDLEFT": TextEntityAlignment.MIDDLE_LEFT,
    }
    entity.set_placement(insert, align=align_map.get(align, TextEntityAlignment.LEFT))
    return entity


def h_wall(msp, x1, x2, y_room, thickness, outward, openings=None):
    """Horizontal wall. y_room is the room-side face."""
    openings = openings or []
    x1, x2 = sorted((x1, x2))
    y_out = y_room + outward * thickness
    ya, yb = sorted((y_room, y_out))
    line(msp, (x1, y_out), (x2, y_out))
    line(msp, (x1, ya), (x1, yb))
    line(msp, (x2, ya), (x2, yb))
    cursor = x1
    for ox, ow in sorted(openings):
        if ox > cursor:
            line(msp, (cursor, y_room), (ox, y_room))
        line(msp, (ox, ya), (ox, yb))
        line(msp, (ox + ow, ya), (ox + ow, yb))
        cursor = ox + ow
    if cursor < x2:
        line(msp, (cursor, y_room), (x2, y_room))


def v_wall(msp, y1, y2, x_room, thickness, outward, openings=None):
    """Vertical wall. x_room is the room-side face."""
    openings = openings or []
    y1, y2 = sorted((y1, y2))
    x_out = x_room + outward * thickness
    xa, xb = sorted((x_room, x_out))
    line(msp, (x_out, y1), (x_out, y2))
    line(msp, (xa, y1), (xb, y1))
    line(msp, (xa, y2), (xb, y2))
    cursor = y1
    for oy, oh in sorted(openings):
        if oy > cursor:
            line(msp, (x_room, cursor), (x_room, oy))
        line(msp, (xa, oy), (xb, oy))
        line(msp, (xa, oy + oh), (xb, oy + oh))
        cursor = oy + oh
    if cursor < y2:
        line(msp, (x_room, cursor), (x_room, y2))


def window_h(msp, x, width, y_a, y_b, n=3):
    ya, yb = sorted((y_a, y_b))
    for i in range(n):
        y = ya + (yb - ya) * (i + 1) / (n + 1)
        line(msp, (x, y), (x + width, y), "WINDOW")


def window_v(msp, y, height, x_a, x_b, n=3):
    xa, xb = sorted((x_a, x_b))
    for i in range(n):
        x = xa + (xb - xa) * (i + 1) / (n + 1)
        line(msp, (x, y), (x, y + height), "WINDOW")


def add_dim(msp, p1, p2, base, angle=0):
    override = {
        "dimtxt": p(2.0),
        "dimasz": p(1.4),
        "dimexe": p(1.0),
        "dimexo": p(0.6),
        "dimgap": p(0.5),
        "dimdec": 0,
        "dimzin": 8,
        "dimtad": 1,
        "dimtih": 0,
        "dimtoh": 0,
        "dimclrd": colors.YELLOW,
        "dimclre": colors.YELLOW,
        "dimclrt": colors.YELLOW,
        "dimtxsty": "CN",
        "dimlfac": 1.0,
        "dimscale": 1.0,
    }
    dim = msp.add_linear_dim(
        base=base,
        p1=p1,
        p2=p2,
        angle=angle,
        dimstyle="PLAN",
        override=override,
        dxfattribs={"layer": "DIM"},
    )
    dim.render()


def draw_plan(msp) -> None:
    # Left room north wall with 2300 window.
    h_wall(msp, -W_EXT, L_W + W_EXT, 0.0, W_EXT, +1, openings=[(400.0, 2300.0)])
    window_h(msp, 400.0, 2300.0, 0.0, W_EXT, 3)
    # Close the north-east wall corner around the L-shaped window.
    line(msp, (L_W, 0.0), (L_W, W_EXT))
    line(msp, (L_W + W_EXT, 0.0), (L_W + W_EXT, W_EXT))

    # Left room west wall.
    v_wall(msp, Y_MAIN_BOT, 0.0, 0.0, W_EXT, -1)

    # Left room east wall / partition, corner window down the 880 zone.
    v_wall(msp, Y_MAIN_BOT, 0.0, L_W, W_EXT, +1, openings=[(Y_STEP, L_TOP)])
    window_v(msp, Y_STEP, L_TOP, L_W, L_W + W_EXT, 3)
    # Corner turn of the L-shaped window.
    for i in range(3):
        t = (i + 1) / 4.0
        line(msp, (2700.0, W_EXT * t), (L_W + W_EXT * t, W_EXT * t), "WINDOW")
        line(msp, (L_W + W_EXT * t, W_EXT * t), (L_W + W_EXT * t, Y_STEP), "WINDOW")

    # Columns at the 880 step.
    rect(msp, 0.0, Y_STEP - COL_DEPTH, 400.0, Y_STEP)
    rect(msp, L_W - 370.0, Y_STEP - COL_DEPTH, L_W, Y_STEP)

    # Left room south wall with door.
    h_wall(msp, -W_EXT, L_W + W_EXT, Y_MAIN_BOT, W_MID, -1, openings=[(LEFT_DOOR_X, LEFT_DOOR_W)])

    # Right room north wall with 1450 window.
    h_wall(
        msp,
        X_PART_R,
        X_R_R + W_EXT,
        Y_STEP,
        W_EXT,
        +1,
        openings=[(X_PART_R + 890.0, 1450.0)],
    )
    window_h(msp, X_PART_R + 890.0, 1450.0, Y_STEP, Y_STEP + W_EXT, 3)

    # Right room inner west face and east exterior wall.
    line(msp, (X_PART_R, Y_MAIN_BOT), (X_PART_R, Y_STEP))
    v_wall(msp, Y_MAIN_BOT, Y_STEP, X_R_R, W_EXT, +1)

    # Right room south wall with door.
    h_wall(
        msp,
        X_PART_R,
        X_R_R + W_EXT,
        Y_MAIN_BOT,
        W_MID,
        -1,
        openings=[(X_PART_R + RIGHT_DOOR_X, RIGHT_DOOR_W)],
    )

    # Kitchen.
    h_wall(msp, X_KIT_L - W_EXT, X_KIT_R + W_INT, Y_LOW_TOP, W_MID, +1)
    open_y = Y_LOW_TOP - KIT_OPEN_FROM_TOP - KIT_OPEN_H
    v_wall(
        msp,
        Y_KIT_BOT,
        Y_LOW_TOP,
        X_KIT_L,
        W_EXT,
        -1,
        openings=[(open_y, KIT_OPEN_H)],
    )
    v_wall(msp, Y_KIT_BOT, Y_LOW_TOP, X_KIT_R, W_INT, +1)
    h_wall(msp, X_KIT_L - W_EXT, X_KIT_R + W_INT, Y_KIT_BOT, W_EXT, -1)
    rect(
        msp,
        X_KIT_R + W_INT,
        Y_KIT_BOT - W_EXT,
        X_KIT_R + W_INT + BUMP_W,
        Y_KIT_BOT - W_EXT + BUMP_H,
    )

    # Counter, sinks, drain.
    rect(msp, X_KIT_L, Y_KIT_BOT, X_KIT_L + COUNTER_L, Y_KIT_BOT + COUNTER_D, "FIXTURE")
    rect(msp, X_KIT_L + 70, Y_KIT_BOT + 35, X_KIT_L + 270, Y_KIT_BOT + 165, "FIXTURE")
    rect(msp, X_KIT_L + 330, Y_KIT_BOT + 35, X_KIT_L + 530, Y_KIT_BOT + 165, "FIXTURE")
    drain = (X_KIT_L + 1010.0, Y_LOW_TOP - 1810.0)
    msp.add_circle(drain, 70.0, dxfattribs={"layer": "FIXTURE"})
    line(msp, (drain[0] - 70, drain[1]), (drain[0] + 70, drain[1]), "FIXTURE")
    line(msp, (drain[0], drain[1] - 70), (drain[0], drain[1] + 70), "FIXTURE")

    # Lower-right room.
    h_wall(msp, X_LR_L - W_INT, X_R_R + W_EXT, Y_LOW_TOP, W_MID, +1)
    v_wall(msp, Y_LR_BOT, Y_LOW_TOP, X_LR_L, W_INT, -1)
    v_wall(msp, Y_LR_BOT, Y_LOW_TOP, X_R_R, W_EXT, +1)
    h_wall(
        msp,
        X_LR_L - W_INT,
        X_R_R + W_EXT,
        Y_LR_BOT,
        W_EXT,
        -1,
        openings=[(X_LR_L + BOTTOM_WIN_X, BOTTOM_WIN_W)],
    )
    window_h(msp, X_LR_L + BOTTOM_WIN_X, BOTTOM_WIN_W, Y_LR_BOT - W_EXT, Y_LR_BOT, 2)

    fy = Y_LOW_TOP - 1540.0
    rect(msp, X_R_R - 110.0, fy - 110.0, X_R_R - 10.0, fy - 10.0, "FIXTURE")
    line(msp, (X_R_R - 110.0, fy - 110.0), (X_R_R - 10.0, fy - 10.0), "FIXTURE")
    line(msp, (X_R_R - 110.0, fy - 10.0), (X_R_R - 10.0, fy - 110.0), "FIXTURE")

    # Window tags, placed inside rooms so they stay clear of dimensions.
    text(msp, "CH1600", (1550, -280), p(2.2), "WINDOW", "CENTER", color=colors.YELLOW)
    text(msp, "LD970", (1550, -460), p(2.2), "WINDOW", "CENTER", color=colors.YELLOW)
    text(msp, "CH1400", (X_PART_R + 1550, Y_STEP - 280), p(2.2), "WINDOW", "CENTER", color=colors.YELLOW)
    text(msp, "LD1020", (X_PART_R + 1550, Y_STEP - 460), p(2.2), "WINDOW", "CENTER", color=colors.YELLOW)
    text(
        msp,
        "CH1130",
        (X_LR_L + BOTTOM_WIN_X + BOTTOM_WIN_W / 2, Y_LR_BOT + 280),
        p(2.2),
        "WINDOW",
        "CENTER",
        color=colors.YELLOW,
    )
    text(
        msp,
        "LD1170",
        (X_LR_L + BOTTOM_WIN_X + BOTTOM_WIN_W / 2, Y_LR_BOT + 120),
        p(2.2),
        "WINDOW",
        "CENTER",
        color=colors.YELLOW,
    )


def draw_dimensions(msp) -> None:
    top = W_EXT
    add_dim(msp, (0, top), (L_W, top), (0, top + p(16)))
    add_dim(msp, (0, top), (400, top), (0, top + p(8)))
    add_dim(msp, (400, top), (2700, top), (400, top + p(8)))
    add_dim(msp, (2700, top), (L_W, top), (2700, top + p(8)))

    add_dim(msp, (X_PART_R, Y_STEP + W_EXT), (X_R_R, Y_STEP + W_EXT), (X_PART_R, top + p(16)))
    add_dim(msp, (X_PART_R, Y_STEP + W_EXT), (X_PART_R + 890, Y_STEP + W_EXT), (X_PART_R, top + p(8)))
    add_dim(
        msp,
        (X_PART_R + 890, Y_STEP + W_EXT),
        (X_PART_R + 2340, Y_STEP + W_EXT),
        (X_PART_R + 890, top + p(8)),
    )
    add_dim(
        msp,
        (X_PART_R + 2340, Y_STEP + W_EXT),
        (X_R_R, Y_STEP + W_EXT),
        (X_PART_R + 2340, top + p(8)),
    )

    left_outer = -W_EXT - p(20)
    left_inner = -W_EXT - p(10)
    add_dim(msp, (-W_EXT, 0), (-W_EXT, Y_STEP), (left_outer, 0), angle=90)
    add_dim(msp, (-W_EXT, Y_STEP), (-W_EXT, Y_MAIN_BOT), (left_outer, Y_STEP), angle=90)
    add_dim(msp, (-W_EXT, Y_LOW_TOP), (-W_EXT, Y_KIT_BOT), (left_outer, Y_LOW_TOP), angle=90)

    add_dim(msp, (0, 0), (0, Y_STEP), (left_inner, 0), angle=90)
    add_dim(msp, (0, Y_STEP), (0, Y_MAIN_BOT), (left_inner, Y_STEP), angle=90)
    add_dim(msp, (left_inner + p(2), Y_LOW_TOP), (left_inner + p(2), Y_LOW_TOP - 880), (left_inner, Y_LOW_TOP), angle=90)
    add_dim(
        msp,
        (left_inner + p(2), Y_LOW_TOP - 880),
        (left_inner + p(2), Y_LOW_TOP - 1070),
        (left_inner, Y_LOW_TOP - 880),
        angle=90,
    )
    add_dim(
        msp,
        (left_inner + p(2), Y_LOW_TOP - 1070),
        (left_inner + p(2), Y_KIT_BOT),
        (left_inner, Y_LOW_TOP - 1070),
        angle=90,
    )

    right_inner = X_R_R + W_EXT + p(10)
    right_outer = X_R_R + W_EXT + p(20)
    add_dim(msp, (X_R_R, Y_STEP), (X_R_R, Y_MAIN_BOT), (right_inner, Y_STEP), angle=90)
    add_dim(msp, (X_R_R, Y_LOW_TOP), (X_R_R, Y_LR_BOT), (right_inner, Y_LOW_TOP), angle=90)
    add_dim(msp, (X_R_R + W_EXT, Y_STEP), (X_R_R + W_EXT, Y_LR_BOT), (right_outer, Y_STEP), angle=90)


def draw_elevation(msp) -> None:
    ox, oy = -W_EXT - p(42), W_EXT + p(26)
    s = p(5.5)
    msp.add_lwpolyline(
        [(ox - s, oy), (ox + s, oy), (ox, oy - s * 1.35)],
        close=True,
        dxfattribs={"layer": "ELEV"},
    )
    line(msp, (ox + s, oy), (ox + p(16), oy), "ELEV")
    text(msp, "2590", (ox + p(1.5), oy + p(2.2)), p(5.2), "ELEV", "LEFT", color=colors.GREEN)


def draw_logo(msp, cx, cy, r) -> None:
    msp.add_circle((cx, cy), r, dxfattribs={"layer": "LOGO"})
    msp.add_circle((cx, cy), r * 0.90, dxfattribs={"layer": "LOGO"})
    s = r * 0.52
    line(msp, (cx - s * 0.72, cy + s * 0.62), (cx - s * 0.05, cy - s * 0.10), "LOGO")
    line(msp, (cx + s * 0.55, cy + s * 0.62), (cx - s * 0.05, cy - s * 0.10), "LOGO")
    line(msp, (cx - s * 0.05, cy - s * 0.10), (cx - s * 0.05, cy - s * 0.78), "LOGO")
    line(msp, (cx - s * 0.05, cy - s * 0.78), (cx - s * 0.38, cy - s * 0.50), "LOGO")
    line(msp, (cx + s * 0.08, cy + s * 0.18), (cx + s * 0.48, cy + s * 0.18), "LOGO")
    line(msp, (cx + s * 0.48, cy + s * 0.18), (cx + s * 0.48, cy - s * 0.48), "LOGO")
    line(msp, (cx + s * 0.48, cy - s * 0.48), (cx + s * 0.10, cy - s * 0.78), "LOGO")
    msp.add_circle((cx + s * 0.02, cy + s * 0.78), r * 0.055, dxfattribs={"layer": "LOGO"})


def draw_sheet(msp) -> None:
    left = -W_EXT - p(58)
    right = X_R_R + W_EXT + p(32)
    top = W_EXT + p(36)
    bottom = Y_KIT_BOT - W_EXT - p(16)
    title_w = p(82)
    sheet_right = right + title_w
    rect(msp, left, bottom, sheet_right, top, "SHEET")

    tx0, tx1 = right, sheet_right
    line(msp, (tx0, bottom), (tx0, top), "TITLE")

    logo_bottom = top - p(48)
    line(msp, (tx0, logo_bottom), (tx1, logo_bottom), "TITLE")
    draw_logo(msp, (tx0 + tx1) / 2.0, top - p(22), p(13))
    text(msp, "居 云 企 业", ((tx0 + tx1) / 2.0, logo_bottom + p(7)), p(6.0), "COMPANY", "CENTER", color=colors.RED)
    line(msp, (tx0 + p(8), logo_bottom + p(4.2)), (tx1 - p(8), logo_bottom + p(4.2)), "COMPANY")

    notes = [
        "MEMO",
        "备注:",
        "这份图纸和设计版权所有，如果没有",
        "设计师的书面许可，任何部门不得翻印。",
        "这张图纸要参考合同的详细说明和条件",
        "及主要设计方案，结构方案和其他相关",
        "图纸研读。此间发现任何差异，立即",
        "通知设计师。",
        "最后一份审定图将不显示已被修改部分，",
        "此图只有加盖设计部设计专用章后方",
        "能生效。",
        "此图的标注尺寸以现场实际尺寸为准。",
    ]
    y = logo_bottom - p(5.5)
    for i, row in enumerate(notes):
        text(msp, row, (tx0 + p(3.0), y), p(1.7) if i else p(2.0), "TITLE", "LEFT")
        y -= p(2.7)

    y -= p(1.2)
    line(msp, (tx0, y), (tx1, y), "TITLE")
    text(msp, "工程名称", (tx0 + p(3.0), y - p(2.6)), p(1.9), "TITLE", "LEFT")
    text(msp, "PROJECT", (tx0 + p(3.0), y - p(5.0)), p(1.5), "TITLE", "LEFT")
    text(msp, "商城路901弄16号502室", (tx0 + p(20), y - p(3.8)), p(2.8), "TITLE", "LEFT")
    y -= p(6.4)
    line(msp, (tx0, y), (tx1, y), "TITLE")

    rows = [
        ("方案", "PLAN", "PLAN"),
        ("设计", "DESIGNER", ""),
        ("制图", "DRAWER", ""),
        ("校对", "DRAWER", ""),
        ("审核", "DRAWER", ""),
        ("项目设计师", "PROJECT DESIGNER", ""),
        ("总设计师", "CHIEF DESIGNER", ""),
        ("比例", "SCALE", "1:60"),
    ]
    remain = y - bottom
    row_h = remain / len(rows)
    for cn, en, extra in rows:
        y -= row_h
        line(msp, (tx0, y), (tx1, y), "TITLE")
        text(msp, cn, (tx0 + p(3.2), y + row_h * 0.58), p(2.3), "TITLE", "LEFT")
        text(msp, en, (tx0 + p(3.2), y + row_h * 0.22), p(1.6), "TITLE", "LEFT")
        if extra:
            text(msp, extra, (tx0 + p(24), y + row_h * 0.38), p(2.8), "TITLE", "LEFT")


def build() -> Path:
    DXF_PATH.parent.mkdir(parents=True, exist_ok=True)
    doc = ezdxf.new("R2018", setup=True)
    add_layers(doc)
    add_styles(doc)
    msp = doc.modelspace()
    draw_plan(msp)
    draw_dimensions(msp)
    draw_elevation(msp)
    draw_sheet(msp)
    doc.saveas(DXF_PATH)
    return DXF_PATH


if __name__ == "__main__":
    print(build())
