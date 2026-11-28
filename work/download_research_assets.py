from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen
from io import BytesIO

from PIL import Image, ImageOps


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "work" / "research_assets"
OUT.mkdir(parents=True, exist_ok=True)


def commons(filename: str, width: int = 2200) -> str:
    return f"https://commons.wikimedia.org/wiki/Special:Redirect/file/{quote(filename)}?width={width}"


ASSETS = {
    # Pafta 01 / bilgisayar kabuğunun tarihçesi
    "ibm360": commons("IBM System 360 model 40 panel.jpg"),
    "ibm5150": commons("IBM PC-5150.JPG"),
    "open_case": commons("Case2.jpg"),
    "macmini_open": commons("Mac Mini opened to show internals.jpg"),

    # Pafta 02 / tarihsel referanslar ve güncel sinyaller
    "autoprogettazione": "https://lh3.googleusercontent.com/ci/AL18g_R2lLCX740FlIJW0N4_yCRZfSg2sze3VnMyy98Av2ndbxlONBO9K2Gro3wdAQILj0SIJj48nKBr=w2000",
    "ore_streams": "https://26.bio.si/media/cache/76/4e/764e1697152bc15e387f6b20345c19dd.jpg",
    "framework_mainboard": "https://images.frame.work/frameworkmarketplace/tPZZ-KiZ6w-ZIXeY_sustainability_module-re-use.jpg?auto=format%2Ccompress",
    "nokia_thumb": "https://pbs.twimg.com/amplify_video_thumb/2104183411128586240/img/IKJivL79V4LKgyRA.jpg",
    "nokia_avatar": "https://pbs.twimg.com/profile_images/2099276483718172672/_O8rTHxx_200x200.jpg",
    "phoneborg": "https://opengraph.githubassets.com/fc211995552ef361040feb1099e1b41179b637155e7a83d7862cd0dd8cf1dccb/dzaczek/phoneborg",

    # Pafta 03 / donanım morfolojisi
    "camera_module": commons("Redmi Note 8 - camera module-4930.jpg"),
    "heatsink": commons("Laptop Heatsink.jpg"),
    "wifi_card": commons("Intel Centrino Wireless-N 2230-2106.jpg"),
    "ssd": commons("WesterDigital-Black-NVMe-SSD.jpg"),
    "sbc": commons("Top view of an Orange Pi One single-board computer.jpg"),

    # Pafta 03 / taşıyıcı sistem referansları
    "server_rack": commons("Servers in a Rack.jpg"),
    "din_rail": commons("Components for DIN rail.JPG"),
    "pcie_slots": commons("Asus P8H61-MX USB3 - PCIEX slots-6073.jpg"),
    "pegboard": commons("Various tools hanging on a pegboard in a workshop setting with natural light filtering in.jpg"),
    "vesa_mount": commons("Monitor arm stand (1).jpg"),
    "eurorack": commons("Eurorack Modular Synthesizer Closeup.jpg"),
    "camera_rig": commons("DSLR Video rig.jpg"),
    "tool_wall": commons("Werkzeugwand.jpg"),
}


def download_as_jpeg(name: str, url: str) -> None:
    dst = OUT / f"{name}.jpg"
    if dst.exists() and dst.stat().st_size > 20_000:
        print(f"keep  {dst.name}")
        return
    req = Request(url, headers={"User-Agent": "Mozilla/5.0 AFTERLIFE research board"})
    with urlopen(req, timeout=60) as response:
        raw = response.read()
    im = Image.open(BytesIO(raw))
    im = ImageOps.exif_transpose(im).convert("RGB")
    im.save(dst, "JPEG", quality=94, subsampling=0, optimize=True)
    print(f"saved {dst.name} {im.width}x{im.height}")


if __name__ == "__main__":
    for key, source in ASSETS.items():
        try:
            download_as_jpeg(key, source)
        except Exception as exc:
            print(f"ERROR {key}: {exc}")
