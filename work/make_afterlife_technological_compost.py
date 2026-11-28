from pathlib import Path
import subprocess

from PIL import Image, ImageOps
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import CMYKColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "work" / "assets"
PREP = ROOT / "work" / "technological_compost_prepared_v3"
OUT = ROOT / "outputs"
PREP.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)

FONT_DIR = Path("/Users/robinpolat/Library/Fonts")
pdfmetrics.registerFont(TTFont("Haas", str(FONT_DIR / "NeueHaasDisplayRoman.ttf")))
pdfmetrics.registerFont(TTFont("HaasMedium", str(FONT_DIR / "NeueHaasDisplayMediu.ttf")))
pdfmetrics.registerFont(TTFont("HaasBold", str(FONT_DIR / "NeueHaasDisplayBold.ttf")))

W, H = 480 * mm, 330 * mm
BLACK = CMYKColor(0, 0, 0, 0.95)
DARK = CMYKColor(0, 0, 0, 0.76)
GRAY = CMYKColor(0, 0, 0, 0.52)
LIGHT = CMYKColor(0, 0, 0, 0.14)
PALE = CMYKColor(0, 0, 0, 0.055)
ORANGE = CMYKColor(0, 0.72, 0.95, 0)
WHITE = CMYKColor(0, 0, 0, 0)

IMAGES = {
    "old_devices": ASSETS / "old_phones.jpg",
    "phone_teardown": ASSETS / "phone_teardown.jpg",
    "phone_parts": ASSETS / "phone_parts.jpg",
    "phone_board": ASSETS / "phone_circuit.jpg",
    "laptop_board": ASSETS / "macbook_teardown.jpg",
    "console_board": ASSETS / "ps2_board.jpg",
    "organism": ASSETS / "compute_organism_cutout_tall.png",
}


def P(x, y):
    return x * mm, H - y * mm


def txt(c, x, y, value, size, font="Haas", color=BLACK):
    c.setFillColor(color)
    c.setFont(font, size)
    c.drawString(*P(x, y), value)


def right_txt(c, x, y, value, size, font="Haas", color=BLACK):
    c.setFillColor(color)
    c.setFont(font, size)
    c.drawRightString(*P(x, y), value)


def wrap(value, font, size, width_mm):
    rows, current = [], ""
    width_pt = width_mm * mm
    for word in value.split():
        candidate = word if not current else f"{current} {word}"
        if pdfmetrics.stringWidth(candidate, font, size) <= width_pt:
            current = candidate
        else:
            if current:
                rows.append(current)
            current = word
    if current:
        rows.append(current)
    return rows


def wrapped(c, x, y, value, size, width_mm, leading_mm, font="Haas", color=BLACK, max_lines=None):
    rows = wrap(value, font, size, width_mm)
    if max_lines:
        rows = rows[:max_lines]
    for i, row in enumerate(rows):
        txt(c, x, y + i * leading_mm, row, size, font, color)
    return y + len(rows) * leading_mm


def rule(c, x, y, width, color=LIGHT, stroke=0.35):
    c.setStrokeColor(color)
    c.setLineWidth(stroke)
    c.line(x * mm, H - y * mm, (x + width) * mm, H - y * mm)


def prep_image(key, wmm, hmm, mode="cover", focus=(0.5, 0.5)):
    suffix = "png" if key == "organism" else "jpg"
    dst = PREP / f"{key}_{round(wmm*10)}x{round(hmm*10)}_{mode}_{round(focus[0]*100)}_{round(focus[1]*100)}.{suffix}"
    if dst.exists():
        return dst
    im = ImageOps.exif_transpose(Image.open(IMAGES[key]))
    target = (max(1, round(wmm / 25.4 * 300)), max(1, round(hmm / 25.4 * 300)))
    if mode == "cover":
        out = ImageOps.fit(im, target, Image.Resampling.LANCZOS, centering=focus)
    else:
        scale = min(target[0] / im.width, target[1] / im.height)
        fitted = im.resize(
            (max(1, round(im.width * scale)), max(1, round(im.height * scale))),
            Image.Resampling.LANCZOS,
        )
        canvas_mode = "RGBA" if "A" in fitted.mode else "RGB"
        fill = (255, 255, 255, 0) if canvas_mode == "RGBA" else "white"
        out = Image.new(canvas_mode, target, fill)
        out.paste(
            fitted,
            ((target[0] - fitted.width) // 2, (target[1] - fitted.height) // 2),
            fitted if "A" in fitted.mode else None,
        )
    if suffix == "png":
        out.save(dst, "PNG", dpi=(300, 300))
    else:
        out.convert("RGB").save(dst, "JPEG", quality=95, subsampling=0, dpi=(300, 300))
    return dst


def draw_image(c, key, x, y, w, h, mode="cover", focus=(0.5, 0.5)):
    c.drawImage(
        ImageReader(str(prep_image(key, w, h, mode, focus))),
        x * mm,
        H - (y + h) * mm,
        width=w * mm,
        height=h * mm,
        preserveAspectRatio=False,
        mask="auto",
    )


def orange_square(c, x, y, size=1.7):
    c.setFillColor(ORANGE)
    c.rect(x * mm, H - (y + size) * mm, size * mm, size * mm, fill=1, stroke=0)


def leader(c, tx, ty, ax, ay, side="left"):
    c.setStrokeColor(GRAY)
    c.setLineWidth(0.35)
    elbow = tx + 28 if side == "left" else tx - 5
    start_x = tx + 1 if side == "left" else tx
    c.line(start_x * mm, H - (ty + 3) * mm, elbow * mm, H - (ty + 3) * mm)
    c.line(elbow * mm, H - (ty + 3) * mm, ax * mm, H - ay * mm)
    c.setFillColor(ORANGE)
    c.circle(ax * mm, H - ay * mm, 0.7 * mm, fill=1, stroke=0)


def label_block(c, x, y, title, body, width, ax, ay, side="left"):
    leader(c, x, y, ax, ay, side)
    txt(c, x, y, title, 7.6, "HaasBold", BLACK)
    wrapped(c, x, y + 5, body, 6.5, width, 3.1, "Haas", GRAY, 3)


def small_stage(c, x, y, number, key, title, focus=(0.5, 0.5), contain=False):
    w, h = 43, 27
    c.setFillColor(PALE)
    c.rect(x * mm, H - (y + h) * mm, w * mm, h * mm, fill=1, stroke=0)
    draw_image(c, key, x, y, w, h, "contain" if contain else "cover", focus)
    txt(c, x, y - 2.5, f"{number:02d}", 7.5, "HaasBold", ORANGE)
    txt(c, x + 8, y - 2.5, title, 7.5, "HaasBold", BLACK)


def mini_growth(c, x, y, nodes, scale=1.0):
    c.setStrokeColor(DARK)
    c.setLineWidth(0.65)
    lines = [
        ((x + 9*scale, y + 20*scale), (x + 9*scale, y + 3*scale)),
        ((x + 9*scale, y + 7*scale), (x + 3*scale, y + 3*scale)),
        ((x + 9*scale, y + 8*scale), (x + 15*scale, y + 3*scale)),
        ((x + 9*scale, y + 13*scale), (x + 2*scale, y + 10*scale)),
        ((x + 9*scale, y + 14*scale), (x + 16*scale, y + 10*scale)),
        ((x + 9*scale, y + 20*scale), (x + 2*scale, y + 22*scale)),
        ((x + 9*scale, y + 20*scale), (x + 16*scale, y + 22*scale)),
    ]
    for (x1, y1), (x2, y2) in lines:
        c.line(x1*mm, H-y1*mm, x2*mm, H-y2*mm)
    positions = [(2,1), (14,1), (0,8), (14,8), (3,15), (12,15), (7,18)]
    c.setFillColor(ORANGE)
    for px, py in positions[:nodes]:
        c.roundRect((x+px*scale)*mm, H-(y+(py+4)*scale)*mm, 4*scale*mm, 4*scale*mm, 0.6*mm, fill=1, stroke=0)


def create_board(pdf_path):
    c = canvas.Canvas(str(pdf_path), pagesize=(W, H), pageCompression=1)
    c.setTitle("AFTERLIFE | Teknolojik Kompost — Compute Organism")
    c.setAuthor("Robin Polat")
    c.setSubject("48 × 33 cm yatay | Türkçe | Baskıya uygun endüstriyel tasarım paftası")
    c.setFillColor(WHITE)
    c.rect(0, 0, W, H, fill=1, stroke=0)

    txt(c, 20, 20, "AFTERLIFE", 17, "HaasBold")
    txt(c, 20, 37, "04 / KAVRAM + ÜRÜN ÖNERİSİ", 10.5, "HaasMedium", ORANGE)
    right_txt(c, 460, 20, "01 / 01", 11.5, "HaasMedium", ORANGE)
    right_txt(c, 460, 31, "Robin Polat", 9.5, "HaasMedium", BLACK)
    right_txt(c, 460, 38, "20191304047", 9, "Haas", GRAY)

    # LEFT 25% — premise and source material
    txt(c, 20, 65, "TEKNOLOJİK", 29, "HaasBold")
    txt(c, 20, 78, "KOMPOST", 29, "HaasBold")
    wrapped(c, 20, 91, "Eski teknoloji, yeni hesaplama sistemlerini besler.", 12.5, 103, 5.7, "HaasMedium", ORANGE, 2)
    rule(c, 20, 109, 103)

    intro1 = "Elektronik bir ürün kullanım dışı kaldığında, içindeki işlem gücü tamamen yok olmaz."
    intro2 = ("Afterlife; eski telefon, bilgisayar ve oyun konsollarının kullanılabilir işlemci, bellek, sensör "
              "ve bağlantı bileşenlerini yeni bir domestik hesaplama altyapısının parçası olarak yeniden değerlendirir.")
    y = wrapped(c, 20, 121, intro1, 9.3, 103, 4.45, "Haas", DARK)
    y += 4
    wrapped(c, 20, y, intro2, 9.3, 103, 4.45, "Haas", DARK)

    orange_square(c, 20, 170, 2)
    txt(c, 27, 174, "ÖLÜ DONANIM", 14.5, "HaasBold")
    txt(c, 27, 184, "YENİ SİSTEMİ GÜBRELER.", 14.5, "HaasBold")
    txt(c, 27, 194, "HEPSİ BİRLİKTE", 14.5, "HaasBold")
    txt(c, 27, 204, "HAYATA DÖNER.", 18.4, "HaasBold", ORANGE)

    txt(c, 20, 218, "KAYNAK / ESKİ ELEKTRONİK", 8.4, "HaasBold", GRAY)
    draw_image(c, "phone_board", 20, 225, 31, 31, "contain")
    draw_image(c, "laptop_board", 56, 225, 31, 31, "cover", (0.52, 0.50))
    draw_image(c, "console_board", 92, 225, 31, 31, "contain")
    txt(c, 20, 263, "TELEFON", 7.2, "HaasBold", DARK)
    txt(c, 56, 263, "LAPTOP", 7.2, "HaasBold", DARK)
    txt(c, 92, 263, "KONSOL", 7.2, "HaasBold", DARK)
    wrapped(c, 20, 276, "Ürün kimliği biter; kart, sensör ve işlem kapasitesi yeni sistemin girdisine dönüşür.", 8.1, 103, 3.9, "Haas", GRAY, 3)

    # CENTER 45% — dominant product proposal
    txt(c, 140, 57, "AFTERLIFE / COMPUTE ORGANISM", 11.3, "HaasBold", ORANGE)
    txt(c, 140, 66, "AÇIK, MODÜLER, BÜYÜYEN HESAPLAMA ALTYAPISI", 8.2, "HaasMedium", GRAY)
    draw_image(c, "organism", 171, 61, 153, 215, "contain")

    label_block(c, 140, 91, "MODÜL DALLARI", "Taşıma, bağlantı ve soğutmayı tek parçada birleştirir.", 31, 232, 116, "left")
    label_block(c, 140, 139, "ADAPTÖR PLAKASI", "Kartı mekanik, elektriksel ve termal olarak bağlar.", 32, 218, 154, "left")
    label_block(c, 140, 197, "ANA ÇEKİRDEK", "Görev, enerji ve termal dolaşımı yönetir.", 33, 248, 219, "left")
    label_block(c, 326, 86, "ESKİ DONANIM NODE’LARI", "Farklı kuşaklar aynı dolaşıma katılır.", 29, 284, 183, "right")
    label_block(c, 326, 190, "ANA OMURGA", "Güç, veri ve iki fazlı termal dolaşım.", 29, 253, 174, "right")

    rule(c, 140, 277, 215)
    txt(c, 140, 286, "SİSTEMİN BÜYÜMESİ", 8.5, "HaasBold", GRAY)
    wrapped(c, 140, 294, "Yeni cihazlarla sistem fiziksel ve hesaplama kapasitesi olarak büyür.", 6.5, 36, 3.1, "Haas", GRAY, 3)
    mini_growth(c, 184, 280, 2, 0.72)
    mini_growth(c, 239, 280, 4, 0.72)
    mini_growth(c, 297, 280, 7, 0.72)
    txt(c, 177, 301, "01 / BAŞLANGIÇ", 7.1, "HaasBold", BLACK)
    txt(c, 231, 301, "02 / BÜYÜME", 7.1, "HaasBold", BLACK)
    txt(c, 286, 301, "03 / OLGUN SİSTEM", 7.1, "HaasBold", BLACK)
    txt(c, 181, 307, "2 node", 6.7, "Haas", GRAY)
    txt(c, 235, 307, "4 node", 6.7, "Haas", GRAY)
    txt(c, 292, 307, "6–8 node", 6.7, "Haas", GRAY)

    # RIGHT 30% — physical feeding procedure
    txt(c, 367, 57, "NASIL BESLENİR?", 12.5, "HaasBold")
    txt(c, 367, 66, "Eski cihazdan çalışan node’a dört adım.", 7.8, "Haas", GRAY)
    small_stage(c, 367, 75, 1, "old_devices", "ESKİ CİHAZ", (0.56, 0.47))
    small_stage(c, 415, 75, 2, "phone_teardown", "AYRIŞTIR", (0.5, 0.32))
    small_stage(c, 367, 114, 3, "phone_parts", "ADAPTÖRÜ ÇIKART", (0.54, 0.48))
    small_stage(c, 415, 114, 4, "organism", "SİSTEME EKLE", (0.50, 0.42), True)
    txt(c, 409, 91, "→", 10, "HaasBold", ORANGE)
    txt(c, 409, 130, "→", 10, "HaasBold", ORANGE)
    txt(c, 387, 110, "↓", 10, "HaasBold", ORANGE)

    rule(c, 367, 153, 93)
    txt(c, 367, 163, "NEDEN ORGANİK İSKELET?", 12.5, "HaasBold")
    reasons = [
        ("AKTİF İSKELET", "Her dal taşıyıcı, güç/veri hattı ve ısı değiştirici olarak çalışır."),
        ("KAPALI MİKROKANAL", "Dielektrik akışkan iskeletin tamamında kapalı bir ağ içinde dolaşır."),
        ("2050 / AKILLI İKİ FAZ", "Sensörlü mikrovalfler akışı sıcak node’a yönlendirir; akışkan buharlaşıp gövdede yoğunlaşır."),
        ("BÜYÜYEN DOLAŞIM", "Her yeni dal, güç, veri ve termal ağı birlikte genişletir."),
    ]
    for i, (head, body) in enumerate(reasons):
        x = 367 + (i % 2) * 48
        y = 176 + (i // 2) * 30
        orange_square(c, x, y - 3.5, 1.4)
        txt(c, x + 5, y, head, 8, "HaasBold", BLACK)
        wrapped(c, x + 5, y + 6, body, 6.8, 38, 3.2, "Haas", GRAY, 4)

    rule(c, 367, 237, 93)
    txt(c, 367, 247, "BİYOLOJİK METAFOR", 11.2, "HaasBold")
    txt(c, 367, 259, "ÖLÜ DONANIM", 6.8, "HaasBold", DARK)
    txt(c, 395, 259, "→", 7.5, "HaasBold", ORANGE)
    txt(c, 403, 259, "TEKNOLOJİK GÜBRE", 6.8, "HaasBold", DARK)
    txt(c, 439, 259, "→", 7.5, "HaasBold", ORANGE)
    txt(c, 447, 259, "BÜYÜME", 6.8, "HaasBold", DARK)
    txt(c, 367, 270, "ESKİ PARÇALAR", 6.8, "HaasBold", DARK)
    txt(c, 395, 270, "→", 7.5, "HaasBold", ORANGE)
    txt(c, 403, 270, "ORTAK İSKELET", 6.8, "HaasBold", DARK)
    txt(c, 433, 270, "→", 7.5, "HaasBold", ORANGE)
    txt(c, 441, 270, "BİRLİKTE HAYAT", 6.8, "HaasBold", DARK)
    wrapped(c, 367, 283, "Ağaç formu dekor değildir. Ölü parçaların genç bir sistemi besleyip aynı dolaşım içinde birlikte yeniden canlanmasını görünür kılar.", 7.4, 91, 3.5, "Haas", GRAY, 4)

    rule(c, 20, 311, 440, LIGHT, 0.55)
    txt(c, 20, 322, "ÖLÜ DONANIM YENİ YAPIYI GÜBRELER; SİSTEM BİRLİKTE HAYATA DÖNER.", 19.2, "HaasBold")
    right_txt(c, 460, 322, "Afterlife; geçmiş donanımın genç ve güçlü bir sistemi beslediği", 7.4, "Haas", GRAY)
    right_txt(c, 460, 327, "ortak bir elektronik yaşam altyapısıdır.", 7.4, "Haas", GRAY)

    c.showPage()
    c.save()


def rasterize(pdf_path, png_path):
    tmp_base = PREP / "AFTERLIFE_Teknolojik_Kompost_4K_tmp"
    subprocess.run([
        "pdftoppm", "-png", "-singlefile", "-r", "300",
        "-scale-to-x", "4096", "-scale-to-y", "2816",
        str(pdf_path), str(tmp_base),
    ], check=True)
    tmp_base.with_suffix(".png").replace(png_path)


if __name__ == "__main__":
    pdf = OUT / "AFTERLIFE_Teknolojik_Kompost_33x48_Print.pdf"
    png = OUT / "AFTERLIFE_Teknolojik_Kompost_4K.png"
    create_board(pdf)
    rasterize(pdf, png)
    print(pdf)
    print(png)
