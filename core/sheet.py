"""Minimal architectural sheet writer (SVG, A3 landscape, units = paper millimetres)."""
from html import escape

from .geom import ftin, mm

INK = "#1c1d1f"
BLUE = "#1257a8"
GREY = "#7c7f84"
FONT = "'Segoe UI', Arial, Helvetica, sans-serif"
CABLE = {"hdmi": ("#e07a10", "3 1.2"), "dp": ("#8b3fd1", "4 1 1 1"), "ethernet": ("#1f9d55", "1.6 1.2"),
         "audio": ("#0f8f9c", "5 1.5"), "data": ("#3466d6", "0.8 0.9"), "power": ("#cc2f2f", "")}
W, H = 420, 297
NOTES_X = 318


class Sheet:
    def __init__(self, number, title, subtitle, scale_note, date="2026-11-28", brand="PRIVATE FOUNDER STUDIO"):
        self.number, self.title, self.subtitle, self.scale_note, self.date, self.brand = number, title, subtitle, scale_note, date, brand
        self.o = []
        self.notes_y = 18

    # ------------------------------------------------------------ primitives
    def poly(self, pts, fill="none", stroke=INK, w=0.13, dash="", op=1, close=True, extra=""):
        d = "M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in pts) + (" Z" if close else "")
        da = f' stroke-dasharray="{dash}"' if dash else ""
        o = f' opacity="{op}"' if op != 1 else ""
        self.o.append(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" stroke-linejoin="round"{da}{o} {extra}/>')

    def line(self, x1, y1, x2, y2, stroke=INK, w=0.13, dash="", op=1):
        self.poly([(x1, y1), (x2, y2)], "none", stroke, w, dash, op, close=False)

    def circle(self, x, y, r, fill="none", stroke=INK, w=0.13, dash=""):
        da = f' stroke-dasharray="{dash}"' if dash else ""
        self.o.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"{da}/>')

    def text(self, x, y, s, size=2.5, anchor="start", fill=INK, weight=400, rot=0, halo=False, italic=False, spacing=0):
        t = f' transform="rotate({rot} {x:.2f} {y:.2f})"' if rot else ""
        h = ' paint-order="stroke" stroke="#ffffff" stroke-width="0.9" stroke-linejoin="round"' if halo else ""
        it = ' font-style="italic"' if italic else ""
        sp = f' letter-spacing="{spacing}"' if spacing else ""
        self.o.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" font-weight="{weight}"{t}{h}{it}{sp}>{escape(str(s))}</text>')

    # ------------------------------------------------------------ notes column
    def heading(self, s, x=NOTES_X):
        self.notes_y += 3
        self.text(x, self.notes_y, s.upper(), 2.7, weight=700, spacing=0.35)
        self.line(x, self.notes_y + 1.4, 412, self.notes_y + 1.4, INK, 0.25)
        self.notes_y += 5.6

    def para(self, s, size=2.35, x=NOTES_X, width=94, fill=INK, indent=0):
        chars = max(10, int((width - indent) / (size * 0.49)))
        line = ""
        for word in s.split():
            if len(line) + len(word) + 1 > chars and line:
                self.text(x + indent, self.notes_y, line, size, fill=fill)
                self.notes_y += size * 1.38
                line = word
            else:
                line = (line + " " + word).strip()
        if line:
            self.text(x + indent, self.notes_y, line, size, fill=fill)
            self.notes_y += size * 1.38
        self.notes_y += 0.5

    def keynote(self, num, s):
        self.circle(NOTES_X + 2, self.notes_y - 0.85, 1.95, "#1c1d1f", "none", 0)
        self.text(NOTES_X + 2, self.notes_y, num, 2.2, "middle", "#ffffff", 700)
        self.para(s, 2.3, indent=6)

    def bubble(self, x, y, num, leader=None):
        if leader:
            self.line(leader[0], leader[1], x, y, INK, 0.18)
            self.circle(leader[0], leader[1], 0.45, INK, "none", 0)
        self.circle(x, y, 2.25, "#1c1d1f", "#ffffff", 0.35)
        self.text(x, y + 0.85, num, 2.4, "middle", "#ffffff", 700)

    def dim_legend(self):
        self.heading("Dimension key")
        for color, label, italic in ((INK, "Existing / measured architecture (verify on site)", False),
                                     (BLUE, "Proposed design or product dimension", True)):
            y = self.notes_y - 0.9
            self.line(NOTES_X, y, NOTES_X + 10, y, color, 0.22)
            for x in (NOTES_X, NOTES_X + 10):
                self.line(x - 0.7, y + 0.7, x + 0.7, y - 0.7, color, 0.35)
            self.text(NOTES_X + 13, self.notes_y, label, 2.3, fill=color, italic=italic)
            self.notes_y += 4.2
        self.para("Feet and inches, millimetres in brackets.", 2.2, fill=GREY)

    # ------------------------------------------------------------ dimensions (paper coordinates)
    def dim(self, a, b, offset, status="design", text=None, ext=True, show_mm=True, side=1):
        """Linear dimension between paper points a and b; offset shifts the line along the left normal."""
        (x1, y1), (x2, y2) = a, b
        L = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
        if L < 0.01:
            return
        ux, uy = (x2 - x1) / L, (y2 - y1) / L
        nx, ny = uy, -ux
        color = INK if status == "measured" else BLUE
        p = (x1 + nx * offset, y1 + ny * offset)
        q = (x2 + nx * offset, y2 + ny * offset)
        s = 1 if offset >= 0 else -1
        if ext and abs(offset) > 1.2:
            for (px, py), (qx, qy) in ((a, p), (b, q)):
                self.line(px + nx * s * 0.8, py + ny * s * 0.8, qx + nx * s * 1.2, qy + ny * s * 1.2, color, 0.09, op=0.75)
        self.line(p[0] - ux * 0.9, p[1] - uy * 0.9, q[0] + ux * 0.9, q[1] + uy * 0.9, color, 0.18)
        for px, py in (p, q):
            self.line(px - (ux + nx) * 0.65, py - (uy + ny) * 0.65, px + (ux + nx) * 0.65, py + (uy + ny) * 0.65, color, 0.38)
        val = text
        if val is None:
            raise ValueError("dimension text required")
        import math
        ang = math.degrees(math.atan2(uy, ux))
        if ang > 90.1 or ang <= -89.9:
            ang += 180
        mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
        # unit normal pointing to the "above" side of the rotated text
        r = math.radians(ang)
        tx, ty = math.sin(r), -math.cos(r)
        tx, ty = tx * side, ty * side
        main, sub = (val if isinstance(val, tuple) else (val, None))
        need = len(main) * 1.28 + 1
        it = status != "measured"
        lift = 0.9 if side > 0 else 3.0
        if sub and show_mm and L >= need:
            if len(sub) * 1.0 + len(main) * 1.28 + 2 <= L:
                self.text(mx + tx * lift, my + ty * lift, f"{main}  {sub}", 2.3, "middle", color, 600, ang, True, it)
            else:
                self.text(mx + tx * (lift + 2.4), my + ty * (lift + 2.4), main, 2.3, "middle", color, 600, ang, True, it)
                self.text(mx + tx * lift, my + ty * lift, sub, 1.8, "middle", color, 400, ang, True, it)
        elif L >= need:
            self.text(mx + tx * lift, my + ty * lift, main, 2.3, "middle", color, 600, ang, True, it)
        else:
            self.text(mx + tx * (lift + 0.1), my + ty * (lift + 0.1), main, 1.85, "middle", color, 600, ang, True, it)

    # ------------------------------------------------------------ output
    def svg(self):
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}" font-family="{FONT}">'
                f'<rect width="{W}" height="{H}" fill="#ffffff"/>')
        frame = [f'<rect x="5" y="5" width="{W - 10}" height="{H - 10}" fill="none" stroke="{INK}" stroke-width="0.5"/>',
                 f'<line x1="{NOTES_X - 5}" y1="5" x2="{NOTES_X - 5}" y2="269" stroke="{INK}" stroke-width="0.25"/>',
                 f'<line x1="5" y1="269" x2="{W - 5}" y2="269" stroke="{INK}" stroke-width="0.5"/>']
        saved, self.o = self.o, []
        self.text(11, 278.5, self.brand, 5.2, weight=700, spacing=1.1)
        self.text(11, 285.5, "Private room, Lahore  |  12'-0\" x 12'-0\" x 11'-0\"  |  144 sq ft  |  1,584 cu ft", 2.6, fill=GREY)
        self.line(142, 269, 142, 292, INK, 0.25)
        self.text(148, 278.5, self.title.upper(), 4.6, weight=700, spacing=0.5)
        self.text(148, 285.5, self.subtitle, 2.6, fill=GREY)
        self.line(318, 269, 318, 292, INK, 0.25)
        self.text(323, 275, "SCALE (at A3)", 1.9, fill=GREY)
        self.text(323, 280, self.scale_note, 3.2, weight=600)
        self.text(323, 285, "DATE " + self.date, 2.2)
        self.text(323, 289.3, "Design proposal - verify on site", 2.0, fill=GREY)
        self.line(374, 269, 374, 292, INK, 0.25)
        self.text(393.5, 274.5, "DRAWING", 1.9, "middle", GREY)
        self.text(393.5, 286, self.number, 9.5, "middle", weight=700)
        title, self.o = self.o, saved
        return head + "".join(self.o) + "".join(frame) + "".join(title) + "</svg>"


def L(v):
    """Dimension label tuple: feet-inches and millimetres."""
    return (ftin(v), f"({mm(v)})")
