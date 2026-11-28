from pathlib import Path
from PIL import Image, ImageOps, ImageEnhance
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import CMYKColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "work" / "assets"
PREP = ROOT / "work" / "prepared"
OUT = ROOT / "outputs"
PREP.mkdir(exist_ok=True)
OUT.mkdir(exist_ok=True)

FONT_DIR = Path("/Users/robinpolat/Library/Fonts")
pdfmetrics.registerFont(TTFont("Haas", str(FONT_DIR / "NeueHaasDisplayRoman.ttf")))
pdfmetrics.registerFont(TTFont("HaasMedium", str(FONT_DIR / "NeueHaasDisplayMediu.ttf")))
pdfmetrics.registerFont(TTFont("HaasBold", str(FONT_DIR / "NeueHaasDisplayBold.ttf")))

W, H = 480 * mm, 330 * mm
BLACK = CMYKColor(0, 0, 0, 0.92)
GRAY = CMYKColor(0, 0, 0, 0.58)
ORANGE = CMYKColor(0, 0.72, 0.95, 0)
WHITE = CMYKColor(0, 0, 0, 0)

SOURCES = {
    "macbook": ("macbook_teardown.jpg", "Dizüstü bilgisayar", "Netha Hussain", "CC0",
                "https://commons.wikimedia.org/wiki/File:Teardown_of_MacBook_Pro_16_inch_laptop.jpg"),
    "tablet": ("tablet_teardown.jpg", "Tablet", "Raimond Spekking", "CC BY-SA 4.0",
               "https://commons.wikimedia.org/wiki/File:Samsung_Galaxy_Tab_GT-P1000_-_motherboard_removed-7943.jpg"),
    "phone": ("phone_teardown.jpg", "Telefon", "Evan-Amos", "Kamu malı",
              "https://commons.wikimedia.org/wiki/File:Nokia-NGage-Disassembled.jpg"),
    "ps2": ("ps2_board.jpg", "Oyun konsolu", "Evan-Amos", "Kamu malı",
            "https://commons.wikimedia.org/wiki/File:Sony-PlayStation2-SCPH-70001-Motherboard-Top.jpg"),
    "server": ("server_racks.jpg", "Veri merkezi", "Derrick Coetzee", "CC0",
               "https://commons.wikimedia.org/wiki/File:Front_of_server_racks_at_NERSC.jpg"),
    "circuit": ("phone_circuit.jpg", "Telefon devresi", "Petteri Aimonen", "Kamu malı",
                "https://commons.wikimedia.org/wiki/File:Electromagnetic_shielding_inside_mobile_phone.jpg"),
    "parts": ("phone_parts.jpg", "Telefon parçaları", "YuMaNuMa", "CC0",
              "https://commons.wikimedia.org/wiki/File:Samsung_Galaxy_S_2_and_its_removable_parts.jpg"),
}


def photo(key, wmm, hmm, mode="contain"):
    name = f"{key}_{int(wmm)}x{int(hmm)}_{mode}.jpg"
    dst = PREP / name
    if dst.exists():
        return dst
    im = Image.open(ASSETS / SOURCES[key][0]).convert("RGB")
    im = ImageOps.grayscale(im)
    im = ImageEnhance.Contrast(im).enhance(1.08)
    target = (round(wmm / 25.4 * 300), round(hmm / 25.4 * 300))
    if mode == "cover":
        im = ImageOps.fit(im, target, Image.Resampling.LANCZOS, centering=(0.5, 0.5))
    else:
        im.thumbnail(target, Image.Resampling.LANCZOS)
        bg = Image.new("L", target, 255)
        bg.paste(im, ((target[0] - im.width) // 2, (target[1] - im.height) // 2))
        im = bg
    im.save(dst, "JPEG", quality=94, subsampling=0)
    return dst


def P(x, y):
    return x * mm, H - y * mm


def txt(c, x, y, value, size, font="Haas", color=BLACK):
    c.setFillColor(color)
    c.setFont(font, size)
    c.drawString(*P(x, y), value)


def lines(c, x, y, values, size, leading_mm, font="Haas", color=BLACK):
    for n, val in enumerate(values):
        txt(c, x, y + n * leading_mm, val, size, font, color)


def bullet(c, x, y, value, size=18):
    c.setFillColor(ORANGE)
    c.circle(*P(x + 1.5, y - 1.5), 1.7 * mm, stroke=0, fill=1)
    txt(c, x + 9, y, value, size, "HaasMedium")


def image(c, key, x, y, w, h, mode="contain"):
    c.drawImage(ImageReader(str(photo(key, w, h, mode))), x * mm, H - (y + h) * mm,
                width=w * mm, height=h * mm)


def start(path, n, section):
    c = canvas.Canvas(str(path), pagesize=(W, H), pageCompression=1)
    c.setTitle(f"AFTERLIFE | Pafta {n:02d} - {section}")
    c.setAuthor("Robin Polat")
    c.setSubject("48 x 33 cm yatay | Türkçe | Baskıya uygun sunum paftası")
    c.setFillColor(WHITE)
    c.rect(0, 0, W, H, fill=1, stroke=0)
    txt(c, 24, 22, "AFTERLIFE", 17, "HaasBold")
    txt(c, 400, 22, f"{n:02d} / 04", 13, "HaasMedium", ORANGE)
    txt(c, 24, 47, f"{n:02d} / {section.upper()}", 12.5, "HaasMedium", ORANGE)
    return c


def finish(c):
    c.setFillColor(BLACK)
    c.setFont("HaasMedium", 11)
    c.drawRightString(*P(456, 302.5), "Robin Polat")
    c.setFillColor(GRAY)
    c.setFont("Haas", 10.5)
    c.drawRightString(*P(456, 310), "20191304047")
    c.showPage()
    c.save()


def board1():
    c = start(OUT / "AFTERLIFE_Pafta_01_48x33cm.pdf", 1, "Mevcut durum")
    lines(c, 24, 88, ["ATIL", "DONANIM"], 67, 26.2, "HaasBold")
    lines(c, 24, 146, ["Ürün eskir.", "İçindeki kapasite kalır."], 24, 10.3, "HaasMedium", ORANGE)
    lines(c, 24, 183, [
        "Telefon, tablet, bilgisayar ve",
        "oyun konsolu kullanım dışı kalabilir.",
        "İşlemci, bellek, kamera ve sensörleri",
        "ise hâlâ işe yarayabilir.",
    ], 18.5, 9.2)
    lines(c, 24, 273, [
        "Çekmecede bekleyen şey",
        "yalnızca eski bir ürün değil.",
    ], 26, 11, "HaasMedium")

    image(c, "macbook", 212, 43, 146, 96)
    txt(c, 214, 146, "DİZÜSTÜ BİLGİSAYAR", 10.8, "HaasMedium", GRAY)
    image(c, "tablet", 367, 43, 89, 69)
    txt(c, 369, 119, "TABLET", 10.8, "HaasMedium", GRAY)
    image(c, "ps2", 212, 159, 146, 102)
    txt(c, 214, 268, "OYUN KONSOLU", 10.8, "HaasMedium", GRAY)
    image(c, "phone", 367, 130, 89, 131)
    txt(c, 369, 268, "TELEFON", 10.8, "HaasMedium", GRAY)
    finish(c)


def board2():
    c = start(OUT / "AFTERLIFE_Pafta_02_48x33cm.pdf", 2, "Gelecek koşulu")
    lines(c, 24, 88, ["ERİŞİM", "BASKISI"], 67, 26.2, "HaasBold")
    txt(c, 24, 146, "Bugünkü erişim kalıcı olmayabilir.", 23.4, "HaasMedium", ORANGE)
    lines(c, 24, 180, [
        "Yapay zekâ hizmetlerinin fiyatı ve",
        "kullanım koşulları değişebilir.",
        "Güçlü yeni donanımın maliyeti de",
        "yerel kullanım için engel olabilir.",
    ], 18.5, 9.2)
    bullet(c, 24, 239, "Abonelik ve kullanım ücreti", 17.5)
    bullet(c, 24, 255, "Yeni donanım maliyeti", 17.5)
    bullet(c, 24, 271, "Buluta bağımlılık ve mahremiyet", 17.5)
    image(c, "server", 226, 44, 230, 229, "cover")
    txt(c, 228, 281, "BULUT HİZMETLERİNİN FİZİKSEL ALTYAPISI", 10.8, "HaasMedium", GRAY)
    txt(c, 24, 304, "Sahip olduğumuz işlem gücü yeniden değer kazanabilir.", 27, "HaasMedium")
    finish(c)


def board3():
    c = start(OUT / "AFTERLIFE_Pafta_03_48x33cm.pdf", 3, "Yerel olanak")
    lines(c, 24, 88, ["YEREL", "MODELLER"], 67, 26.2, "HaasBold")
    txt(c, 24, 146, "Her iş aynı gücü gerektirmez.", 23.4, "HaasMedium", ORANGE)
    lines(c, 24, 180, [
        "Küçük yerel dil modelleri, uygun",
        "cihazlarda basit gündelik işleri",
        "yerine getirmek için denenebilir.",
        "Donanımın yeterliliği cihazdan",
        "cihaza ve göreve göre değişir.",
    ], 18.5, 9.2)
    image(c, "circuit", 225, 44, 231, 217, "cover")
    txt(c, 227, 269, "SÖKÜLMÜŞ BİR TELEFONUN DEVRESİ", 10.8, "HaasMedium", GRAY)
    bullet(c, 24, 252, "Belge arama", 17.5)
    bullet(c, 24, 268, "Kısa metin", 17.5)
    bullet(c, 24, 284, "Ses komutu", 17.5)
    txt(c, 24, 304, "Önce görev seçilir; sonra uygun cihaz bulunur.", 27, "HaasMedium")
    finish(c)


def board4():
    c = start(OUT / "AFTERLIFE_Pafta_04_48x33cm.pdf", 4, "Tasarım fırsatı")
    lines(c, 24, 88, ["YENİDEN", "KULLANIM"], 63, 26.2, "HaasBold")
    txt(c, 24, 146, "Afterlife için müdahale alanı.", 23.4, "HaasMedium", ORANGE)
    lines(c, 24, 180, [
        "Kullanılmayan cihazların işlem,",
        "algılama ve bağlantı yetenekleri",
        "yeniden değerlendirilebilir.",
        "Amaç, uygun küçük görevleri",
        "uygun donanıma yerel olarak",
        "dağıtmanın yolunu araştırmak.",
    ], 18.5, 9.2)
    bullet(c, 24, 249, "Cihazı tanı", 17.5)
    bullet(c, 24, 265, "Görevi eşleştir", 17.5)
    bullet(c, 24, 281, "Yerel olarak çalıştır", 17.5)

    image(c, "parts", 226, 44, 230, 122, "cover")
    txt(c, 228, 174, "ELDEKİ CİHAZ", 10.8, "HaasMedium", GRAY)
    image(c, "macbook", 226, 184, 109, 79)
    image(c, "ps2", 344, 184, 112, 79)
    txt(c, 228, 271, "İŞLEM VE BELLEK", 10.8, "HaasMedium", GRAY)
    txt(c, 346, 271, "İŞLEMCİ VE DEVRE", 10.8, "HaasMedium", GRAY)
    txt(c, 24, 304, "Atıl kapasiteyi gündelik hayata geri katmak.", 27, "HaasMedium")
    finish(c)


if __name__ == "__main__":
    board1()
    board2()
    board3()
    board4()
    print("Created four 48 x 33 cm PDF boards.")
