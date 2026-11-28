from pathlib import Path
from math import ceil
import json
import shutil
import subprocess
import zipfile

from PIL import Image, ImageOps, ImageDraw, ImageFont
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import CMYKColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "work" / "research_assets"
LEGACY = ROOT / "work" / "assets"
PREP = ROOT / "work" / "research_prepared"
OUT = ROOT / "outputs"
PREP.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)

PYTHON = Path("/Users/robinpolat/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3")
FONT_DIR = Path("/Users/robinpolat/Library/Fonts")
FONT_REGULAR = FONT_DIR / "NeueHaasDisplayRoman.ttf"
FONT_MEDIUM = FONT_DIR / "NeueHaasDisplayMediu.ttf"
FONT_BOLD = FONT_DIR / "NeueHaasDisplayBold.ttf"

pdfmetrics.registerFont(TTFont("Haas", str(FONT_REGULAR)))
pdfmetrics.registerFont(TTFont("HaasMedium", str(FONT_MEDIUM)))
pdfmetrics.registerFont(TTFont("HaasBold", str(FONT_BOLD)))

W, H = 480 * mm, 330 * mm
BLACK = CMYKColor(0, 0, 0, 0.94)
GRAY = CMYKColor(0, 0, 0, 0.60)
LIGHT = CMYKColor(0, 0, 0, 0.12)
ORANGE = CMYKColor(0, 0.72, 0.95, 0)
WHITE = CMYKColor(0, 0, 0, 0)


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
    words = value.split()
    rows, current = [], ""
    width_pt = width_mm * mm
    for word in words:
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
    return y + max(0, len(rows) - 1) * leading_mm


def lines(c, x, y, values, size, leading_mm, font="Haas", color=BLACK):
    for i, value in enumerate(values):
        txt(c, x, y + i * leading_mm, value, size, font, color)


def rule(c, x, y, w, color=LIGHT, width=0.45):
    c.setStrokeColor(color)
    c.setLineWidth(width)
    c.line(x * mm, H - y * mm, (x + w) * mm, H - y * mm)


def orange_mark(c, x, y, size=2.2):
    c.setFillColor(ORANGE)
    c.rect(x * mm, H - (y + size) * mm, size * mm, size * mm, fill=1, stroke=0)


def asset_path(key):
    legacy = {
        "phone_board": LEGACY / "phone_circuit.jpg",
        "tablet_board": LEGACY / "tablet_teardown.jpg",
        "laptop_board": LEGACY / "macbook_teardown.jpg",
        "console_board": LEGACY / "ps2_board.jpg",
    }
    return legacy.get(key, ASSETS / f"{key}.jpg")


def prepared(key, wmm, hmm, mode="cover", focus=(0.5, 0.5), bg="white"):
    focus_tag = f"{int(focus[0]*10)}{int(focus[1]*10)}"
    dst = PREP / f"{key}_{int(wmm*10)}x{int(hmm*10)}_{mode}_{focus_tag}.jpg"
    if dst.exists():
        return dst
    im = ImageOps.exif_transpose(Image.open(asset_path(key))).convert("RGB")
    target = (max(40, round(wmm / 25.4 * 300)), max(40, round(hmm / 25.4 * 300)))
    if mode == "cover":
        out = ImageOps.fit(im, target, Image.Resampling.LANCZOS, centering=focus)
    else:
        im.thumbnail(target, Image.Resampling.LANCZOS)
        out = Image.new("RGB", target, bg)
        out.paste(im, ((target[0] - im.width) // 2, (target[1] - im.height) // 2))
    out.save(dst, "JPEG", quality=95, subsampling=0, dpi=(300, 300))
    return dst


def draw_image(c, key, x, y, w, h, mode="cover", focus=(0.5, 0.5), bg="white"):
    c.drawImage(
        ImageReader(str(prepared(key, w, h, mode, focus, bg))),
        x * mm,
        H - (y + h) * mm,
        width=w * mm,
        height=h * mm,
        preserveAspectRatio=False,
        mask="auto",
    )


def make_tweet_card():
    dst = PREP / "nokia_x_post_card.jpg"
    if dst.exists():
        return dst
    Wp, Hp = 1500, 1040
    canvas_im = Image.new("RGB", (Wp, Hp), "white")
    d = ImageDraw.Draw(canvas_im)
    bold = ImageFont.truetype(str(FONT_BOLD), 55)
    med = ImageFont.truetype(str(FONT_MEDIUM), 36)
    reg = ImageFont.truetype(str(FONT_REGULAR), 34)
    small = ImageFont.truetype(str(FONT_REGULAR), 27)

    avatar = ImageOps.fit(Image.open(ASSETS / "nokia_avatar.jpg").convert("RGB"), (86, 86), Image.Resampling.LANCZOS)
    mask = Image.new("L", avatar.size, 0)
    ImageDraw.Draw(mask).ellipse((0, 0, 85, 85), fill=255)
    canvas_im.paste(avatar, (70, 62), mask)
    d.text((180, 66), "Emir", font=bold, fill=(18, 18, 18))
    d.text((180, 126), "@EmirKarsiyakali", font=small, fill=(92, 92, 92))
    d.text((1370, 60), "X", font=bold, fill=(18, 18, 18))

    post = (
        "Bugünün internetine çıkamayan, 2007 yapımı Nokia'mı Claude ile "
        "tanıştırdım. Yani artık yapay zekâsı var."
    )
    words, rows, current = post.split(), [], ""
    for word in words:
        cand = word if not current else current + " " + word
        if d.textlength(cand, font=reg) < 1320:
            current = cand
        else:
            rows.append(current)
            current = word
    rows.append(current)
    for i, row in enumerate(rows[:3]):
        d.text((70, 180 + i * 45), row, font=reg, fill=(24, 24, 24))

    thumb = Image.open(ASSETS / "nokia_thumb.jpg").convert("RGB")
    thumb = ImageOps.fit(thumb, (1360, 600), Image.Resampling.LANCZOS, centering=(0.5, 0.60))
    canvas_im.paste(thumb, (70, 350))
    d.text((70, 975), "15:17 · 27 Eyl 2026", font=med, fill=(90, 90, 90))
    canvas_im.save(dst, "JPEG", quality=95, subsampling=0)
    return dst


def start(path, n, section):
    c = canvas.Canvas(str(path), pagesize=(W, H), pageCompression=1)
    c.setTitle(f"AFTERLIFE | Araştırma {n:02d} - {section}")
    c.setAuthor("Robin Polat")
    c.setSubject("48 x 33 cm yatay | Türkçe | Baskıya uygun araştırma paftası")
    c.setFillColor(WHITE)
    c.rect(0, 0, W, H, fill=1, stroke=0)
    txt(c, 24, 22, "AFTERLIFE", 17, "HaasBold")
    right_txt(c, 456, 22, f"{n:02d} / 03", 13, "HaasMedium", ORANGE)
    txt(c, 24, 47, f"{n:02d} / {section.upper()}", 12.5, "HaasMedium", ORANGE)
    return c


def finish(c):
    right_txt(c, 456, 302.5, "Robin Polat", 11, "HaasMedium", BLACK)
    right_txt(c, 456, 310, "20191304047", 10.5, "Haas", GRAY)
    c.showPage()
    c.save()


def timeline_item(c, x, y, w, image_key, date, title, body, keyword, focus=(0.5, 0.5)):
    txt(c, x, y, date, 10.5, "HaasMedium", ORANGE)
    txt(c, x, y + 9, title, 16, "HaasBold")
    draw_image(c, image_key, x, y + 17, w, 57, "cover", focus)
    wrapped(c, x, y + 82, body, 10.5, w, 5.15, "Haas", BLACK, 6)
    txt(c, x, y + 120, keyword, 11.5, "HaasBold", ORANGE)


def board1():
    path = OUT / "AFTERLIFE_SUNUM_2_Arastirma_01_48x33cm.pdf"
    c = start(path, 1, "Tipoloji araştırması")

    lines(c, 24, 81, ["BİLGİSAYARIN", "KABUĞU"], 42, 17.2, "HaasBold")
    wrapped(c, 24, 127, "Bilgisayar, kapalı bir ürüne nasıl dönüştü?", 18, 113, 8.2, "HaasMedium", ORANGE)
    wrapped(
        c, 24, 165,
        "Bilgisayar kasası yalnızca elektronik bileşenleri taşıyan bir kabuk değildir. Kullanıcının donanımla kurduğu ilişkinin fiziksel karşılığıdır.",
        13.2, 112, 6.5, "Haas", BLACK,
    )
    orange_mark(c, 24, 222)
    wrapped(c, 32, 224, "Kasa değiştikçe kullanıcı; görme, ekleme, değiştirme ve onarma yeteneğini de kaybetti.", 12.2, 102, 6.1, "HaasMedium", GRAY)

    x0, gap, cw = 158, 7, 52.4
    data = [
        ("ibm360", "1960'LAR", "MAKİNE", "Bilgisayar büyük, fiziksel ve okunabilir bir makineydi. Anahtarlar ve durum ışıkları sistemin çalışma biçimini görünür kılıyordu.", "GÖRÜNÜR", (0.50, 0.50)),
        ("ibm5150", "1980'LER", "AÇIK PLATFORM", "Kişisel bilgisayar, standart ve değiştirilebilir parçaların bir araya geldiği genişletilebilir bir sistem haline geldi.", "GENİŞLETİLEBİLİR", (0.55, 0.52)),
        ("open_case", "1990-2000'LER", "KASA", "Bellek, depolama ve ekran kartı gibi parçalar kullanıcı tarafından değiştirilebiliyor; sistem zaman içinde büyüyebiliyordu.", "DEĞİŞTİRİLEBİLİR", (0.55, 0.47)),
        ("macmini_open", "2010-2020'LER", "KAPALI NESNE", "İşlem gücü küçüldükçe elektronikler daha bütünleşik hale geldi. Donanım kullanıcıdan uzaklaştı ve görünmezleşti.", "GİZLİ", (0.50, 0.46)),
    ]
    for i, item in enumerate(data):
        x = x0 + i * (cw + gap)
        timeline_item(c, x, 61, cw, *item)
        if i < 3:
            txt(c, x + cw + 1.7, 110, "→", 16, "HaasMedium", ORANGE)

    qx = x0 + 4 * (cw + gap)
    txt(c, qx, 61, "GELECEK", 10.5, "HaasMedium", ORANGE)
    txt(c, qx, 106, "?", 88, "HaasBold", ORANGE)
    wrapped(c, qx, 161, "Bilgisayar yeniden kapalı bir ürün değil, büyüyen bir altyapı olursa?", 13.2, 52, 6.4, "HaasMedium", BLACK)

    lines(c, 24, 277, ["Bilgisayar küçüldükçe donanımla kurduğumuz", "fiziksel ilişki de kayboldu."], 27, 11.2, "HaasMedium")
    finish(c)
    return path


def reference_row(c, x, y, image_key, name, body, keyword, image_w=58, total_w=196, focus=(0.5, 0.5)):
    draw_image(c, image_key, x, y, image_w, 38, "cover", focus)
    tx = x + image_w + 9
    txt(c, tx, y + 4, name, 12.2, "HaasBold")
    wrapped(c, tx, y + 14, body, 10.1, total_w - image_w - 9, 4.85, "Haas", BLACK, 4)
    txt(c, tx, y + 36, keyword, 10.4, "HaasBold", ORANGE)


def signal_row(c, x, y, image_key, number, name, body, idea, technical=None, focus=(0.5, 0.5), custom=None):
    if custom:
        c.drawImage(ImageReader(str(custom)), x * mm, H - (y + 41) * mm, width=64 * mm, height=41 * mm, preserveAspectRatio=False)
    else:
        draw_image(c, image_key, x, y, 64, 41, "cover", focus)
    tx = x + 72
    txt(c, tx, y + 3, f"{number} / {name}", 11.7, "HaasBold")
    wrapped(c, tx, y + 13, body, 9.9, 133, 4.75, "Haas", BLACK, 3)
    if technical:
        wrapped(c, tx, y + 29, technical, 8.3, 133, 4.0, "Haas", GRAY, 2)
    txt(c, tx, y + 40, idea, 9.9, "HaasBold", ORANGE)


def board2():
    path = OUT / "AFTERLIFE_SUNUM_2_Arastirma_02_48x33cm.pdf"
    c = start(path, 2, "Tasarım tavrı")
    txt(c, 24, 81, "ÜRÜNÜ TAMAMLAMAMAK", 45, "HaasBold")
    txt(c, 24, 101, "Anti-design, yeniden kullanım ve açık sistemler", 18, "HaasMedium", ORANGE)
    wrapped(c, 298, 82, "Bir ürün neden kusursuz, kapalı ve tamamlanmış görünmek zorunda?", 15.2, 158, 7.2, "HaasMedium", BLACK)

    txt(c, 24, 126, "TARİHSEL TAVIRLAR", 12, "HaasBold", GRAY)
    txt(c, 238, 126, "BU DAVRANIŞ ZATEN BAŞLADI", 12, "HaasBold", GRAY)
    rule(c, 24, 132, 190)
    rule(c, 238, 132, 218)

    reference_row(c, 24, 140, "autoprogettazione", "ENZO MARI / AUTOPROGETTAZIONE", "Konstrüksiyon gizlenmez. Kullanıcı nesnenin nasıl üretildiğini ve bir arada durduğunu görebilir.", "AÇIKLIK", focus=(0.48, 0.55))
    reference_row(c, 24, 187, "superstudio", "SUPERSTUDIO / ARCHIZOOM", "Tasarım, yeni tüketim nesneleri üretmek yerine mevcut yaşam ve tüketim biçimlerini sorgulamak için kullanılabilir.", "SORGULAMA", focus=(0.50, 0.48))
    reference_row(c, 24, 234, "ore_streams", "FORMAFANTASMA / ORE STREAMS", "Elektronik parçalar saklanacak artıklar değil; ürünün geçmişini gösteren görünür malzemeler haline gelir.", "İZ", focus=(0.53, 0.50))

    tweet = make_tweet_card()
    signal_row(c, 238, 140, None, "01", "ESKİ NOKIA + CLAUDE", "Eski bir tuşlu telefon, güncel bir yapay zekâ sistemine yeniden arayüz olarak kullanılıyor.", "ESKİ ÜRÜN → YENİ İŞLEV", "Model telefonda çalışmıyor; cihaz modern sisteme bağlanan bir istemci.", custom=tweet)
    signal_row(c, 238, 187, "framework_mainboard", "02", "FRAMEWORK MAINBOARD", "Bir ürünün ana kullanım ömrü sona erdiğinde, içindeki işlem gücü başka bir üründe yaşamaya devam edebilir.", "ÜRÜN BİTER → MODÜL KALIR", focus=(0.50, 0.58))
    signal_row(c, 238, 234, "phoneborg", "03", "ESKİ TELEFONLARDAN NODE", "Eski telefonların işlem gücünü küçük yerel görevlerde ortak bir sistem içinde kullanmaya yönelik açık kaynak deneyleri başlamış durumda.", "CİHAZ → NODE", focus=(0.50, 0.50))

    principles = ["AÇIK", "BÜYÜYEN", "HETEROJEN", "MÜDAHALE EDİLEBİLİR", "OKUNABİLİR"]
    xs = [24, 103, 191, 287, 406]
    for x, value in zip(xs, principles):
        orange_mark(c, x, 286, 2.0)
        txt(c, x + 6, 288, value, 11, "HaasBold")
    wrapped(c, 24, 306, "Afterlife için anti-design, çirkinlik değil; ürünün yapısını, geçmişini ve değişebilirliğini gizlememektir.", 18.2, 365, 8, "HaasMedium", BLACK)
    finish(c)
    return path


def hardware_card(c, x, y, key, title, specs, focus=(0.5, 0.5), mode="contain"):
    draw_image(c, key, x, y, 45, 27, mode, focus, "white")
    tx = x + 51
    txt(c, tx, y + 4, title, 11.3, "HaasBold")
    for i, (label, value) in enumerate(specs):
        txt(c, tx, y + 11.5 + i * 4.8, label, 8.1, "HaasMedium", GRAY)
        txt(c, tx + 24, y + 11.5 + i * 4.8, value, 8.5, "Haas", BLACK)


def mount_thumb(c, x, y, key, label, focus=(0.5, 0.5)):
    draw_image(c, key, x, y, 57, 17, "cover", focus)
    txt(c, x, y + 22, label, 8.5, "HaasMedium", GRAY)


def board3():
    path = OUT / "AFTERLIFE_SUNUM_2_Arastirma_03_48x33cm.pdf"
    c = start(path, 3, "Fiziksel problem")
    txt(c, 24, 78, "KASA NEYİ TAŞIYACAK?", 45, "HaasBold")
    txt(c, 24, 98, "Heterojen donanım ve yeni bir bilgisayar tipolojisi", 18, "HaasMedium", ORANGE)

    txt(c, 24, 119, "01 / DONANIM MORFOLOJİSİ", 11.8, "HaasBold", GRAY)
    wrapped(c, 280, 119, "Bir kasa birbirine hiç benzemeyen bu donanımları nasıl kabul edebilir?", 14.2, 176, 6.7, "HaasMedium", BLACK)
    rule(c, 24, 125, 432)

    cols = [24, 171, 318]
    rows = [132, 164, 196]
    cards = [
        ("phone_board", "TELEFON ANAKARTI", [("BOYUT", "kompakt"), ("GÜÇ", "düşük"), ("SOĞUTMA", "pasif"), ("BAĞLANTI", "özel")]),
        ("tablet_board", "TABLET LOGIC BOARD", [("BOYUT", "uzun"), ("GÜÇ", "düşük"), ("SOĞUTMA", "pasif"), ("BAĞLANTI", "özel")]),
        ("laptop_board", "LAPTOP ANAKARTI", [("BOYUT", "geniş"), ("GÜÇ", "orta"), ("SOĞUTMA", "aktif"), ("BAĞLANTI", "modüler")]),
        ("console_board", "OYUN KONSOLU", [("BOYUT", "geniş"), ("GÜÇ", "orta"), ("SOĞUTMA", "aktif"), ("BAĞLANTI", "özel")]),
        ("ssd", "SSD", [("BOYUT", "ince"), ("GÜÇ", "düşük"), ("SOĞUTMA", "pasif"), ("BAĞLANTI", "M.2 / SATA")]),
        ("camera_module", "KAMERA MODÜLÜ", [("BOYUT", "çok küçük"), ("GÜÇ", "düşük"), ("SOĞUTMA", "pasif"), ("BAĞLANTI", "flex")]),
        ("heatsink", "FAN / HEATSINK", [("BOYUT", "değişken"), ("GÜÇ", "orta"), ("SOĞUTMA", "aktif"), ("BAĞLANTI", "vida")]),
        ("wifi_card", "WI-FI KARTI", [("BOYUT", "küçük"), ("GÜÇ", "düşük"), ("SOĞUTMA", "pasif"), ("BAĞLANTI", "mini PCIe")]),
        ("sbc", "KÜÇÜK SBC", [("BOYUT", "kompakt"), ("GÜÇ", "düşük"), ("SOĞUTMA", "pasif"), ("BAĞLANTI", "USB / GPIO")]),
    ]
    for idx, (key, title, specs) in enumerate(cards):
        hardware_card(c, cols[idx % 3], rows[idx // 3], key, title, specs)

    txt(c, 24, 231, "02 / ORTAK BİR TAŞIYICI NASIL ÇALIŞIR?", 11.8, "HaasBold", GRAY)
    wrapped(c, 24, 241, "Farklı nesneleri tek sistemde barındıran standartlar; ray, slot, kelepçe, adaptör ve modül prensipleri için ipucu verir.", 10.2, 255, 5.0, "Haas", BLACK)
    refs = [
        ("server_rack", "19\" SERVER RACK"), ("din_rail", "DIN RAIL"), ("pcie_slots", "PCIE SLOT"), ("pegboard", "PEGBOARD"),
        ("vesa_mount", "VESA MOUNT"), ("eurorack", "EURORACK"), ("camera_rig", "CAMERA CAGE"), ("tool_wall", "MODÜLER DUVAR"),
    ]
    for i, (key, label) in enumerate(refs):
        x = 24 + (i % 4) * 64
        y = 252 + (i // 4) * 25
        mount_thumb(c, x, y, key, label)

    txt(c, 300, 231, "03 / İNSAN NE YAPACAK?", 11.8, "HaasBold", GRAY)
    flow = [
        ("1", "ESKİ CİHAZ", "Kullanım dışı kalır."),
        ("2", "EKLE", "Sisteme bağlanır."),
        ("3", "TANI", "Kapasite belirlenir."),
        ("4", "GÖREVLENDİR", "Görev atanır."),
        ("5", "ÇALIŞTIR", "Altyapıya katılır."),
    ]
    for i, (number, label, description) in enumerate(flow):
        x = 300 + i * 31.5
        txt(c, x, 248, number, 11, "HaasBold", ORANGE)
        txt(c, x, 257, label, 8.5, "HaasBold")
        wrapped(c, x, 264, description, 7.0, 28, 3.5, "Haas", GRAY, 2)
        if i < 4:
            txt(c, x + 25.5, 248, "→", 10, "HaasMedium", ORANGE)

    txt(c, 300, 279, "04 / ARAYÜZ NEYİ GÖSTERMELİ?", 10.6, "HaasBold", GRAY)
    left = ["Bağlı mı?", "Çalışıyor mu?", "Ne yapıyor?"]
    right = ["Isınıyor mu?", "Güvenli çıkarılabilir mi?", "Mahremiyet modu açık mı?"]
    for i, value in enumerate(left):
        orange_mark(c, 300, 284 + i * 5.0, 1.4)
        txt(c, 304, 285.5 + i * 5.0, value, 8.3, "HaasMedium")
    for i, value in enumerate(right):
        orange_mark(c, 376, 284 + i * 5.0, 1.4)
        txt(c, 380, 285.5 + i * 5.0, value, 8.0, "HaasMedium")
    txt(c, 300, 301, "LED · ETİKET · KÜÇÜK EKRAN · ANAHTAR · EJECT", 8.2, "HaasBold", ORANGE)

    wrapped(c, 24, 309, "Bir bilgisayar artık tek bir anakarttan değil, geçmişte kullandığımız farklı cihazların parçalarından oluşuyorsa kasası nasıl görünmelidir?", 17.3, 355, 7.3, "HaasMedium", BLACK, 2)
    txt(c, 24, 325, "Bir sonraki aşama: taşıyıcı sistem, donanım bağlantısı ve insan arayüzü için form alternatifleri.", 9.2, "Haas", GRAY)
    finish(c)
    return path


SOURCES = """AFTERLIFE / SUNUM 2 - GÖRSEL KAYNAKLARI

Kaynak bilgileri paftaların üzerinde yer almamaktadır. Bu belge arşiv ve atıf amacıyla hazırlanmıştır.

PAFTA 01
- IBM System/360 Model 40 kontrol paneli - Wikimedia Commons, CC0: https://commons.wikimedia.org/wiki/File:IBM_System_360_model_40_panel.jpg
- IBM PC 5150 - Wikimedia Commons, CC BY-SA 3.0: https://commons.wikimedia.org/wiki/File:IBM_PC-5150.JPG
- Açık ATX bilgisayar kasası - Wikimedia Commons, CC0: https://commons.wikimedia.org/wiki/File:Case2.jpg
- Açılmış Mac mini - Wikimedia Commons: https://commons.wikimedia.org/wiki/File:Mac_Mini_opened_to_show_internals.jpg

PAFTA 02
- Enzo Mari, Autoprogettazione - Triennale Milano / Google Arts & Culture: https://artsandculture.google.com/asset/proposta-per-un-autoprogettazione-enzo-mari/6gHSVO5ZGSkZtg
- Superstudio, The First City, 1971 - The Museum of Modern Art: https://www.moma.org/collection/works/196
- Formafantasma, Ore Streams - BIO 26: https://26.bio.si/en/program/main-exhibition/106/ore-streams/
- Emir Karşıyakalı, Nokia 6300 / Claude paylaşımı - X: https://x.com/EmirKarsiyakali/status/2104183718483018026
- Framework Mainboard modül yeniden kullanımı - Framework: https://frame.work/sustainability
- PhoneBorg açık kaynak projesi - GitHub, Apache 2.0: https://github.com/dzaczek/phoneborg

PAFTA 03 / DONANIM
- Telefon devresi - Wikimedia Commons, kamu malı: https://commons.wikimedia.org/wiki/File:Electromagnetic_shielding_inside_mobile_phone.jpg
- Tablet logic board - Wikimedia Commons, CC BY-SA 4.0: https://commons.wikimedia.org/wiki/File:Samsung_Galaxy_Tab_GT-P1000_-_motherboard_removed-7943.jpg
- MacBook Pro iç yapı - Wikimedia Commons, CC0: https://commons.wikimedia.org/wiki/File:Teardown_of_MacBook_Pro_16_inch_laptop.jpg
- PlayStation 2 anakartı - Wikimedia Commons, kamu malı: https://commons.wikimedia.org/wiki/File:Sony-PlayStation2-SCPH-70001-Motherboard-Top.jpg
- Redmi Note 8 kamera modülü - Wikimedia Commons, CC BY-SA 4.0: https://commons.wikimedia.org/wiki/File:Redmi_Note_8_-_camera_module-4930.jpg
- Laptop heatsink - Wikimedia Commons, CC BY-SA 4.0: https://commons.wikimedia.org/wiki/File:Laptop_Heatsink.jpg
- Intel Wi-Fi kartı - Wikimedia Commons, CC BY-SA 4.0: https://commons.wikimedia.org/wiki/File:Intel_Centrino_Wireless-N_2230-2106.jpg
- WD Black NVMe SSD - Wikimedia Commons, CC BY-SA 2.0: https://commons.wikimedia.org/wiki/File:WesterDigital-Black-NVMe-SSD.jpg
- Orange Pi One - Wikimedia Commons, CC0: https://commons.wikimedia.org/wiki/File:Top_view_of_an_Orange_Pi_One_single-board_computer.jpg

PAFTA 03 / TAŞIYICI SİSTEMLER
- Server rack - Wikimedia Commons: https://commons.wikimedia.org/wiki/File:Servers_in_a_Rack.jpg
- DIN rail bileşenleri - Wikimedia Commons: https://commons.wikimedia.org/wiki/File:Components_for_DIN_rail.JPG
- PCIe slotları - Wikimedia Commons, CC BY-SA 4.0: https://commons.wikimedia.org/wiki/File:Asus_P8H61-MX_USB3_-_PCIEX_slots-6073.jpg
- Pegboard / tool board - Wikimedia Commons, CC BY 2.0: https://commons.wikimedia.org/wiki/File:Various_tools_hanging_on_a_pegboard_in_a_workshop_setting_with_natural_light_filtering_in.jpg
- VESA monitör kolu - Wikimedia Commons: https://commons.wikimedia.org/wiki/File:Monitor_arm_stand_(1).jpg
- Eurorack modular synthesizer - Wikimedia Commons: https://commons.wikimedia.org/wiki/File:Eurorack_Modular_Synthesizer_Closeup.jpg
- DSLR video rig - Wikimedia Commons, CC BY-SA 2.0: https://commons.wikimedia.org/wiki/File:DSLR_Video_rig.jpg
- Modüler tool wall - Wikimedia Commons, CC BY-SA 3.0: https://commons.wikimedia.org/wiki/File:Werkzeugwand.jpg
"""


def rasterize(pdf_path, png_path):
    tmp_base = PREP / (png_path.stem + "_tmp")
    subprocess.run([
        "pdftoppm", "-png", "-singlefile", "-r", "300",
        "-scale-to-x", "4096", "-scale-to-y", "2816",
        str(pdf_path), str(tmp_base)
    ], check=True)
    rendered = tmp_base.with_suffix(".png")
    rendered.replace(png_path)


def merge_pdfs(pdf_paths, merged):
    from pypdf import PdfWriter
    writer = PdfWriter()
    for path in pdf_paths:
        writer.append(str(path))
    with merged.open("wb") as handle:
        writer.write(handle)
    writer.close()


def make_preview(pngs, path):
    width, gap = 4096, 28
    board_w = (width - 2 * gap) // 3
    board_h = round(board_w * 2816 / 4096)
    preview = Image.new("RGB", (width, board_h), (238, 238, 236))
    for i, p in enumerate(pngs):
        im = Image.open(p).convert("RGB").resize((board_w, board_h), Image.Resampling.LANCZOS)
        preview.paste(im, (i * (board_w + gap), 0))
    preview.save(path, "PNG", optimize=True)


def write_manifest(pdfs, pngs, merged, preview, source_path):
    manifest = {
        "project": "AFTERLIFE / SUNUM 2",
        "author": "Robin Polat",
        "student_number": "20191304047",
        "boards": 3,
        "page_size_mm": [480, 330],
        "orientation": "landscape",
        "png_pixels": [4096, 2816],
        "language": "tr",
        "visual_system": ["white background", "dark typography", "orange accent", "Neue Haas Display"],
        "images": "color reference images; no grayscale conversion",
        "files": [p.name for p in [*pdfs, *pngs, merged, preview, source_path]],
    }
    path = OUT / "AFTERLIFE_SUNUM_2_Manifest.json"
    path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def package(files):
    path = OUT / "AFTERLIFE_SUNUM_2_3_Arastirma_Paftasi_Dosyalar.zip"
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(f, f.name)
    return path


if __name__ == "__main__":
    pdfs = [board1(), board2(), board3()]
    pngs = []
    for i, pdf in enumerate(pdfs, start=1):
        png = OUT / f"AFTERLIFE_SUNUM_2_Arastirma_{i:02d}_4096x2816.png"
        rasterize(pdf, png)
        pngs.append(png)
    merged = OUT / "AFTERLIFE_SUNUM_2_3_Arastirma_Paftasi_48x33cm.pdf"
    merge_pdfs(pdfs, merged)
    preview = OUT / "AFTERLIFE_SUNUM_2_3_Arastirma_Paftasi_Onizleme.png"
    make_preview(pngs, preview)
    source_path = OUT / "AFTERLIFE_SUNUM_2_Gorsel_Kaynaklari.txt"
    source_path.write_text(SOURCES, encoding="utf-8")
    manifest = write_manifest(pdfs, pngs, merged, preview, source_path)
    package([merged, preview, source_path, manifest, *pdfs, *pngs])
    print("Created three AFTERLIFE research boards, 48 x 33 cm and 4096 x 2816 px.")
