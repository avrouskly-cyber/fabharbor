#!/usr/bin/env python3
"""True-3D rebuild batch 2: AHT20 + AM312 (泉 spot-check 2026-12-27:
'3d不是3d,只是把电子器件平铺了') + same-class flat small sensor
breakouts. Every part gets real board thickness, raised devices
(chip/can/dome/grille), pins or plated holes — no photo plane.

AM312 dims from HC-SR312(AM312) datasheet PDF supplied by 泉
(cdn-shop.adafruit.com/product-files/4871/4871_C15784.pdf):
PCB 10x8mm, VCC/VOUT/GND, DC 2.7-12V, delay 2s, <=100deg cone 3-5m,
small Fresnel lens. Card photo: lens dia ~12mm, total ~27mm w/ pins.
AHT20 from card photo (DFRobot black board, VCC/GND/SCL/SDA holes,
metal-cap sensor in isolation slots, 2 gold mounting holes);
board size is typical-variant estimate, labelled as such.
Other boards: typical breakout variants, labelled estimate.
"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from glbkit import Mesh, BASE_MATS, pcb_texture, chip_texture, write_glb
from builders_param import H, mats, header_pins

ROOT = os.path.join(os.path.dirname(__file__), '..')
TY = 0.8  # top of 1.6mm board

def board(m, W, L, labels, base, holes=(), edge=None, px=26):
    top = pcb_texture(W, L, base=base, labels=labels, holes=list(holes),
                      traces_seed=hash((W, L, base)) % 999, px_per_mm=px)
    bot = pcb_texture(W, L, base=tuple(int(c*0.78) for c in base),
                      holes=list(holes), traces_seed=9, px_per_mm=px)
    e = edge or tuple(min(1, c/255*0.75) for c in base) + (1,)
    mm = mats({'pcb_top': {'tex': 0, 'rough': 0.5, 'metal': 0.05},
               'pcb_bot': {'tex': 1, 'rough': 0.55, 'metal': 0.05},
               'pcb_edge': {'color': list(e), 'rough': 0.6, 'metal': 0},
               'fresnel': {'color': [0.94, 0.95, 0.93, 1], 'rough': 0.32, 'metal': 0},
               'chip_top': {'tex': 2, 'rough': 0.45, 'metal': 0.15}})
    m.rounded_prism('pcb_top', 'pcb_bot', 'pcb_edge', W, L, 1.6, 1.0)
    return mm, [top, bot]

def passive(m, x, z, mat='passive', dx=1.6, dz=0.85, h=0.85):
    m.box(mat, x, TY+h/2, z, dx, h, dz)
    m.box('silver', x-dx/2-0.16, TY+h*0.35, z, 0.34, h*0.7, dz)
    m.box('silver', x+dx/2+0.16, TY+h*0.35, z, 0.34, h*0.7, dz)

def cap(m, x, z):
    passive(m, x, z, 'cap_tan', 1.8, 1.1, 1.0)

def led(m, x, z, mat='led_red'):
    m.box(mat, x, TY+0.45, z, 1.6, 0.9, 0.9)
    m.box('silver', x-0.95, TY+0.3, z, 0.35, 0.5, 0.9)
    m.box('silver', x+0.95, TY+0.3, z, 0.35, 0.5, 0.9)

def qfn(m, x, z, dx, dz, h=0.9, mat='chip_top'):
    m.box(mat, x, TY+h/2, z, dx, h, dz)
    m.cyl('silver', x-dx/2+0.7, TY+h+0.03, z-dz/2+0.7, 0.32, 0.06, 10)

def soic(m, x, z, n=4, dx=3.9, dz=4.9, h=1.4):
    m.box('chip_top', x, TY+h/2, z, dx, h, dz)
    for i in range(n):
        zz = z - dz/2 + (i+0.5)*dz/n
        m.box('silver', x-dx/2-0.35, TY+0.25, zz, 0.8, 0.25, 0.42)
        m.box('silver', x+dx/2+0.35, TY+0.25, zz, 0.8, 0.25, 0.42)

def sot23(m, x, z):
    m.box('black_plastic', x, TY+0.55, z, 2.9, 1.1, 1.6)
    for dx, dz in ((-0.95, 1.05), (0.95, 1.05), (0, -1.05)):
        m.box('silver', x+dx, TY+0.18, z+dz, 0.45, 0.22, 0.6)

def plated_holes(m, xs, z, r=0.55):
    for x in xs:
        m.cyl('gold', x, TY+0.04, z, r+0.45, 0.1, 16)
        m.cyl('hole', x, 0, z, r, 1.72, 14, cap=False)
        m.cyl('gold', x, -TY-0.04, z, r+0.45, 0.1, 16)

def mount_holes(m, pts, r=1.6):
    for x, z in pts:
        m.cyl('gold', x, TY+0.05, z, r+0.9, 0.12, 20)
        m.cyl('hole', x, 0, z, r, 1.74, 18, cap=False)

def pins_up(m, labels, z, hot, desc, pin_len=6.5):
    n = len(labels)
    xs = [-(n-1)*2.54/2 + i*2.54 for i in range(n)]
    header_pins(m, xs, z, y_top=TY, pin_len=pin_len)
    H(hot, 'pins', f"{n} 针接口 {' / '.join(labels)}", desc, 0, 11, z)
    return xs

def pin_labels(labels, z, dy=-3.6, size=1.6):
    n = len(labels)
    return [(-(n-1)*2.54/2 + i*2.54, z+dy, t, size, 90)
            for i, t in enumerate(labels)]

def dome(m, mat, cx, cy, cz, r, h_scale=0.82, seg=36, rings=10):
    """Hemisphere-ish lathe (Fresnel lens), base at cy."""
    tris, norms = [], []
    def pt(a, t):  # t: 0 top .. pi/2 rim
        rr = r*math.sin(t)
        return (cx+rr*math.cos(a), cy+r*h_scale*math.cos(t), cz+rr*math.sin(a))
    for i in range(seg):
        a0, a1 = 2*math.pi*i/seg, 2*math.pi*(i+1)/seg
        for j in range(rings):
            t0, t1 = (math.pi/2)*j/rings, (math.pi/2)*(j+1)/rings
            quad = [pt(a0, t0), pt(a1, t0), pt(a1, t1), pt(a0, t1)]
            for tri in ((quad[0], quad[2], quad[1]), (quad[0], quad[3], quad[2])):
                tris.append(tri)
                # outward normal approx from centre axis point
                c = [sum(p[k] for p in tri)/3 for k in range(3)]
                n = (c[0]-cx, (c[1]-cy)/max(h_scale, 0.01), c[2]-cz)
                ln = math.sqrt(sum(v*v for v in n)) or 1
                norms.append(tuple(v/ln for v in n))
    m.add_tris(mat, tris, norms)

# ---------------------------------------------------------------- AHT20
def aht20():
    W, L = 20.5, 30.0; m = Mesh(); hot = []
    pl = ['VCC', 'GND', 'SCL', 'SDA']
    xs = [-(len(pl)-1)*2.54/2 + i*2.54 for i in range(len(pl))]
    labels = [(x, L/2-6.2, t, 1.7, 90) for x, t in zip(xs, pl)] + [
        (0, -11.5, 'Temp & Hum', 2.0, 0), (0, -8.6, 'Sensor AHT20', 2.0, 0),
        (-6.5, 8, 'DFRobot-style', 1.3, 90)]
    mh = [(-7.6, 11.8), (7.6, -11.8)]
    mm, tex = board(m, W, L, labels, (22, 22, 25),
                    holes=[(x, L/2-2.6, 0.55) for x in xs] +
                          [(x, z, 1.6) for x, z in mh])
    # isolation slots around sensor (dark recessed grooves, real geometry)
    for x, z, dx, dz in ((-5.6, -1, 1.6, 11), (5.6, -1, 1.6, 11),
                         (0, -6.2, 9.6, 1.6), (0, 4.2, 9.6, 1.6)):
        m.box('hole', x, TY-0.42, z, dx, 0.84, dz)
    H(hot, 'slots', '隔热开槽', '传感器四周开槽隔离板上热量，测温不被稳压/走线烘偏；焊接时勿让锡桥连通槽两侧。', -5.6, 4, -1)
    # AHT20 metal-cap sensor, raised, with vent hole
    m.box('silver', 0, TY+0.65, -1, 5.2, 1.3, 5.2)
    m.box('steel_dark', 0, TY+1.35, -1, 4.4, 0.18, 4.4)
    m.cyl('hole', 0, TY+1.48, -1, 0.75, 0.14, 14)
    for i in range(4):
        m.box('gold', -1.9+i*1.27, TY+0.22, -4.05, 0.7, 0.44, 0.9)
        m.box('gold', -1.9+i*1.27, TY+0.22, 2.05, 0.7, 0.44, 0.9)
    H(hot, 'aht20', 'AHT20 温湿度传感器（金属盖）',
      'I2C 地址 0x38，±0.3℃/±2%RH 级；盖上小孔是感湿通气孔，勿堵勿涂三防漆。供电 2.2–5.5V（模块版以丝印为准）。', 0, 6.5, -1)
    cap(m, -3.4, -8.2); passive(m, 3.6, 6.4); passive(m, -3.6, 6.4)
    led(m, 7.6, 6.4, 'led_green')
    H(hot, 'passives', '去耦电容与上拉电阻', 'SCL/SDA 板上已有上拉（典型 4.7k–10k），总线再挂多块时注意并联后阻值过低。', 3.6, 4.5, 6.4)
    plated_holes(m, xs, L/2-2.6)
    H(hot, 'pins', '4 孔接口 VCC / GND / SCL / SDA',
      '出厂为镀金孔（未焊排针，卡片实拍同款），自焊 2.54mm 排针或直接焊线；针序以板上丝印为准。', 0, 6, L/2-2.6)
    mount_holes(m, mh)
    H(hot, 'mount', '安装孔 ×2（镀金）', '对角两孔固定；螺丝勿压到隔热槽与传感器。', 7.6, 5, -11.8)
    H(hot, 'back', '背面', '背面焊点与走线；传感器正下方勿贴热源/电池。', 0, -4, 0, 'back')
    tex.append(chip_texture(['AHT20'], w=256, h=256))
    return m, mm, tex, hot, [W, L]

# ---------------------------------------------------------------- AM312
def am312():
    # Datasheet: PCB 10x8mm. x=width 8, z=length 10. Lens dia ~12 (card).
    W, L = 8.0, 10.0; m = Mesh(); hot = []
    pl = ['VCC', 'VOUT', 'GND']
    labels = [(-2.6, 3.4, '+', 1.8, 0), (-2.6, 0.6, 'OUT', 1.5, 0),
              (-2.6, -2.4, '-', 1.8, 0), (1.8, -4.2, 'AM312', 1.4, 0)]
    mm, tex = board(m, W, L, labels, (18, 96, 52), px=40)
    # PIR sensor can under lens (grey rectangle in datasheet layout)
    m.box('steel_dark', 0.6, TY+1.5, -1.2, 4.6, 3.0, 5.6)
    m.box('glass_dark', 0.6, TY+3.1, -1.2, 3.4, 0.25, 4.2)
    # Fresnel lens: cylindrical skirt + dome, dia 12 overhangs 8mm board
    m.cyl('fresnel', 0.6, TY+2.6, -1.2, 6.0, 3.6, 36)
    m.cyl('fresnel', 0.6, TY+1.0, -1.2, 6.35, 0.9, 36)   # rim flange
    dome(m, 'fresnel', 0.6, TY+4.4, -1.2, 6.0, 0.80)
    # fresnel facet rings on dome
    for i, (rr, yy) in enumerate(((5.2, 6.6), (4.0, 8.1), (2.6, 9.15))):
        m.cyl('white', 0.6, yy, -1.2, rr, 0.22, 36, cap=False)
    H(hot, 'lens', '菲涅尔透镜（小透镜，Ø约12mm）',
      '说明书：感应 ≤100° 锥角、3–5m（随透镜变）；透镜把人体红外聚焦到 PIR 元件，勿刮花、勿涂漆，前方勿遮挡。', 0.6, 14.5, -1.2)
    H(hot, 'pir', 'AM312 PIR 元件（透镜下）',
      '被动红外：只感应移动的热源变化，静止不动的人会「消失」；数字处理直接高低电平输出，可重复触发。', 0.6, 8, -4.6)
    # passives visible beside lens skirt (datasheet layout: orange cap etc.)
    m.box('tantalum', 2.2, TY+0.9, 3.6, 2.2, 1.8, 2.8)
    passive(m, -2.2, 3.9, dx=1.4, dz=0.8)
    sot23(m, -1.8, -4.0)
    H(hot, 'passives', '钽电容与外围器件', '说明书布局图：橙色钽电容+贴片阻容；延时固定约2秒、封锁约2秒，无电位器可调（区别于 HC-SR501）。', 2.2, 5.5, 3.6)
    # 3 pins out the +z edge, in board plane (card photo), black housing
    xs = [-2.54, 0, 2.54]
    for x in xs:
        m.box('black_plastic', x, 0, L/2+1.25, 2.54, 2.5, 2.5)
        m.box('silver', x, 0, L/2+2.5+4.5, 0.64, 0.64, 9.0)
        m.cyl('gold', x, TY+0.04, 3.4 if x < 0 else (0.6 if x == 0 else -2.4),
              0.95, 0.1, 14)
    H(hot, 'pins', '3 针 VCC / VOUT / GND',
      '说明书：DC 2.7–12V、静态 <0.1mA；VOUT 触发输出高电平（约3.3V级，以实测为准），接 MCU 数字口/中断。针序以板上 +/OUT/- 丝印为准。', 0, 6, L/2+6)
    H(hot, 'back', '背面', 'PCB 10×8mm（说明书外形尺寸）；背面焊点，安装时透镜朝向感应区。', 0, -4, 0, 'back')
    tex.append(chip_texture(['AM312'], w=256, h=256))
    return m, mm, tex, hot, [W, L]

# ------------------------------------------------- generic breakout batch
def breakout(name, W, L, base, pl, head, chip_label, extra_labels=(), holes_mt=True):
    def make():
        m = Mesh(); hot = []
        labels = pin_labels(pl, L/2-2.4) + [(0, -L/2+2.2, name, 1.9, 0)] + list(extra_labels)
        mh = [(-W/2+2.2, -L/2+2.2), (W/2-2.2, -L/2+2.2)] if holes_mt else []
        mm, tex = board(m, W, L, labels, base,
                        holes=[(x, z, 1.5) for x, z in mh])
        head(m, hot)
        cap(m, W/2-3.2, L/2-7.5); passive(m, -W/2+3.2, L/2-7.5)
        led(m, W/2-3.0, -L/2+5.2, 'led_red')
        if mh:
            mount_holes(m, mh, 1.5)
        pins_up(m, pl, L/2-2.4, hot,
                '针序批次间可能不同，以板上丝印为准；供电电压以规格为准，勿反接。')
        H(hot, 'back', '背面', '背面焊点与走线示意。', 0, -4, 0, 'back')
        tex.append(chip_texture([chip_label], w=320, h=320))
        return m, mm, tex, hot, [W, L]
    return make

def head_qfn(label, dx=4.0, dz=4.0, h=0.95, mat='chip_top'):
    def head(m, hot):
        qfn(m, 0, -2.5, dx, dz, h, mat)
        H(hot, 'chip', label[0], label[1], 0, 6, -2.5)
    return head

def head_metal_hole(name, desc, dx=3.6, dz=3.6):
    def head(m, hot):
        m.box('silver', 0, TY+0.55, -2.5, dx, 1.1, dz)
        m.box('steel_dark', 0, TY+1.15, -2.5, dx-0.7, 0.16, dz-0.7)
        m.cyl('hole', 0, TY+1.28, -2.5, 0.55, 0.14, 12)
        H(hot, 'chip', name, desc, 0, 6, -2.5)
    return head

def head_dht11(m, hot):
    # blue grille housing, tall
    m.box('blue_plastic', 0, TY+2.9, -3.5, 12.0, 5.8, 7.0)
    for i in range(5):
        m.box('hole', -4.4+i*2.2, TY+5.85, -3.5, 1.1, 0.18, 5.6)
    for i in range(4):
        m.box('hole', 0, TY+1.6+i*1.25, -7.05, 9.6, 0.55, 0.18)
    H(hot, 'dht11', 'DHT11 蓝色栅格外壳',
      '单总线数字温湿度，0–50℃/20–90%RH，采样间隔≥1秒；栅格勿堵，精度粗、适合入门。', 0, 11, -3.5)

def head_tof(name, desc):
    def head(m, hot):
        m.box('black_plastic', 0, TY+0.9, -2.5, 4.8, 1.8, 2.6)
        m.cyl('lens', -1.25, TY+1.9, -2.5, 0.85, 0.35, 16)
        m.cyl('glass_dark', 1.25, TY+1.9, -2.5, 0.85, 0.35, 16)
        m.box('white', 0, TY+1.82, -2.5, 0.5, 0.2, 1.8)
        H(hot, 'tof', name, desc, 0, 6.5, -2.5)
    return head

def head_ina219(m, hot):
    soic(m, -2.6, -2.5)
    H(hot, 'ina', 'INA219（SOIC-8）', 'I2C 高边电流/电压监测，0–26V；地址由 A0/A1 跳线定。', -2.6, 6, -2.5)
    m.box('silver', 3.4, TY+0.9, -2.5, 3.4, 1.8, 5.2)      # shunt
    m.box('black_plastic', 3.4, TY+1.85, -2.5, 2.2, 0.2, 3.6)
    H(hot, 'shunt', '采样电阻（分流器）', '典型 0.1Ω，负载电流全从它过；量程/分辨率按它算，勿短接 Vin+/Vin-。', 3.4, 6.5, -2.5)
    m.box('green_terminal', 0, TY+2.2, -8.6, 9.0, 4.4, 4.6)
    for x in (-2.3, 2.3):
        m.cyl('silver', x, TY+4.5, -8.6, 1.15, 0.4, 14)
    H(hot, 'term', 'Vin+ / Vin- 螺丝端子', '串入被测回路：电源进 Vin+、负载接 Vin-。', 0, 9, -8.6)

def head_mlx(m, hot):
    m.cyl('silver', 0, TY+2.1, -2.5, 4.6, 4.2, 28)          # TO-39 can
    m.cyl('steel_dark', 0, TY+4.3, -2.5, 3.6, 0.35, 28)
    m.cyl('glass_dark', 0, TY+4.55, -2.5, 2.2, 0.25, 24)
    for dx in (-2.2, 0, 2.2):
        m.tube('silver', [(dx, TY, -0.2), (dx, TY+0.4, -0.2)], 0.28)
    H(hot, 'mlx', 'MLX90614 金属罐（TO-39）',
      '红外测温窗口朝向被测物，物温 -70–380℃（GY-906）；视场角内勿有遮挡，测的是表面辐射温度。', 0, 9.5, -2.5)

def head_scd(name, desc):
    def head(m, hot):
        m.box('white', 0, TY+3.1, -3.0, 10.2, 6.2, 10.2)
        m.cyl('steel_dark', 0, TY+6.3, -3.0, 3.4, 0.3, 24)
        m.cyl('hole', 0, TY+6.5, -3.0, 1.1, 0.2, 16)
        H(hot, 'scd', name, desc, 0, 11.5, -3.0)
    return head

def head_max30100(m, hot):
    m.box('black_plastic', 0, TY+0.85, -2.5, 5.6, 1.7, 7.4)
    m.cyl('led_red', -1.4, TY+1.8, -4.6, 0.95, 0.4, 16)
    m.cyl('glass_dark', 1.4, TY+1.8, -4.6, 0.95, 0.4, 16)
    m.box('screen', 0, TY+1.78, -0.6, 3.4, 0.25, 2.6)
    H(hot, 'ppg', 'MAX30100 光学窗（红光/红外+光电探测）',
      '手指/手腕贴紧光学窗测 PPG 心率血氧；环境光与松动是最大误差源，I2C 地址 0x57。', 0, 6.5, -2.5)

I2C4 = ['VCC', 'GND', 'SCL', 'SDA']
BUILDERS = {
 'aht20-sensor': (aht20, 'AHT20 按 DFRobot SEN0527 公开文档重建：wiki 尺寸 30×20.5mm、DC2–5V、I2C 0x38（dfrobot.com/product-2603.html，含2D尺寸/3D STP文档）+卡片实拍布局（金属盖传感器+隔热开槽+VCC/GND/SCL/SDA镀金孔+双安装孔）'),
 'am312-pir': (am312, 'AM312 按泉给 HC-SR312(AM312) 说明书 PDF（Adafruit 4871 附件）重建：PCB 10×8mm、VCC/VOUT/GND、DC2.7–12V、延时2秒、小菲涅尔透镜Ø约12mm（卡片图）'),
 'sht31-sensor': (breakout('SHT31', 16, 20, (70, 40, 130), I2C4,
    head_metal_hole('SHT31 温湿度芯片（金属盖通气孔）', 'I2C 0x44/0x45，±0.3℃/±2%RH；通气孔勿堵。'), 'SHT31'),
    'SHT31 小板典型版 20×16mm（金属盖传感器+4针）'),
 'sht30-sensor': (breakout('SHT30', 16, 20, (30, 90, 160), I2C4,
    head_metal_hole('SHT30 温湿度芯片', 'I2C 0x44/0x45，±0.3℃/±3%RH。'), 'SHT30'),
    'SHT30 小板典型版 20×16mm'),
 'sht40-sensor': (breakout('SHT40', 16, 20, (20, 110, 90), I2C4,
    head_qfn(('SHT40 温湿度芯片', 'I2C 0x44，±0.2℃/±1.8%RH，供电 1.08–3.6V，勿接5V直供芯片。'), 3.2, 3.2), 'SHT40'),
    'SHT40 小板典型版 20×16mm'),
 'dht11-sensor': (breakout('DHT11', 16, 24, (25, 60, 140), ['VCC', 'DATA', 'GND'],
    head_dht11, 'DHT11'), 'DHT11 模块典型版 24×16mm（蓝色栅格外壳凸起+3针）'),
 'vl53l0x-tof': (breakout('VL53L0X', 16, 20, (90, 30, 120), ['VCC', 'GND', 'SCL', 'SDA', 'XSHUT'],
    head_tof('VL53L0X ToF（发射/接收双窗）', '940nm 激光飞行时间测距，约 30–2000mm；双窗勿遮挡、勿贴脏盖片。'), 'VL53L0X'),
    'VL53L0X 小板典型版 20×16mm（双光学窗凸起）'),
 'vl53l1x-tof-module': (breakout('VL53L1X', 16, 20, (20, 100, 140), ['VCC', 'GND', 'SCL', 'SDA', 'XSHUT'],
    head_tof('VL53L1X ToF（双窗）', '量程 40–4000mm，940nm I2C；强光下量程缩短。'), 'VL53L1X'),
    'VL53L1X 小板典型版 20×16mm'),
 'ina219-sensor': (breakout('INA219', 20, 26, (110, 40, 40), I2C4,
    head_ina219, 'INA219'), 'INA219 板典型版 26×20mm（SOIC-8+采样电阻+螺丝端子凸起）'),
 'mlx90614-ir-sensor': (breakout('GY-906', 16, 20, (25, 25, 28), I2C4,
    head_mlx, 'MLX90614'), 'MLX90614 GY-906 典型版 20×16mm（TO-39金属罐凸起）'),
 'scd40-co2-sensor': (breakout('SCD40', 20, 26, (30, 120, 70), I2C4,
    head_scd('SCD40 CO2 传感器（白色方块）', '光声法真CO2 400–2000ppm 带温湿度，I2C 0x62；气孔勿堵，勿靠近热源。'), 'SCD40'),
    'SCD40 板典型版 26×20mm（白色传感器块凸起）'),
 'scd41-co2-module': (breakout('SCD41', 20, 26, (40, 90, 160), I2C4,
    head_scd('SCD41 CO2 传感器（白色方块）', 'CO2 400–5000ppm+温湿度，I2C；单次测量模式更省电。'), 'SCD41'),
    'SCD41 板典型版 26×20mm'),
 'sgp30-tvoc': (breakout('SGP30', 16, 20, (120, 70, 20), I2C4,
    head_qfn(('SGP30 TVOC 芯片', 'I2C 0x58，TVOC/eCO2 为估算值非真CO2；需预热与基线保存。'), 3.4, 3.4), 'SGP30'),
    'SGP30 小板典型版 20×16mm'),
 'sgp40-voc-module': (breakout('SGP40', 20, 24, (30, 130, 110), I2C4,
    head_qfn(('SGP40 VOC 芯片', 'VOC Index 输出（1–500），I2C 0x59；Grove版接口以实物为准。'), 3.2, 3.2), 'SGP40'),
    'SGP40 板典型版 24×20mm'),
 'ens160-air-quality-module': (breakout('ENS160', 18, 22, (60, 60, 140), I2C4,
    head_qfn(('ENS160 空气质量芯片', 'AQI/TVOC/eCO2 输出，I2C/SPI；常与 AHT21 组合做温湿度补偿。'), 4.2, 4.2), 'ENS160'),
    'ENS160 板典型版 22×18mm'),
 'bmp280-bmp388': (breakout('BMP280', 16, 20, (100, 50, 150), ['VCC', 'GND', 'SCL', 'SDA', 'CSB', 'SDO'],
    head_metal_hole('BMP280/BMP388 气压芯片（通气孔）', '气压+温度（无湿度）；I2C 0x76/0x77 由 SDO 定，通气孔勿堵。', 3.2, 3.2), 'BMP280'),
    'BMP280/388 小板典型版 20×16mm（6针）'),
 'adxl345': (breakout('ADXL345', 16, 20, (30, 110, 60),
    ['VCC', 'GND', 'SCL', 'SDA', 'SDO', 'INT1'],
    head_qfn(('ADXL345 三轴加速度计', 'I2C/SPI，±2/4/8/16g；GY-291 板型，轴向以丝印为准。'), 4.4, 4.4), 'ADXL345'),
    'ADXL345 GY-291 典型版 20×16mm'),
 'hmc5883l-qmc5883l': (breakout('GY-271', 16, 20, (140, 90, 30), I2C4,
    head_qfn(('HMC5883L/QMC5883L 磁力计', '低价「HMC5883L」多实为 QMC5883L，寄存器不兼容驱动不可混用；远离电机/磁铁校准。'), 4.4, 4.4), 'QMC5883L'),
    'GY-271/273 典型版 20×16mm'),
 'ltr559-sensor': (breakout('LTR-559', 16, 20, (50, 50, 55), I2C4,
    head_qfn(('LTR-559 光照+距离芯片', 'I2C 0x23；上方光学窗勿遮挡，近距离感应靠红外反射。'), 4.6, 3.4, 1.1, 'glass_dark'), 'LTR559'),
    'LTR-559 小板典型版 20×16mm（光学窗凸起）'),
 'bno085-imu': (breakout('BNO085', 18, 24, (25, 80, 130),
    ['VCC', 'GND', 'SCL', 'SDA', 'INT', 'RST'],
    head_qfn(('BNO085 九轴 IMU', '内置融合输出四元数，I2C/SPI/UART；磁力计校准状态看 accuracy 字段。'), 5.2, 5.2, 1.1), 'BNO085'),
    'BNO085 板典型版 24×18mm'),
 'qmi8658-imu-module': (breakout('QMI8658', 16, 20, (90, 40, 110), I2C4,
    head_qfn(('QMI8658 六轴 IMU', '三轴加速度+三轴陀螺，I2C/SPI，国产 MPU6050 替代（寄存器不同）。'), 3.6, 3.6), 'QMI8658'),
    'QMI8658 小板典型版 20×16mm'),
 'icm-20948-module': (breakout('ICM-20948', 18, 24, (35, 35, 90),
    ['VCC', 'GND', 'SCL', 'SDA', 'AD0', 'INT'],
    head_qfn(('ICM-20948 九轴 IMU', '加速度+陀螺+磁力计，I2C/SPI；DMP 固件加载较繁。'), 4.4, 4.4), 'ICM20948'),
    'ICM-20948 板典型版 24×18mm'),
 'mpu9250-module': (breakout('MPU9250', 16, 22, (70, 110, 40),
    ['VCC', 'GND', 'SCL', 'SDA', 'AD0', 'INT'],
    head_qfn(('MPU9250 九轴 IMU', 'GY-9250 通用模块，I2C/SPI；市面多为克隆/替代芯片，WHO_AM_I 先核。'), 4.4, 4.4), 'MPU9250'),
    'MPU9250 GY-9250 典型版 22×16mm'),
 'max30100': (breakout('MAX30100', 18, 24, (150, 40, 60), I2C4,
    head_max30100, 'MAX30100'), 'MAX30100 板典型版 24×18mm（光学窗+双LED凸起）'),
 'max30205': (breakout('MAX30205', 16, 20, (40, 130, 130), I2C4,
    head_qfn(('MAX30205 体温芯片', 'I2C，37–39℃ 区间标称 ±0.1°C；需贴皮肤测温，供电 2.7–3.3V。'), 3.6, 3.6, 0.8, 'silver'), 'MAX30205'),
    'MAX30205 小板典型版 20×16mm'),
}

if __name__ == '__main__':
    models_path = os.path.join(ROOT, 'data/models.json')
    data = json.load(open(models_path))
    for slug, (fn, src) in BUILDERS.items():
        mesh, mm, tex, hot, dims = fn()
        path = os.path.join(ROOT, 'assets/models', slug + '.glb')
        write_glb(mesh, mm, tex, path, {'slug': slug, 'grade': 'parametric-rebuild'})
        data['models'][slug] = {
            'file': f'assets/models/{slug}.glb',
            'bytes': os.path.getsize(path),
            'route': 'ref', 'grade': 'parametric-rebuild',
            'source': f'参数化真3D重建（造物工坊自写，非官方渲染、非照片平铺）：{src}；针序以实物丝印为准',
            'dimsMm': dims, 'form': 'module', 'hotspots': hot,
        }
        print(slug, os.path.getsize(path), 'tris', mesh.tris_count(), 'hot', len(hot), dims)
    json.dump(data, open(models_path, 'w'), ensure_ascii=False, indent=1)
    print('models.json updated', len(BUILDERS), 'parts')
