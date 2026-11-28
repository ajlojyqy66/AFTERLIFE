from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import CMYKColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)
PDF = OUT / "AFTERLIFE_Pafta_01_48x33cm.pdf"

FONT_DIR = Path("/Users/robinpolat/Library/Fonts")
pdfmetrics.registerFont(TTFont("Haas", str(FONT_DIR / "NeueHaasDisplayRoman.ttf")))
pdfmetrics.registerFont(TTFont("HaasMedium", str(FONT_DIR / "NeueHaasDisplayMediu.ttf")))
pdfmetrics.registerFont(TTFont("HaasBold", str(FONT_DIR / "NeueHaasDisplayBold.ttf")))

W, H = 480 * mm, 330 * mm
c = canvas.Canvas(str(PDF), pagesize=(W, H), pageCompression=1)
c.setTitle("AFTERLIFE | 01 - Atıl Donanım")
c.setAuthor("AFTERLIFE")
c.setSubject("48 x 33 cm yatay, Türkçe ilk sunum paftası")

# CMYK palette; the board is fully vector, including the device diagrams.
INK = CMYKColor(0, 0, 0, 90)
MID = CMYKColor(0, 0, 0, 53)
LIGHT = CMYKColor(0, 0, 0, 23)
FAINT = CMYKColor(0, 0, 0, 10)
ACCENT = CMYKColor(0, 72, 78, 7)
PAPER = CMYKColor(0, 0, 0, 0)


def xy(x, y):
    return x * mm, H - y * mm


def line(x1, y1, x2, y2, color=LIGHT, width=0.5):
    c.setStrokeColor(color)
    c.setLineWidth(width)
    c.line(*xy(x1, y1), *xy(x2, y2))


def rect(x, y, w, h, stroke=LIGHT, fill=None, width=0.7, radius=0):
    c.setLineWidth(width)
    if stroke:
        c.setStrokeColor(stroke)
    c.setFillColor(fill or PAPER)
    fn = c.roundRect if radius else c.rect
    if radius:
        fn(x * mm, H - (y + h) * mm, w * mm, h * mm, radius * mm,
           stroke=1 if stroke else 0, fill=1 if fill else 0)
    else:
        fn(x * mm, H - (y + h) * mm, w * mm, h * mm,
           stroke=1 if stroke else 0, fill=1 if fill else 0)


def dot(x, y, radius=0.9, color=ACCENT):
    c.setFillColor(color)
    c.circle(*xy(x, y), radius * mm, stroke=0, fill=1)


def text(x, y, value, size, font="Haas", color=INK, tracking=None):
    c.setFillColor(color)
    t = c.beginText(*xy(x, y))
    t.setFont(font, size)
    if tracking is not None:
        t.setCharSpace(tracking)
    t.textOut(value)
    c.drawText(t)


def chip(x, y, w, h, accent=False):
    color = ACCENT if accent else MID
    rect(x, y, w, h, color, None, 0.7, 0.6)
    pitch = min(2.8, h / 4)
    for i in range(1, int(h / pitch)):
        yy = y + i * pitch
        line(x - 1.4, yy, x, yy, color, 0.45)
        line(x + w, yy, x + w + 1.4, yy, color, 0.45)


def laptop():
    x, y = 28, 187
    rect(x, y, 107, 69, INK, None, 1.1, 2)
    rect(x + 4, y + 4, 99, 61, LIGHT, None, 0.5, 0.8)
    chip(x + 39, y + 17, 24, 21, True)
    rect(x + 11, y + 17, 17, 27, LIGHT, None, 0.65, 0.4)
    rect(x + 75, y + 15, 18, 5, MID, None, 0.65)
    rect(x + 75, y + 23, 18, 5, MID, None, 0.65)
    line(x + 30, y + 31, x + 38, y + 31, LIGHT)
    line(x + 65, y + 26, x + 74, y + 26, LIGHT)
    line(x + 51, y + 40, x + 51, y + 54, LIGHT)
    line(x + 51, y + 54, x + 85, y + 54, LIGHT)
    dot(x + 85, y + 54, 0.8)
    # The keyboard/base gives the outline a readable laptop silhouette.
    line(x - 5, y + 70, x + 112, y + 70, INK, 1.0)
    line(x - 5, y + 70, x + 3, y + 74, INK, 1.0)
    line(x + 112, y + 70, x + 104, y + 74, INK, 1.0)
    line(x + 3, y + 74, x + 104, y + 74, INK, 1.0)


def tablet():
    x, y = 152, 181
    rect(x, y, 54, 77, INK, None, 1.1, 3)
    rect(x + 3.5, y + 4, 47, 69, LIGHT, None, 0.55, 1.2)
    chip(x + 22, y + 16, 12, 15, True)
    rect(x + 8, y + 36, 35, 27, LIGHT, None, 0.7, 1)
    line(x + 13, y + 21, x + 21, y + 21, LIGHT)
    line(x + 34, y + 24, x + 43, y + 24, LIGHT)
    dot(x + 43, y + 24, 0.8)
    line(x + 28, y + 31, x + 28, y + 35, LIGHT)
    dot(x + 27, y + 7, 0.65, MID)


def phone():
    x, y = 220, 190
    rect(x, y, 31, 67, INK, None, 1.1, 3.3)
    rect(x + 3, y + 4, 25, 58, LIGHT, None, 0.5, 1)
    chip(x + 8, y + 15, 9, 11, True)
    rect(x + 6, y + 33, 19, 20, LIGHT, None, 0.6, 0.6)
    line(x + 17, y + 21, x + 23, y + 21, LIGHT)
    dot(x + 23, y + 21, 0.7)
    dot(x + 15.5, y + 7.4, 0.65, MID)


def component(x, y, title, subtitle, icon):
    # Small consistent engineering glyphs keep the inventory compact.
    if icon == "chip":
        chip(x, y - 7.5, 9, 9, True)
    elif icon == "memory":
        rect(x, y - 6.5, 13, 6.2, ACCENT, None, 0.65, 0.3)
        for dx in (3.0, 6.5, 10.0):
            line(x + dx, y - 6, x + dx, y - 1, ACCENT, 0.45)
    elif icon == "camera":
        rect(x, y - 7, 12, 8, ACCENT, None, 0.65, 0.5)
        c.setStrokeColor(ACCENT)
        c.setLineWidth(0.65)
        c.circle(*xy(x + 6, y - 3), 2.1 * mm, fill=0, stroke=1)
    elif icon == "mic":
        rect(x + 3.5, y - 7.8, 5, 7, ACCENT, None, 0.65, 2)
        line(x + 6, y - 0.8, x + 6, y + 1.8, ACCENT, 0.65)
        line(x + 2.3, y + 1.8, x + 9.7, y + 1.8, ACCENT, 0.65)
    elif icon == "sensor":
        dot(x + 6, y - 3, 1.1)
        c.setStrokeColor(ACCENT)
        c.setLineWidth(0.65)
        for r in (3.5, 6):
            c.circle(*xy(x + 6, y - 3), r * mm, fill=0, stroke=1)
    elif icon == "network":
        for dx, yy, rr in ((2, y - 3, 0.8), (7, y - 7, 0.8), (12, y - 3, 0.8)):
            dot(x + dx, yy, rr)
        line(x + 2, y - 3, x + 7, y - 7, ACCENT, 0.6)
        line(x + 7, y - 7, x + 12, y - 3, ACCENT, 0.6)
    text(x + 19, y - 2.5, title, 17.5, "HaasMedium", INK)
    text(x + 19, y + 5, subtitle, 10.5, "Haas", MID)


# Header and title.
text(24, 22.5, "AFTERLIFE", 17.5, "HaasBold", INK, 1.2)
text(391, 22.5, "01 / 04", 12.5, "HaasMedium", MID, 0.8)
text(423, 22.5, "PROBLEM", 12.5, "HaasMedium", MID, 0.7)
line(24, 31.5, 456, 31.5, INK, 0.8)

rect(24, 48.5, 4.8, 4.8, None, ACCENT)
text(34, 52.5, "ATIL DONANIM", 12, "HaasMedium", ACCENT, 1.1)
text(24, 84, "Ürün olarak eskidi.", 55, "HaasMedium")
text(24, 107, "Donanım olarak hâlâ değerli.", 55, "HaasMedium")
text(24, 128, "Kullanım dışı kalan elektroniklerin içinde işlemci, bellek ve sensörler", 18, "Haas", MID)
text(24, 137.5, "gibi işe yarayabilecek parçalar bulunur.", 18, "Haas", MID)

# Diagram: familiar retired devices, then an inventory of their remaining parts.
line(24, 158, 456, 158, LIGHT, 0.65)
text(24, 173, "KULLANIM DIŞI CİHAZLAR", 11.5, "HaasMedium", MID, 0.9)
text(281, 173, "İÇLERİNDE KALANLAR", 11.5, "HaasMedium", MID, 0.9)

laptop()
tablet()
phone()

text(28, 273, "DİZÜSTÜ", 10.5, "HaasMedium", MID, 0.6)
text(152, 273, "TABLET", 10.5, "HaasMedium", MID, 0.6)
text(220, 273, "TELEFON", 10.5, "HaasMedium", MID, 0.6)

line(259, 222, 273, 222, ACCENT, 1.0)
line(269, 218, 273, 222, ACCENT, 1.0)
line(269, 226, 273, 222, ACCENT, 1.0)

component(284, 199, "İşlemci", "hesaplama", "chip")
component(370, 199, "Bellek", "veri işleme", "memory")
component(284, 229, "Kamera", "görüntü", "camera")
component(370, 229, "Mikrofon", "ses", "mic")
component(284, 259, "Sensörler", "çevre verisi", "sensor")
component(370, 259, "Bağlantı", "iletişim", "network")

line(24, 288.5, 456, 288.5, INK, 0.8)
rect(24, 301, 4.8, 4.8, None, ACCENT)
text(34, 306, "Kullanım dışı, işlevsiz demek değildir.", 27.5, "HaasMedium")
text(429, 306, "01", 13, "HaasMedium", MID)

c.showPage()
c.save()
print(PDF)
