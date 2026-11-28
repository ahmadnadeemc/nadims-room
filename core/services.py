"""Power, data and AV infrastructure: wall trunking, outlets and every cable route."""
from .geom import Diag
from .tech import soundbar_rect
from .joinery import ac_box
from .posture import posture, monitors

# trunk heights: low-voltage compartment above, power compartment below, physically separate
Z_LV, Z_PWR = 88.8, 85.9


def build(m):
    P = m.P
    W, L, DH = P["room_w"], P["room_l"], P["door_h"]
    G = Diag(W)
    h = P["desk_h"]
    La = P["ctr_a_len"]

    # ---------------------------------------------------------- trunking (visible)
    m.comp("trunk_lv", "Low-voltage trunk above doors (data / AV)", "Cable infrastructure", "1 3/4 x 2", "design", "Removable cover, pull-string, spare capacity")
    m.box(W - 1.75, W, 41.0, L, Z_LV - 1.0, Z_LV + 1.0, "graphite", "conduit", wall="B")
    m.box(La, W - 1.75, L - 1.75, L, Z_LV - 1.0, Z_LV + 1.0, "graphite", "conduit", wall="A")
    m.box(W - 1.4, W, 40.9, 42.6, h + 0.0, Z_LV - 1.0, "graphite", "conduit", wall="B")
    m.comp("trunk_pwr", "Power trunk above doors (separate compartment)", "Cable infrastructure", "1 1/2 x 1 3/4", "design", "Segregated from data by a 1 in reveal")
    m.box(W - 1.5, W, 43.2, L, Z_PWR - 0.9, Z_PWR + 0.9, "metal", "conduit", wall="B")
    m.box(La, W - 1.5, L - 1.5, L, Z_PWR - 0.9, Z_PWR + 0.9, "metal", "conduit", wall="A")
    m.box(W - 1.2, W, 43.1, 44.5, h - 8, Z_PWR - 0.9, "metal", "conduit", wall="B")
    m.comp("band", "Trunk light line", "Lighting", "", "design")
    m.box(W - 1.95, W - 1.75, 44, L - 2, Z_LV - 0.15, Z_LV + 0.15, "led_cool", "conduit", wall="B", lg="band")
    m.box(La + 0.2, W - 1.95, L - 1.95, L - 1.75, Z_LV - 0.15, Z_LV + 0.15, "led_cool", "conduit", wall="A", lg="band")

    # ---------------------------------------------------------- desk-edge manual switching panel
    m.comp("patch", "Desk-edge HDMI switching point", "Cable infrastructure", "6 x 5 x 1 1/4", "design",
           "Parks the source ends of TV-2, BAR IN and centre-screen HDMI 2; plug them straight into the PS5 or dock (no couplers)")
    m.prism(G.uvrect(18.0, 23.0, 61.0, 67.0), h - 3.9, h - 2.65, "black", "equipment")
    for k, mat in enumerate(("led_cyan", "led", "led_blue")):
        m.prism(G.uvrect(23.0, 23.08, 61.8 + k * 1.7, 62.8 + k * 1.7), h - 3.5, h - 3.05, mat, "equipment", lg="screen")

    # ---------------------------------------------------------- outlets
    def desk_wall_b(v, z):
        return (W - 0.2, v, z)

    O = m.outlet
    for i, v in enumerate((14, 19, 24)):
        O(f"P-E{i + 1}", "power", desk_wall_b(v, 24), "-x", "Essential", "desk lights" if i == 0 else "chargers, dock")
    for i, v in enumerate((49, 54, 59, 72, 77)):
        O(f"P-N{i + 1}", "power", desk_wall_b(v, 24), "-x", "Normal", ["spare", "walking-side spare", "PC", "PC accessories", "content gear"][i])
    O("P-E4", "power", (97, 0.2, 24), "+y", "Essential", "MacBook dock")
    O("P-N6", "power", (128, 0.2, 24), "+y", "Normal", "PS5 Pro")
    O("P-E7", "power", desk_wall_b(8, 44), "-x", "Essential", "Centre monitor")
    O("P-N15", "power", desk_wall_b(30, 44), "-x", "Normal", "Left monitor")
    O("P-N16", "power", (W - 31, 0.2, 44), "+y", "Normal", "Right monitor")
    O("P-N17", "power", desk_wall_b(47, 11), "-x", "Normal", "Walking pad")
    O("P-N7", "power", (40, L - 0.2, 52), "-y", "Normal", "Television")
    O("P-N8", "power", (91, L - 0.2, 47), "-y", "Normal", "Aux panel")
    O("P-E5", "power", (54, L - 0.2, 17), "-y", "Essential", "Router / switch / fibre")
    under_tv = P["soundbar_pos"] == "tv"
    O("P-N9", "power", (66, L - 0.2, 17), "-y", "Normal", "Soundbar" if under_tv else "AV spare")
    O("P-N10", "power", (0.2, 43, 18), "+x", "Normal", "spare, behind-sofa soundbar" if under_tv else "Soundbar")
    O("P-N11", "power", (0.2, 93, 12), "+x", "Normal", "Subwoofer")
    O("P-E6", "power", (0.2, 115, 18), "+x", "Essential", "Library and cove drivers")
    O("P-N12", "power", (0.2, 120, 56), "+x", "Normal", "43in display")
    O("P-N13", "power", (15.0, 0.2, 51), "+y", "Normal", "Left rear speaker")
    O("P-N14", "power", (97.0, 0.2, 73), "+y", "Normal", "Right rear speaker")
    ay0, ay1, az0, az1 = ac_box(P)
    O("P-AC", "power", (0.2, ay1 + 2.6, az0 + 5), "+x", "Normal (AC, mains only)", "Air conditioner")
    O("D-ENT", "entry", (W - 0.2, 137, 100), "-x", "", "Fibre + inverter feed enter here")
    O("D-ETH1", "ethernet", desk_wall_b(56, 16), "-x", "", "Desktop")
    O("D-ETH2", "ethernet", (46, L - 0.2, 52), "-y", "", "Television")
    O("D-ETH3", "ethernet", desk_wall_b(5, 16), "-x", "", "PS5 Pro")
    O("D-AV1", "hdmi", (51, L - 0.2, 52), "-y", "", "TV HDMI plate (TV-1, TV-2, spare)")
    O("D-AV2", "hdmi", (62, L - 0.2, 23) if under_tv else (0.2, 48, 18), "-y" if under_tv else "+x", "", "Soundbar HDMI plate")
    O("D-AV3", "hdmi", G.uv(23.1, 64) + (h - 3.3,), "-x", "", "Desk switching panel")

    plate = {"power": "white", "ethernet": "bk_teal", "hdmi": "brass", "entry": "metal"}
    for o in m.outlets:
        if o["id"] == "D-AV3":
            continue
        x, y, z = o["pos"]
        m.comp(f"out_{o['id']}", f"Outlet {o['id']} ({o['kind']}) - {o['serves']}", "Electrical", "3 x 3", "design", o["circuit"])
        if o["face"][1] == "x":
            xa, xb = (x - 0.15, x + 0.2) if o["face"] == "-x" else (x - 0.2, x + 0.15)
            m.box(xa, xb, y - 1.6, y + 1.6, z - 1.6, z + 1.6, plate[o["kind"]], "electrical", wall="B" if x > W / 2 else "D")
        else:
            ya, yb = (y - 0.15, y + 0.2) if o["face"] == "-y" else (y - 0.2, y + 0.15)
            m.box(x - 1.6, x + 1.6, ya, yb, z - 1.6, z + 1.6, plate[o["kind"]], "electrical", wall="A" if y > L / 2 else "C")

    # ---------------------------------------------------------- cable routes
    C = m.cable
    sofa_bar = P["soundbar_pos"] == "sofa"
    bx0, bx1, by0, by1 = soundbar_rect(P)

    def uv(u, v, z):
        x, y = G.uv(u, v)
        return (x, y, z)

    def trunk(k, start_y=42.0):
        """From the desk drop, up and over both doors, into the library."""
        x, z = W - 0.35 - 0.22 * k, Z_LV - 0.75 + 0.25 * k
        yl = L - 0.35 - 0.22 * k
        return [(x, start_y, h - 6 + 0.2 * k), (x, start_y, z), (x, yl, z), (La, yl, z), (66 - k * 0.9, L - 0.3, z)]

    def to_tv(k):
        return [(66 - k * 0.9, L - 0.3, 52 + k * 0.4), (52 - k * 0.8, L - 1.6, 52 + k * 0.4)]

    def to_bar(k):
        """Secondary route: television drop to the soundbar through the counter chase."""
        zc = 25.5 - 0.5 * k
        if sofa_bar:
            ya = L - 0.5 - 0.2 * k
            xd = 1.0 + 0.2 * k
            return [(60 - k, ya, zc), (xd, ya, zc), (xd, 43 + k, zc), (xd, 43 + k, 31 + 0.1 * k), (bx0, 43 + k, 31.2)]
        cx = (bx0 + bx1) / 2
        return [(60 - k, L - 0.5, zc), (60 - k, by1 + 1.5, zc), (cx + 6 + k, by1 + 0.6, 31), (cx + 6 + k, by1, 31.2)]

    def desk_run(pts, k):
        """Under-desk tray from a device drop to the trunk."""
        return pts + [(W - 1.5 - 0.2 * k, 42.0, 22.5 + 0.2 * k)]

    st = posture(P)
    S = monitors(P, st)

    def port(key, dz=3.0):
        mon = S[key]
        nx, ny = mon["normal"]
        bx, by = mon["back"]
        return (bx - nx * 0.2, by - ny * 0.2, mon["z0"] + dz)

    pc_rear = [uv(9, 78.5, 34), uv(5, 79.9, h + 0.5), uv(3, 80.3, h - 6)]
    to_c = [uv(7, 12, 23.4), uv(8.5, 8.5, 30.6), port("c")]
    to_l = [uv(1.0, 36.5, 24), uv(0.9, 36.5, S["l"]["z0"] + 3), port("l")]
    to_r = [uv(38.5, 1.6, 23), uv(38.5, 0.9, 30.6), uv(38.5, 0.9, S["r"]["z0"] + 3), port("r")]
    panel = uv(20.5, 64, h - 3.3)

    C("DP1", "dp", "PC to centre monitor", pc_rear + [uv(3, 70, 23), uv(3, 20, 23)] + to_c, "DisplayPort 1.4 certified", "Desktop DP 1", "Centre DP")
    C("DP2", "dp", "PC to left monitor", pc_rear + [uv(2.4, 70, 22.6), uv(2.4, 38, 22.6)] + to_l, "DisplayPort 1.4 certified", "Desktop DP 2", "Left DP")
    C("DP3", "dp", "PC to right monitor", pc_rear + [uv(3.6, 70, 22.2), uv(3.6, 6, 22.2)] + to_r, "DisplayPort 1.4, 2 m", "Desktop DP 3", "Right DP")
    C("H1", "hdmi", "PC to television", desk_run(pc_rear, 1) + trunk(1) + to_tv(1), "HDMI 2.1 48 Gb/s active optical", "Desktop HDMI", "TV HDMI 1")
    C("H2", "hdmi", "Switchable feed to television", desk_run([panel, uv(6, 64, 22.5)], 2) + trunk(2) + to_tv(2), "HDMI 2.1 48 Gb/s active optical", "Desk panel TV-2", "TV HDMI 2")
    C("H3", "hdmi", "Switchable feed to soundbar HDMI IN", desk_run([panel, uv(6, 63, 22.0)], 3) + trunk(3) + [(66 - 2.7, L - 0.3, 25)] + to_bar(3),
      "HDMI active optical (IN port only, no eARC)", "Desk panel BAR", "Soundbar HDMI IN 1")
    C("H4", "hdmi", "PS5 Pro to centre monitor", [uv(5.6, 5.6, 31.6), uv(7.5, 7.5, 33.5), port("c", 2.2)], "HDMI 2.1, 1 m", "PS5 Pro", "Centre HDMI 1")
    C("H5", "hdmi", "MacBook dock to right monitor", [uv(47, 2.6, 30.6), uv(42, 1.4, 29)] + to_r[1:], "HDMI, 2 m", "Dock HDMI", "Right HDMI 1")
    C("H6", "hdmi", "MacBook dock to desk panel", [uv(46, 2.6, 30.6), uv(46, 1.0, 22.4), uv(6.0, 4, 22.4), uv(5.5, 60, 22.4), uv(20.5, 62, h - 3.3)],
      "HDMI 2.1, 2 m", "Dock", "Desk panel")
    C("H7", "hdmi", "Desk panel to centre monitor (console)", [panel, uv(6, 61, 23.6)] + [uv(6, 14, 23.6)] + to_c[1:], "HDMI 2.1, 2 m", "Desk panel", "Centre HDMI 2")

    if sofa_bar:
        earc = [(50, L - 1.7, 45), (50, L - 0.6, 27)] + [(50, L - 0.6, 26.5), (1.0, L - 0.6, 26.5), (1.0, 40, 26.5), (1.0, 40, 31), (bx0, 40, 31.2)]
    else:
        cx = (bx0 + bx1) / 2
        earc = [(50, L - 1.7, 45), (50, L - 1.0, 31.3), (cx - 8, by1 + 1.2, 31), (cx - 8, by1, 31.2)]
    C("E1", "hdmi", "Television eARC to soundbar", earc, "Certified copper High Speed with Ethernet or better (not optical)", "TV eARC", "Soundbar HDMI OUT/eARC")
    if not sofa_bar:
        C("E2", "hdmi", "Pre-wired spare to Wall D soundbar position", [(50, L - 0.7, 24), (1.0, L - 0.7, 24), (1.0, 43, 24), (1.0, 43, 31), (10.6, 43, 31.2)],
          "Certified copper High Speed with Ethernet, plus pull-string", "AV cabinet", "Wall D counter")
    C("A1", "audio", "PC optical audio to soundbar", desk_run(pc_rear, 4) + trunk(4) + [(66 - 3.6, L - 0.3, 24)] + to_bar(4),
      "TOSLINK (5.1 compressed, no Atmos)", "Desktop S/PDIF", "Soundbar optical in")
    eye = st["eye_h"]
    fu = (st["eye_d"] + st["chair_side"]) * 0.70711
    fv = (st["eye_d"] - st["chair_side"]) * 0.70711
    C("A2", "audio", "Microphone to audio interface", [uv(24, 70, 39) if st["figure"] == "standing" else uv(fu - 9, fv + 10, eye - 7.5), uv(19, 79, 45) if st["figure"] == "standing" else uv(24, 73, eye - 3), uv(12.5, 84.2, 31), uv(13, 82, 28), uv(17, 82, 31.4)],
      "XLR, 3 m with service loop", "Microphone", "Interface input 1")
    C("U1", "data", "Interface USB to desktop", [uv(15.6, 82, 31), uv(10, 82, 24), uv(6, 78.5, 33)], "USB-C, 1 m", "Interface", "Desktop")
    C("U2", "data", "Camera USB to desktop", [uv(15.5, 15.5, S["c"]["z1"] + 0.4), uv(8, 8, S["c"]["z0"]), uv(5, 6, 23.8), uv(4.5, 70, 23.8), uv(7, 78.5, 37)], "USB 3, 4 m active", "Camera", "Desktop")
    C("U3", "data", "MacBook to dock", [uv(50, 13, 30.4), uv(49.5, 6.2, 30.6)], "Thunderbolt 4, 0.5 m", "MacBook", "Dock")
    C("U4", "data", "MacBook single-cable option to centre monitor", [uv(41.2, 17, 30.4), uv(36, 6, 29), uv(14, 6, 23.6), uv(8, 8, 30.4), port("c", 4.0)],
      "USB-C with video and 90 W power, 2 m", "MacBook", "Centre USB-C")

    router = (51, L - 7, 14.5)
    C("N0", "ethernet", "Internet service entry", [(W + 3, 137, 100), (W - 0.5, 137, 100), (W - 0.5, 137, Z_LV + 0.2), (W - 0.5, L - 0.5, Z_LV + 0.2), (La, L - 0.5, Z_LV + 0.2), (57, L - 0.4, Z_LV), (57, L - 0.4, 15), router],
      "Fibre / Cat 6A from provider", "Service entry", "Router")
    C("N1", "ethernet", "Router to desktop", [router, (62, L - 0.5, 20)] + list(reversed(trunk(5)))[0:4] + [(W - 0.3, 42, 19), (W - 0.3, 56, 19), (W - 0.2, 56, 16), uv(8, 74.6, 33)], "Cat 6A", "Switch", "Desktop")
    C("N2", "ethernet", "Router to television", [router, (47, L - 1.0, 22), (46, L - 0.3, 52), (46, L - 1.7, 50)], "Cat 6A", "Switch", "Television")
    C("N3", "ethernet", "Router to PS5 Pro", [router, (62, L - 0.8, 21)] + list(reversed(trunk(6)))[0:4] + [(W - 0.3, 42, 18), (W - 0.3, 5, 18), (W - 0.2, 5, 16), uv(7.5, 7.5, 31.8)], "Cat 6A", "Switch", "PS5 Pro")

    db = (W - 0.9, 136.0, 62)

    def pwr(cid, label, pts):
        C(cid, "power", label, pts, "Copper, size by a licensed electrician", "Distribution board", label.split(" - ")[-1])

    pwr("PF", "Inverter / mains feed - distribution board", [(W + 3, 139, 100), (W - 0.4, 139, 100), (W - 0.4, 139, 72), db])
    pwr("PE1", "Essential circuit - desk and centre monitor", [db, (W - 0.4, 135, Z_PWR), (W - 0.4, 43.8, Z_PWR), (W - 0.4, 43.8, 24), (W - 0.2, 8, 24), (W - 0.2, 8, 44), (W - 0.2, 8, 24), (W - 0.2, 0.6, 24), (W - 0.4, 0.4, 24), (97, 0.4, 24)])
    pwr("PN1", "Normal circuit - desk, side monitors and walking pad", [db, (W - 0.7, 134, Z_PWR - 0.4), (W - 0.7, 44.2, Z_PWR - 0.4), (W - 0.7, 44.2, 22), (W - 0.2, 77, 22), (W - 0.2, 47, 22), (W - 0.2, 47, 11), (W - 0.2, 47, 22), (W - 0.2, 30, 22), (W - 0.2, 30, 44), (W - 0.2, 30, 22), (W - 0.2, 0.6, 22), (W - 0.6, 0.4, 22), (W - 31, 0.4, 22), (W - 31, 0.4, 44), (W - 31, 0.4, 22), (128, 0.4, 22), (128, 0.4, 24)])
    pwr("PE2", "Essential circuit - router and lights", [db, (W - 0.4, 138, Z_PWR + 0.4), (W - 0.4, L - 0.4, Z_PWR + 0.4), (La, L - 0.4, Z_PWR + 0.4), (69, L - 0.3, Z_PWR), (69, L - 0.3, 17), (54, L - 0.3, 17), (20, L - 0.3, 9), (0.4, L - 0.6, 9), (0.4, 115, 18)])
    pwr("PN2", "Normal circuit - media and audio", [db, (W - 0.8, 138.5, Z_PWR - 0.5), (W - 0.8, L - 0.8, Z_PWR - 0.5), (La, L - 0.8, Z_PWR - 0.5), (72, L - 0.5, Z_PWR - 0.5), (72, L - 0.4, 47), (40, L - 0.4, 52), (72, L - 0.4, 47), (91, L - 0.3, 47), (72, L - 0.4, 47), (72, L - 0.4, 7), (0.6, L - 0.8, 7), (0.6, 93, 12), (0.6, 43, 18), (0.6, 120, 56)])
    pwr("PN3", "Rear speaker circuit - left and right", [(0.6, 43, 18), (0.6, 3, 8), (15, 0.4, 8), (15, 0.4, 51), (15, 0.4, 8), (97, 0.4, 8), (97, 0.4, 73)])
    pwr("PE3", "Essential circuit - ceiling fan", [db, (W - 0.4, 130, Z_PWR + 1), (W - 0.2, 130, P["room_h"] - 0.3), (P["room_w"] / 2, 130, P["room_h"] - 0.3), (P["room_w"] / 2, P["room_l"] / 2, P["room_h"] - 0.3)])
    pwr("PAC", "Dedicated mains circuit - air conditioner", [db, (W - 0.3, 133, 131), (W - 0.3, L - 0.3, 131), (0.3, L - 0.3, 131), (0.3, ac_box(P)[1] + 2.6, 131), (0.3, ac_box(P)[1] + 2.6, ac_box(P)[2] + 5)])
