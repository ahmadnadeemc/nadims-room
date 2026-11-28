"""Procedurally generated textures, screen artwork, framed lines and the brand plaque (no external assets)."""
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = Path(__file__).resolve().parent.parent / "web" / "tex"
FONTS = Path(r"C:\Windows\Fonts")


def font(size, name="segoeui.ttf"):
    for n in (name, "segoeui.ttf", "arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(str(FONTS / n) if (FONTS / n).exists() else n, size)
        except OSError:
            continue
    return ImageFont.load_default()


def noise(w, h, sx, sy, seed):
    """Tileable value noise with cell size (sx, sy)."""
    rng = np.random.default_rng(seed)
    gw, gh = max(1, int(round(w / sx))), max(1, int(round(h / sy)))
    g = rng.random((gh, gw))
    x = np.arange(w) * gw / w
    y = np.arange(h) * gh / h
    x0, y0 = x.astype(int) % gw, y.astype(int) % gh
    x1, y1 = (x0 + 1) % gw, (y0 + 1) % gh
    fx, fy = x - np.floor(x), y - np.floor(y)
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    top = g[np.ix_(y0, x0)] * (1 - fx) + g[np.ix_(y0, x1)] * fx
    bot = g[np.ix_(y1, x0)] * (1 - fx) + g[np.ix_(y1, x1)] * fx
    return top * (1 - fy)[:, None] + bot * fy[:, None]


def ramp(t, stops):
    t = np.clip(t, 0, 1)
    xs = [s[0] for s in stops]
    return np.stack([np.interp(t, xs, [s[1][i] for s in stops]) for i in range(3)], axis=-1)


def img(a):
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def wood(w, h, stops, seed):
    yy = np.arange(h)[:, None] / h
    warp = noise(w, h, 420, 140, seed) * 1.6 + noise(w, h, 130, 40, seed + 1) * 0.5
    rings = 0.5 + 0.5 * np.sin(2 * math.pi * (yy * 11 + warp))
    fibres = noise(w, h, 90, 2.2, seed + 2)
    pores = noise(w, h, 14, 1.4, seed + 3)
    broad = noise(w, h, 380, 90, seed + 4)
    t = 0.30 * rings + 0.34 * fibres + 0.16 * pores + 0.30 * broad - 0.05
    return ramp(t, stops)


def make_walnut():
    return img(wood(1024, 512, [(0, (38, 23, 15)), (0.35, (68, 42, 27)), (0.65, (98, 64, 41)), (1, (138, 96, 62))], 11))


def make_oak():
    return img(wood(1024, 512, [(0, (130, 98, 64)), (0.4, (172, 135, 92)), (0.7, (199, 164, 118)), (1, (222, 191, 148))], 31))


def make_floor():
    size = 1024
    rng = random.Random(5)
    base = wood(size, size, [(0, (70, 48, 32)), (0.4, (108, 76, 50)), (0.7, (137, 100, 68)), (1, (168, 128, 90))], 51)
    base = np.transpose(base, (1, 0, 2))  # planks run north-south
    planks = 9
    pw = size / planks
    out = base.copy()
    for i in range(planks):
        a, b = int(i * pw), int((i + 1) * pw)
        cut = rng.randrange(size)
        out[:, a:b] = np.roll(base[:, a:b], rng.randrange(size), axis=0)
        out[:cut, a:b] *= rng.uniform(0.86, 1.1)
        out[cut:, a:b] *= rng.uniform(0.86, 1.1)
        out[cut:cut + 2, a:b] *= 0.5
        out[:, a:a + 2] *= 0.55
    return img(out)


def _grain(size, mean, amp, seed, cells):
    t = sum(noise(size, size, c, c, seed + i) for i, c in enumerate(cells)) / len(cells)
    return img(np.repeat((mean + (t - 0.5) * amp)[:, :, None], 3, axis=2))


def make_fabric():
    return _grain(512, 215, 150, 71, (3, 5, 11, 64))


def make_leather():
    return _grain(512, 226, 75, 81, (3, 7, 40, 160))


def make_plaster():
    return _grain(512, 238, 34, 91, (4, 40, 130, 256))


def make_rug():
    a = np.asarray(_grain(512, 128, 130, 101, (3, 4, 9, 80))).astype(float) / 128
    return img(a * np.array([74, 70, 66]))


def make_grille():
    im = Image.new("RGB", (192, 192), (70, 72, 76))
    d = ImageDraw.Draw(im)
    for j in range(16):
        for i in range(16):
            x, y = i * 12 + (6 if j % 2 else 0), j * 12
            d.ellipse([x + 2, y + 2, x + 9, y + 9], fill=(14, 15, 17))
    return im


def make_sky():
    h = 512
    t = np.linspace(0, 1, h)[:, None] * np.ones((1, 512))
    a = ramp(t, [(0, (118, 160, 214)), (0.45, (180, 207, 236)), (0.72, (234, 231, 222)), (0.76, (150, 144, 128)), (1, (92, 98, 76))])
    cl = noise(512, h, 150, 40, 3) * noise(512, h, 60, 22, 4)
    a += np.where(t[:, :, None] < 0.6, np.clip(cl - 0.3, 0, 1)[:, :, None] * 130, 0)
    im = img(a)
    d = ImageDraw.Draw(im)
    rng = random.Random(9)
    x = 0
    while x < 512:
        w, hh = rng.randint(14, 46), rng.randint(14, 62)
        d.rectangle([x, 392 - hh, x + w, 400], fill=(138 + rng.randint(-14, 14), 138, 132))
        x += w + rng.randint(2, 14)
    return im.filter(ImageFilter.GaussianBlur(1.2))


# ------------------------------------------------------------------ screens
BG, PANEL, LINE = (9, 13, 22), (17, 24, 38), (38, 52, 76)
CY, BL, VI, GR, AM, TX, DIM = (66, 217, 255), (74, 128, 255), (160, 108, 255), (78, 214, 148), (246, 183, 86), (222, 232, 245), (112, 132, 160)


def panel(d, box, title, size=18):
    d.rounded_rectangle(box, 10, fill=PANEL, outline=LINE, width=2)
    d.text((box[0] + 16, box[1] + 10), title, font=font(size, "segoeuib.ttf"), fill=TX)


def spark(d, box, seed, color, fill=True, trend=0.5):
    rng = random.Random(seed)
    x0, y0, x1, y1 = box
    pts, v = [], 0.35
    n = 40
    for i in range(n):
        v = min(0.95, max(0.05, v + rng.uniform(-0.12, 0.12) + trend * 0.015))
        pts.append((x0 + (x1 - x0) * i / (n - 1), y1 - (y1 - y0) * v))
    if fill:
        d.polygon(pts + [(x1, y1), (x0, y1)], fill=tuple(int(c * 0.22 + PANEL[i] * 0.78) for i, c in enumerate(color)))
    d.line(pts, fill=color, width=3)


def bars(d, box, seed, color, n=14):
    rng = random.Random(seed)
    x0, y0, x1, y1 = box
    w = (x1 - x0) / n
    for i in range(n):
        h = (y1 - y0) * (0.2 + 0.75 * rng.random() * (0.5 + i / (2 * n)))
        d.rounded_rectangle([x0 + i * w + 3, y1 - h, x0 + (i + 1) * w - 3, y1], 3, fill=color)


def node(d, x, y, w, h, title, color, sub="", size=19):
    d.rounded_rectangle([x, y, x + w, y + h], 12, fill=(22, 31, 50), outline=color, width=3)
    d.ellipse([x + 12, y + h / 2 - 6, x + 24, y + h / 2 + 6], fill=color)
    d.text((x + 34, y + (h / 2 - size * 0.9 if sub else h / 2 - size * 0.65)), title, font=font(size, "segoeuib.ttf"), fill=TX)
    if sub:
        d.text((x + 34, y + h / 2 + 3), sub, font=font(int(size * 0.75)), fill=DIM)


def link(d, a, b, color):
    (x0, y0), (x1, y1) = a, b
    pts = []
    for i in range(25):
        t = i / 24
        s = t * t * (3 - 2 * t)
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * s))
    d.line(pts, fill=color, width=3)


CODE = ["from studio.agents import Planner, Retriever, Critic", "", "class ResearchPipeline:", '    """Plan, retrieve, draft, verify."""', "",
        "    def __init__(self, memory, tools):", "        self.planner = Planner(memory)", "        self.retriever = Retriever(index=memory.graph)",
        "        self.critic = Critic(threshold=0.82)", "", "    async def run(self, question: str):", "        plan = await self.planner.split(question)",
        "        evidence = await self.retriever.gather(plan)", "        draft = await self.compose(plan, evidence)",
        "        report = await self.critic.review(draft)", "        if not report.passed:", "            return await self.revise(draft, report)",
        "        return draft", "", "    async def compose(self, plan, evidence):", "        blocks = [e.cite() for e in evidence]",
        "        return await model.generate(plan, context=blocks)", "", "def evaluate(runs):", "    scores = [r.score for r in runs]",
        "    return sum(scores) / len(scores)"]


def code_block(d, x, y, w, h, size=17):
    f = font(size, "consola.ttf")
    kw = {"from", "import", "class", "def", "async", "await", "if", "not", "return", "for", "in"}
    for i, line in enumerate(CODE):
        yy = y + i * size * 1.42
        if yy > y + h - size:
            break
        d.text((x, yy), f"{i + 1:>3}", font=f, fill=(70, 86, 112))
        cx = x + size * 2.8
        for word in line.split(" "):
            col = VI if word in kw else (GR if word.startswith('"') or word.endswith('"""') else (CY if "(" in word else TX))
            if cx + d.textlength(word, font=f) > x + w:
                break
            d.text((cx, yy), word, font=f, fill=col)
            cx += d.textlength(word + " ", font=f)


def graph(d, box, seed, n=90):
    rng = random.Random(seed)
    x0, y0, x1, y1 = box
    hubs = [(rng.uniform(x0 + 80, x1 - 80), rng.uniform(y0 + 70, y1 - 70), c) for c in (CY, VI, GR, AM, BL)]
    for a in hubs:
        for b in hubs:
            if rng.random() < 0.35:
                d.line([a[:2], b[:2]], fill=(52, 72, 104), width=2)
    for _ in range(n):
        h = rng.choice(hubs)
        x = min(x1 - 8, max(x0 + 8, h[0] + rng.gauss(0, (x1 - x0) / 11)))
        y = min(y1 - 8, max(y0 + 8, h[1] + rng.gauss(0, (y1 - y0) / 9)))
        d.line([(h[0], h[1]), (x, y)], fill=(34, 50, 78), width=1)
        r = rng.uniform(2.5, 6)
        d.ellipse([x - r, y - r, x + r, y + r], fill=h[2])
    for x, y, c in hubs:
        d.ellipse([x - 16, y - 16, x + 16, y + 16], outline=c, width=4)
        d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=c)


def _desktop(title):
    im = Image.new("RGB", (1920, 1080), BG)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 1920, 46], fill=(14, 20, 32))
    d.text((24, 8), title, font=font(24), fill=DIM)
    d.text((1830, 8), "09:41", font=font(24), fill=DIM)
    return im, d


def make_scr_m1():
    im, d = _desktop("studio  -  research-pipeline")
    panel(d, (18, 62, 1240, 1062), "pipeline.py", 26)
    code_block(d, 40, 124, 1180, 920, 26)
    panel(d, (1260, 62, 1902, 520), "Evaluation score", 26)
    d.text((1286, 116), "87.4%", font=font(96, "segoeuib.ttf"), fill=CY)
    spark(d, (1286, 260, 1876, 494), 4, CY, trend=0.8)
    panel(d, (1260, 540, 1902, 1062), "Terminal", 26)
    for i, (t, c) in enumerate((("$ studio run --suite nightly", TX), ("  [ok] retrieval   128 docs", GR), ("  [ok] composition 6 sections", GR),
                                ("  [..] evaluation  41/50", AM), ("  mean 0.874 (+0.013)", CY))):
        d.text((1286, 604 + i * 52), t, font=font(27, "consola.ttf"), fill=c)
    return im


def make_scr_m2():
    im, d = _desktop("agents  -  live")
    panel(d, (18, 62, 1902, 600), "Agent workflow", 28)
    nodes = [(90, 270, "Intake", CY, "questions"), (500, 140, "Planner", VI, "4 steps"), (500, 420, "Retriever", BL, "128 sources"),
             (1010, 270, "Composer", GR, "drafting"), (1510, 270, "Critic", AM, "0.87 pass")]
    for a, b in ((0, 1), (0, 2), (1, 3), (2, 3), (3, 4)):
        link(d, (nodes[a][0] + 330, nodes[a][1] + 64), (nodes[b][0], nodes[b][1] + 64), (80, 110, 160))
    for x, y, t, c, s in nodes:
        node(d, x, y, 330, 128, t, c, s, 38)
    panel(d, (18, 620, 1902, 1062), "Knowledge graph", 28)
    graph(d, (60, 690, 1860, 1040), 12, 150)
    return im


def make_scr_m3():
    im, d = _desktop("operations")
    panel(d, (18, 62, 950, 540), "Throughput", 28)
    bars(d, (50, 150, 920, 510), 8, BL, 18)
    panel(d, (970, 62, 1902, 540), "Latency", 28)
    spark(d, (1000, 150, 1870, 510), 31, VI, trend=0.3)
    panel(d, (18, 560, 1902, 1062), "Release checklist", 28)
    for i, (t, c) in enumerate((("Evaluation suite green", GR), ("Safety review signed", GR), ("Load test at 2x traffic", AM), ("Docs published", CY), ("Rollback rehearsed", GR))):
        d.ellipse([60, 650 + i * 78, 96, 686 + i * 78], fill=c)
        d.text((130, 644 + i * 78), t, font=font(36), fill=TX)
    return im


def make_scr_tv():
    im = Image.new("RGB", (1920, 1080), BG)
    d = ImageDraw.Draw(im)
    d.text((70, 52), "Company overview", font=font(54, "segoeuib.ttf"), fill=TX)
    d.text((72, 126), "Product development  /  research  /  operations", font=font(26), fill=DIM)
    for i, (t, v, s, c) in enumerate((("Active experiments", "24", "+3 this week", CY), ("Model quality", "87.4", "evaluation suite", GR), ("Release train", "v2.6", "ships Friday", VI), ("Pipeline health", "99.2%", "last 30 days", AM))):
        x = 70 + i * 450
        panel(d, (x, 190, x + 420, 400), t, 24)
        d.text((x + 20, 238), v, font=font(78, "segoeuib.ttf"), fill=c)
        d.text((x + 22, 345), s, font=font(23), fill=DIM)
    panel(d, (70, 430, 1240, 1020), "Progress against roadmap", 26)
    spark(d, (100, 520, 1210, 990), 21, CY, trend=0.8)
    spark(d, (100, 520, 1210, 990), 33, VI, fill=False, trend=0.5)
    panel(d, (1270, 430, 1840, 1020), "Workstreams", 26)
    for i, (t, p, c) in enumerate((("Retrieval", 0.82, CY), ("Agents", 0.64, VI), ("Interface", 0.91, GR), ("Evaluation", 0.55, AM), ("Deployment", 0.73, BL))):
        y = 500 + i * 100
        d.text((1296, y), t, font=font(26), fill=TX)
        d.text((1750, y), f"{int(p * 100)}%", font=font(26), fill=DIM)
        d.rounded_rectangle([1296, y + 46, 1812, y + 62], 8, fill=(30, 42, 62))
        d.rounded_rectangle([1296, y + 46, 1296 + 516 * p, y + 62], 8, fill=c)
    return im


def _mountains(d, w, base, amp, seed, color):
    rng = random.Random(seed)
    pts = [(0, 1080)]
    x, y = 0, base
    while x <= w + 80:
        pts.append((x, y))
        x += rng.randint(40, 110)
        y = base + rng.uniform(-amp, amp)
    d.polygon(pts + [(w, 1080)], fill=color)


def make_scr_tv_movie():
    t = np.linspace(0, 1, 1080)[:, None] * np.ones((1, 1920))
    im = img(ramp(t, [(0, (9, 12, 40)), (0.35, (54, 40, 94)), (0.55, (178, 80, 92)), (0.68, (250, 150, 88)), (1, (60, 30, 40))]))
    d = ImageDraw.Draw(im)
    d.ellipse([1180, 500, 1420, 740], fill=(255, 205, 140))
    for base, amp, seed, col in ((700, 130, 1, (92, 52, 84)), (790, 90, 2, (56, 33, 60)), (900, 60, 3, (24, 15, 32))):
        _mountains(d, 1920, base, amp, seed, col)
    d.rectangle([0, 0, 1920, 100], fill=(0, 0, 0))
    d.rectangle([0, 980, 1920, 1080], fill=(0, 0, 0))
    return im


def make_scr_tv_game():
    t = np.linspace(0, 1, 1080)[:, None] * np.ones((1, 1920))
    im = img(ramp(t, [(0, (6, 4, 28)), (0.45, (70, 12, 98)), (0.52, (240, 54, 150)), (0.53, (8, 6, 22)), (1, (16, 8, 38))]))
    d = ImageDraw.Draw(im)
    d.ellipse([760, 250, 1160, 650], fill=(255, 130, 90))
    for k in range(9):
        d.rectangle([740, 440 + k * 24, 1180, 440 + k * 24 + 3 + k], fill=(150, 32, 120))
    d.rectangle([0, 572, 1920, 1080], fill=(10, 6, 28))
    for i in range(-14, 15):
        d.line([(960 + i * 26, 572), (960 + i * 330, 1080)], fill=(70, 60, 210), width=3)
    y, s = 572.0, 4.0
    while y < 1080:
        d.line([(0, y), (1920, y)], fill=(70, 60, 210), width=3)
        y += s
        s *= 1.32
    d.polygon([(790, 960), (880, 850), (1040, 850), (1130, 960), (1070, 985), (850, 985)], fill=(20, 24, 50), outline=CY, width=6)
    d.rectangle([830, 940, 900, 958], fill=(255, 70, 120))
    d.rectangle([1020, 940, 1090, 958], fill=(255, 70, 120))
    d.text((70, 50), "LAP 3/5", font=font(52, "segoeuib.ttf"), fill=TX)
    d.text((1580, 50), "247 km/h", font=font(52, "segoeuib.ttf"), fill=CY)
    return im


def make_scr_aux():
    im = Image.new("RGB", (900, 1600), BG)
    d = ImageDraw.Draw(im)
    d.text((44, 40), "AI workflows", font=font(58, "segoeuib.ttf"), fill=TX)
    d.text((46, 118), "orchestration  -  today", font=font(30), fill=DIM)
    items = [("Ingest", CY, "documents and meetings"), ("Understand", BL, "chunk, embed, link"), ("Plan", VI, "break down the goal"), ("Build", GR, "code and content"), ("Verify", AM, "tests and critique"), ("Ship", CY, "release and measure")]
    for i, (t, c, s) in enumerate(items):
        y = 200 + i * 168
        if i < len(items) - 1:
            d.line([(450, y + 120), (450, y + 168)], fill=(80, 110, 160), width=5)
        node(d, 130, y, 640, 120, t, c, s, 38)
    panel(d, (44, 1240, 856, 1556), "Runs per day", 32)
    bars(d, (70, 1330, 830, 1530), 5, BL, 18)
    return im


def make_scr_d43():
    im = Image.new("RGB", (1600, 900), BG)
    d = ImageDraw.Draw(im)
    d.text((44, 28), "Research map  -  cognition x machine learning", font=font(42, "segoeuib.ttf"), fill=TX)
    panel(d, (40, 100, 1090, 862), "Concept graph", 24)
    graph(d, (70, 150, 1060, 840), 44, 220)
    panel(d, (1110, 100, 1560, 470), "Reading velocity", 24)
    bars(d, (1135, 180, 1535, 445), 15, VI)
    panel(d, (1110, 490, 1560, 862), "Open questions", 24)
    for i, t in enumerate(("Long-context memory", "Agent evaluation", "Attention and focus", "Tool reliability", "On-device models", "Interface design")):
        d.ellipse([1136, 556 + i * 49, 1150, 570 + i * 49], fill=(CY, VI, GR, AM, BL, CY)[i])
        d.text((1166, 546 + i * 49), t, font=font(25), fill=TX)
    return im


def make_scr_mac():
    im = Image.new("RGB", (1400, 900), (238, 236, 231))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 300, 900], fill=(224, 221, 214))
    for i, t in enumerate(("Inbox", "Product", "Research", "Hiring", "Finance", "Journal")):
        d.text((40, 90 + i * 54), t, font=font(28, "segoeuib.ttf" if i == 1 else "segoeui.ttf"), fill=(50, 50, 55))
    d.text((360, 70), "Product brief", font=font(56, "georgiab.ttf"), fill=(28, 28, 32))
    rng = random.Random(3)
    y = 180
    while y < 840:
        if rng.random() < 0.12:
            y += 34
            d.rounded_rectangle([360, y, 360 + rng.randint(200, 340), y + 22], 4, fill=(70, 74, 86))
            y += 50
        d.rounded_rectangle([360, y, 360 + rng.randint(600, 960), y + 13], 4, fill=(150, 150, 156))
        y += 34
    return im


def framed(lines, seed):
    im = Image.new("RGB", (720, 900), (236, 231, 219))
    d = ImageDraw.Draw(im)
    d.rectangle([36, 36, 684, 864], outline=(168, 138, 86), width=3)
    f = font(78, "georgia.ttf")
    y = 450 - len(lines) * 56
    for t in lines:
        d.text((360, y), t, font=f, fill=(34, 32, 30), anchor="ma")
        y += 112
    d.line([(300, y + 40), (420, y + 40)], fill=(168, 138, 86), width=5)
    return im


def make_brand(text="FOUNDER STUDIO"):
    im = Image.new("RGB", (1320, 520), (20, 20, 23))
    d = ImageDraw.Draw(im)
    gold = (214, 175, 112)
    cx, cy, r = 660, 170, 92
    hexa = [(cx + r * math.cos(math.radians(60 * i - 90)), cy + r * math.sin(math.radians(60 * i - 90))) for i in range(6)]
    d.line(hexa + hexa[:1], fill=gold, width=9, joint="curve")
    d.line([hexa[5], (cx, cy), hexa[1]], fill=gold, width=9, joint="curve")
    d.line([(cx, cy), hexa[3]], fill=gold, width=9)
    d.ellipse([cx - 15, cy - 15, cx + 15, cy + 15], fill=gold)
    size = 96
    while size > 30:
        f = font(size, "bahnschrift.ttf")
        spacing = size * 0.22
        w = sum(d.textlength(c, font=f) + spacing for c in text) - spacing
        if w <= 1200:
            break
        size -= 4
    x = 660 - w / 2
    for c in text:
        d.text((x, 370), c, font=f, fill=(236, 224, 200), anchor="lm")
        x += d.textlength(c, font=f) + spacing
    return im


# ------------------------------------------------------------------ detailed equipment
def make_brushed():
    a = 34 + noise(512, 512, 160, 1.3, 61) * 22 + noise(512, 512, 40, 0.8, 62) * 10
    return img(np.stack([a, a + 1, a + 4], axis=-1))


def make_vent():
    s = 256
    im = Image.new("RGB", (s, s), (46, 48, 52))
    d = ImageDraw.Draw(im)
    step = 32
    for r in range(-1, 10):
        for c in range(-1, 10):
            x, y = c * step + (r % 2) * step / 2, r * step
            d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=(3, 3, 4))
    return im


def make_pcb():
    rng = random.Random(41)
    im = Image.new("RGB", (768, 768), (13, 18, 22))
    d = ImageDraw.Draw(im)
    for _ in range(240):
        x, y = rng.randrange(0, 768, 8), rng.randrange(0, 768, 8)
        l = rng.randrange(24, 180, 8)
        col = (30, 46, 52)
        d.line([(x, y), (x + l, y), (x + l + 24, y + 24)], fill=col, width=2)
        d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(120, 110, 70))
    for _ in range(90):
        x, y = rng.randrange(0, 730), rng.randrange(0, 730)
        w, h = rng.choice([(14, 8), (22, 22), (36, 12), (8, 18)])
        d.rectangle([x, y, x + w, y + h], fill=rng.choice([(5, 5, 7), (70, 72, 78), (34, 30, 24)]))
    return im


def make_belt():
    a = 22 + noise(256, 256, 4, 4, 71) * 16
    for y in range(0, 256, 16):
        a[y:y + 3] += 9
    return img(np.stack([a, a, a + 2], axis=-1))


def make_pages():
    a = 232 - noise(256, 128, 300, 1.2, 81) * 34
    return img(np.stack([a, a - 5, a - 18], axis=-1))


def _leaf(base, vein, rib, seed, gloss=True):
    w, h = 512, 1024
    n = noise(w, h, 60, 90, seed) - 0.5
    f = noise(w, h, 7, 7, seed + 1) - 0.5
    a = np.zeros((h, w, 3)) + np.array(base, dtype=float)
    a += (n * 26 + f * 9)[..., None] * np.array([0.7, 1.0, 0.5])
    xx = np.abs(np.arange(w) - w / 2) / (w / 2)
    a *= (1.0 - 0.18 * xx ** 2)[None, :, None]
    im = img(a)
    d = ImageDraw.Draw(im, "RGBA")
    # u runs across the leaf, v from stalk (bottom) to tip (top)
    for k in range(17):
        y = h - 70 - k * 54
        for s in (-1, 1):
            pts = [(w / 2, y), (w / 2 + s * 90, y - 30), (w / 2 + s * 180, y - 74), (w / 2 + s * 248, y - 128)]
            d.line(pts, fill=vein + (150,), width=4, joint="curve")
    d.polygon([(w / 2 - 15, h), (w / 2 - 2, 0), (w / 2 + 2, 0), (w / 2 + 15, h)], fill=rib + (255,))
    return im.filter(ImageFilter.GaussianBlur(0.7))


def make_leaf_deep():
    return _leaf((24, 62, 34), (70, 118, 66), (112, 146, 84), 91)


def make_leaf_mid():
    return _leaf((44, 94, 42), (104, 150, 78), (150, 178, 100), 93)


def make_leaf_under():
    return _leaf((98, 128, 74), (140, 166, 108), (150, 96, 74), 95)


def make_bark():
    a = noise(256, 512, 40, 6, 97) * 40 + noise(256, 512, 8, 30, 98) * 36
    return img(np.stack([58 + a, 46 + a * 0.85, 32 + a * 0.6], axis=-1))


def make_soil():
    a = noise(512, 512, 9, 9, 99) * 46 + noise(512, 512, 30, 30, 100) * 26
    return img(np.stack([16 + a, 11 + a * 0.75, 7 + a * 0.55], axis=-1))


KEY_ROWS = [
    ["esc", "F1", "F2", "F3", "F4", "F5", "F6", "F7", "F8", "F9", "F10", "F11", "F12", "del"],
    ["`", "1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "-", "=", "\u232b"],
    ["tab", "Q", "W", "E", "R", "T", "Y", "U", "I", "O", "P", "[", "]", "\\"],
    ["caps", "A", "S", "D", "F", "G", "H", "J", "K", "L", ";", "'", "return"],
    ["shift", "Z", "X", "C", "V", "B", "N", "M", ",", ".", "/", "shift", "\u2191"],
    ["ctrl", "fn", "alt", "cmd", "", "cmd", "alt", "\u2190", "\u2193", "\u2192"],
]
KEY_COLS, KEY_CELL = 8, 128


def key_slots():
    """Legend -> cell index in the key atlas."""
    names = []
    for row in KEY_ROWS:
        for k in row:
            if k not in names:
                names.append(k)
    return {k: i for i, k in enumerate(names)}


def _atlas(bg, fg):
    slots = key_slots()
    rows = (len(slots) + KEY_COLS - 1) // KEY_COLS
    im = Image.new("RGB", (KEY_COLS * KEY_CELL, rows * KEY_CELL), bg)
    d = ImageDraw.Draw(im)
    for k, i in slots.items():
        x, y = (i % KEY_COLS) * KEY_CELL + KEY_CELL / 2, (i // KEY_COLS) * KEY_CELL + KEY_CELL / 2
        d.text((x, y), k, font=font(54 if len(k) == 1 else 31, "segoeui.ttf"), fill=fg, anchor="mm")
    return im


def make_keys():
    return _atlas((24, 25, 28), (226, 230, 236))


def make_keys_mac():
    return _atlas((10, 10, 12), (214, 216, 220))


def _mark(text, size, bg, fg, font_name="bahnschrift.ttf", pt=None, italic=0.0):
    im = Image.new("RGB", size, bg)
    d = ImageDraw.Draw(im)
    pt = pt or int(size[1] * 0.72)
    f = font(pt, font_name)
    while d.textlength(text, font=f) > size[0] * 0.92 and pt > 12:
        pt -= 4
        f = font(pt, font_name)
    d.text((size[0] / 2, size[1] / 2), text, font=f, fill=fg, anchor="mm")
    if italic:
        im = im.transform(size, Image.AFFINE, (1, italic, -italic * size[1] / 2, 0, 1, 0), fillcolor=bg, resample=Image.BICUBIC)
    return im


def make_mark_msi():
    return _mark("msi", (384, 128), (18, 19, 21), (196, 200, 206), "ariblk.ttf", italic=0.32)


def make_mark_msi_chin():
    return _mark("msi", (384, 128), (115, 118, 124), (18, 18, 20), "ariblk.ttf", italic=0.32)


def make_mark_mpg():
    return _mark("MPG", (384, 128), (52, 54, 58), (14, 14, 16), "ariblk.ttf", italic=0.42)


def make_mark_mag():
    return _mark("msi", (256, 256), (22, 23, 25), (170, 172, 178), "ariblk.ttf", pt=100, italic=0.32)


def make_mark_ps():
    return _mark("PS", (256, 128), (228, 230, 234), (74, 78, 86), "ariblk.ttf", italic=0.2)


def make_mark_pro():
    return _mark("PRO", (256, 96), (7, 8, 10), (178, 182, 190), "bahnschrift.ttf")


def make_mark_dot():
    im = Image.new("RGB", (256, 256), (115, 118, 124))
    d = ImageDraw.Draw(im)
    d.ellipse([58, 58, 198, 198], fill=(168, 172, 178))
    d.ellipse([92, 92, 164, 164], fill=(115, 118, 124))
    return im


def make_mark_ifc():
    im = Image.new("RGB", (512, 320), (52, 54, 59))
    d = ImageDraw.Draw(im)
    d.text((26, 26), "STUDIO INTERFACE", font=font(36, "bahnschrift.ttf"), fill=(230, 232, 236))
    for i, t in enumerate(("GAIN 1", "GAIN 2", "MONITOR")):
        d.text((40 + i * 160, 250), t, font=font(28, "bahnschrift.ttf"), fill=(190, 194, 200))
    for i in range(18):
        col = (70, 220, 130) if i < 12 else (240, 190, 60) if i < 15 else (230, 70, 60)
        d.rectangle([40 + i * 24, 120, 54 + i * 24, 150], fill=col)
    return im


def make_mark_studio():
    return _mark("STUDIO", (512, 128), (18, 19, 21), (150, 154, 160), "bahnschrift.ttf")


def make_rgb_strip():
    x = np.linspace(0, 1, 768)
    c = ramp(x, [(0, (30, 90, 230)), (0.35, (110, 60, 220)), (0.65, (190, 50, 200)), (1, (240, 40, 110))])
    im = img(np.repeat(c[None, :, :] * 0.55, 128, axis=0))
    d = ImageDraw.Draw(im)
    d.text((384, 62), "msi", font=font(96, "ariblk.ttf"), fill=(250, 250, 255), anchor="mm")
    return im.transform(im.size, Image.AFFINE, (1, 0.3, -19, 0, 1, 0), resample=Image.BICUBIC)


def make_scr_phone():
    y = np.linspace(0, 1, 640)[:, None]
    c = ramp(y[:, 0], [(0, (24, 30, 66)), (0.6, (88, 54, 120)), (1, (214, 120, 90))])
    im = img(np.repeat(c[:, None, :], 300, axis=1))
    d = ImageDraw.Draw(im)
    d.text((150, 120), "09:41", font=font(84, "segoeuib.ttf"), fill=(255, 255, 255), anchor="mm")
    d.rounded_rectangle([105, 14, 195, 40], 13, fill=(0, 0, 0))
    return im


def make_scr_pad():
    im = Image.new("RGB", (384, 192), (4, 8, 12))
    d = ImageDraw.Draw(im)
    d.text((100, 80), "3.0", font=font(90, "bahnschrift.ttf"), fill=(80, 220, 255), anchor="mm")
    d.text((100, 150), "km/h", font=font(34), fill=(150, 170, 190), anchor="mm")
    d.text((280, 80), "24:10", font=font(60, "bahnschrift.ttf"), fill=(240, 244, 248), anchor="mm")
    d.text((280, 150), "time", font=font(34), fill=(150, 170, 190), anchor="mm")
    return im


def make_scr_iphone():
    """Original lock-screen artwork at the display's proportions."""
    w, h = 660, 1434
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    base = ramp(yy / h, [(0, (7, 9, 22)), (0.45, (20, 20, 52)), (0.75, (58, 30, 66)), (1, (18, 10, 24))])
    for cx, cy, rx, ry, col in ((130, 960, 420, 250, (240, 112, 44)), (560, 780, 330, 280, (96, 76, 220)), (400, 1180, 420, 190, (226, 60, 110)), (80, 560, 260, 220, (30, 110, 170))):
        g = np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy + 46 * np.sin(xx / 90.0)) / ry) ** 2) * 2.1)
        base = base + g[..., None] * (np.array(col, dtype=float) - base) * 0.78
    im = img(base)
    d = ImageDraw.Draw(im, "RGBA")
    d.text((330, 168), "Saturday 28 November", font=font(34, "segoeui.ttf"), fill=(235, 236, 244, 230), anchor="mm")
    d.text((330, 300), "9:41", font=font(188, "segoeuib.ttf"), fill=(250, 250, 255, 238), anchor="mm")
    d.text((56, 66), "9:41", font=font(30, "segoeuib.ttf"), fill=(255, 255, 255, 235), anchor="lm")
    for i in range(4):
        d.rounded_rectangle([516 + i * 13, 74 - i * 5, 524 + i * 13, 78], 2, fill=(255, 255, 255, 235))
    d.rounded_rectangle([578, 54, 628, 78], 7, outline=(255, 255, 255, 200), width=3)
    d.rounded_rectangle([583, 59, 614, 73], 4, fill=(255, 255, 255, 235))
    d.rounded_rectangle([44, 1060, 616, 1190], 34, fill=(255, 255, 255, 44))
    d.text((80, 1096), "Studio", font=font(32, "segoeuib.ttf"), fill=(255, 255, 255, 235), anchor="lm")
    d.text((80, 1146), "Recording starts at 10:30", font=font(30), fill=(235, 235, 245, 220), anchor="lm")
    for x in (100, 560):
        d.ellipse([x - 46, 1270, x + 46, 1362], fill=(0, 0, 0, 110))
    d.rectangle([92, 1296, 108, 1336], fill=(255, 255, 255, 230))
    d.rounded_rectangle([536, 1298, 584, 1334], 8, outline=(255, 255, 255, 230), width=4)
    d.ellipse([550, 1306, 570, 1326], outline=(255, 255, 255, 230), width=4)
    d.rounded_rectangle([205, 1402, 455, 1413], 5, fill=(255, 255, 255, 235))
    return im


MAKERS = {
    "scr_iphone": make_scr_iphone,
    **{n[5:]: f for n, f in list(globals().items()) if n.startswith("make_") and (n[5:].startswith(("mark_", "leaf_")) or n[5:] in
       ("brushed", "vent", "pcb", "belt", "pages", "bark", "soil", "keys", "keys_mac", "rgb_strip", "scr_phone", "scr_pad"))},
    "walnut": make_walnut, "oak": make_oak, "floor": make_floor, "fabric": make_fabric, "leather": make_leather, "plaster": make_plaster,
    "rug": make_rug, "grille": make_grille, "sky": make_sky, "scr_m1": make_scr_m1, "scr_m2": make_scr_m2, "scr_m3": make_scr_m3, "scr_tv": make_scr_tv, "scr_tv_movie": make_scr_tv_movie,
    "scr_tv_game": make_scr_tv_game, "scr_aux": make_scr_aux, "scr_d43": make_scr_d43, "scr_mac": make_scr_mac,
    "quote1": lambda: framed(["BUILD", "WHAT", "OUTLASTS", "YOU"], 1), "quote2": lambda: framed(["THINK", "FROM FIRST", "PRINCIPLES"], 2),
    "quote3": lambda: framed(["DEEP", "WORK", "COMPOUNDS"], 3), "quote4": lambda: framed(["CLARITY", "BEFORE", "VELOCITY"], 4),
    "brand": make_brand,
}


def generate(brand="FOUNDER STUDIO", out=OUT, only=None):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    for name, fn in MAKERS.items():
        if only and name not in only:
            continue
        (make_brand(brand) if name == "brand" else fn()).save(out / f"{name}.png")
    return out
