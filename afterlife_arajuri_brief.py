from pathlib import Path
import subprocess
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import CMYKColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT = Path(__file__).parent
SOURCE = Path('/Users/robinpolat/Documents/Codex/2026-09-27/referenced-chatgpt-conversation-this-is-an')
ASSETS = SOURCE / 'work' / 'assets'
PDF = ROOT / 'AFTERLIFE_AraJuri_50x70.pdf'
PNG = ROOT / 'AFTERLIFE_AraJuri_50x70_4K.png'

AVENIR = Path('/System/Library/Fonts/Avenir.ttc')
pdfmetrics.registerFont(TTFont('Haas', str(AVENIR), subfontIndex=11))
pdfmetrics.registerFont(TTFont('HaasMedium', str(AVENIR), subfontIndex=8))
pdfmetrics.registerFont(TTFont('HaasBold', str(AVENIR), subfontIndex=4))

W, H = 500*mm, 700*mm
BG = CMYKColor(.16,.10,.10,.90)
PANEL = CMYKColor(.10,.07,.07,.82)
PANEL_2 = CMYKColor(.08,.05,.05,.72)
WHITE = CMYKColor(0,0,0,0)
SOFT = CMYKColor(0,0,0,.22)
MUTED = CMYKColor(0,0,0,.42)
ORANGE = CMYKColor(0,.72,.95,0)
COOL = CMYKColor(.58,.08,0,.10)

IMAGES = {
    'organism': ASSETS/'compute_organism_cutout_tall.png',
    'old': ASSETS/'old_phones.jpg',
    'phone': ASSETS/'phone_circuit.jpg',
    'laptop': ASSETS/'macbook_teardown.jpg',
    'console': ASSETS/'ps2_board.jpg',
    'tablet': ASSETS/'tablet_teardown.jpg',
}

c = canvas.Canvas(str(PDF), pagesize=(W,H), pageCompression=1)
c.setTitle('AFTERLIFE | Ara Jüri | Teknolojik Kompost')
c.setAuthor('Robin Polat')
c.setSubject('50 x 70 cm dikey endüstriyel tasarım ara jüri paftası')

def pt(x,y): return x*mm, H-y*mm
def text(x,y,s,size=16,font='Haas',color=WHITE):
    c.setFont(font,size); c.setFillColor(color); c.drawString(*pt(x,y),s)
def right(x,y,s,size=16,font='Haas',color=WHITE):
    c.setFont(font,size); c.setFillColor(color); c.drawRightString(*pt(x,y),s)
def rect(x,y,w,h,color):
    c.setFillColor(color); c.rect(x*mm,H-(y+h)*mm,w*mm,h*mm,fill=1,stroke=0)
def rule(x1,y1,x2,y2,color=MUTED,width=.45):
    c.setStrokeColor(color); c.setLineWidth(width); c.line(x1*mm,H-y1*mm,x2*mm,H-y2*mm)
def draw_contain(path,x,y,w,h):
    im=Image.open(path); iw,ih=im.size
    scale=min(w/iw,h/ih); dw,dh=iw*scale,ih*scale
    c.drawImage(ImageReader(str(path)),(x+(w-dw)/2)*mm,H-(y+(h+dh)/2)*mm,
                width=dw*mm,height=dh*mm,mask='auto')
def draw_crop(path,x,y,w,h,crop):
    im=Image.open(path); iw,ih=im.size
    a,b,sw,sh=crop; scale=max(w/sw,h/sh)
    c.saveState(); p=c.beginPath(); p.rect(x*mm,H-(y+h)*mm,w*mm,h*mm); c.clipPath(p,stroke=0)
    c.drawImage(ImageReader(str(path)),(x-a*scale)*mm,H-(y-b*scale+ih*scale)*mm,
                width=iw*scale*mm,height=ih*scale*mm,mask='auto')
    c.restoreState()
def arrow(x1,y1,x2,y2,color=ORANGE,width=1.0):
    c.setStrokeColor(color); c.setFillColor(color); c.setLineWidth(width)
    c.line(x1*mm,H-y1*mm,x2*mm,H-y2*mm)
    import math
    a=math.atan2(y2-y1,x2-x1); al=3.0
    p=c.beginPath(); p.moveTo(x2*mm,H-y2*mm)
    p.lineTo((x2-al*math.cos(a-.45))*mm,H-(y2-al*math.sin(a-.45))*mm)
    p.lineTo((x2-al*math.cos(a+.45))*mm,H-(y2-al*math.sin(a+.45))*mm)
    p.close(); c.drawPath(p,fill=1,stroke=0)
def label(x,y,n,head,sub=None):
    text(x,y,n,12.5,'HaasBold',ORANGE)
    text(x+15,y,head,12.5,'HaasBold',WHITE)
    if sub: text(x+15,y+7,sub,11.2,'Haas',SOFT)
def dot(x,y,r=1.3,color=ORANGE):
    c.setFillColor(color); c.circle(x*mm,H-y*mm,r*mm,fill=1,stroke=0)

rect(0,0,500,700,BG)

# Identity and oversized title
text(20,20,'ARA JÜRİ / 2040',12.5,'HaasBold',ORANGE)
right(480,20,'Robin Polat',12.5,'HaasMedium',WHITE)
right(480,29,'20191304047',11.5,'Haas',SOFT)
text(20,112,'AFTERLIFE',190,'HaasBold',WHITE)

# The product sits in front of the title, but behind all research information.
draw_contain(IMAGES['organism'],118,20,420,680)

text(22,119,'ÜRÜN ÖLÜR.  KAPASİTE YAŞAR.',14.5,'HaasBold',ORANGE)
text(22,130,'ESKİ ELEKTRONİKLERDEN BÜYÜYEN YEREL HESAPLAMA ALTYAPISI',12.5,'HaasMedium',SOFT)

# Three-step reading route
text(20,137,'PROBLEM',15,'HaasBold',WHITE)
arrow(91,133,127,133,ORANGE,.7)
text(140,137,'DÖNÜŞÜM',15,'HaasBold',WHITE)
arrow(230,133,266,133,ORANGE,.7)
text(279,137,'ORGANİZMA',15,'HaasBold',WHITE)
rule(20,149,480,149,MUTED,.6)

# Problem
text(20,173,'01 / PROBLEM',13,'HaasBold',ORANGE)
text(20,191,'ÇEKMECEDE',27,'HaasBold',WHITE)
text(20,207,'ATIL KAPASİTE.',27,'HaasBold',ORANGE)
rect(20,220,112,72,PANEL)
draw_crop(IMAGES['old'],23,223,106,66,(0,0,1200,800))
text(20,303,'ÜRÜN KULLANILMIYOR.',12.5,'HaasBold',WHITE)
text(20,312,'DONANIM HÂLÂ ÇALIŞABİLİR.',12.5,'HaasMedium',SOFT)

# Transformation
text(20,347,'02 / DÖNÜŞÜM',13,'HaasBold',ORANGE)
rect(20,359,52,42,PANEL)
draw_contain(IMAGES['phone'],23,362,46,36)
arrow(78,380,111,380,ORANGE,1.2)
text(20,415,'ESKİ ÜRÜN',11.5,'HaasBold',SOFT)
text(90,415,'YENİ ALTYAPI',11.5,'HaasBold',WHITE)
text(20,435,'GEÇMİŞİ SİLMEZ.',19,'HaasBold',WHITE)
text(20,450,'PARÇALARI GÖRÜNÜR TUTAR.',19,'HaasBold',ORANGE)

# Three macro details
text(20,480,'03 / ÜRÜNÜN ANATOMİSİ',13,'HaasBold',ORANGE)
draw_crop(IMAGES['organism'],20,492,106,55,(245,275,520,430))
draw_crop(IMAGES['organism'],20,555,106,55,(540,600,380,390))
draw_crop(IMAGES['organism'],20,618,106,55,(320,925,460,360))
text(132,504,'BAĞLANTI',12.5,'HaasBold',WHITE)
text(132,514,'açık düğüm',11.5,'Haas',SOFT)
text(132,567,'HETEROJENLİK',12.5,'HaasBold',WHITE)
text(132,577,'farklı kartlar',11.5,'Haas',SOFT)
text(132,630,'OMURGA',12.5,'HaasBold',WHITE)
text(132,640,'taşıma + akış',11.5,'Haas',SOFT)

# Direct product annotations
dot(326,255); rule(326,255,409,255,ORANGE,.8)
rect(408,242,72,29,PANEL)
label(414,254,'01','MODÜL DÜĞÜMÜ','eklenir / çıkarılır')
dot(355,354); rule(355,354,409,354,ORANGE,.8)
rect(408,341,72,29,PANEL)
label(414,353,'02','GÜÇ + VERİ','merkezi omurga')
dot(347,463); rule(347,463,409,463,ORANGE,.8)
rect(408,450,72,29,PANEL)
label(414,462,'03','SIVI DOLAŞIMI','kapalı devre')

# Speculative circulation flow on the actual object
c.setStrokeColor(ORANGE); c.setLineWidth(2.1)
c.bezier(318*mm,H-541*mm,304*mm,H-470*mm,321*mm,H-390*mm,333*mm,H-315*mm)
c.setStrokeColor(COOL); c.setLineWidth(1.4)
c.bezier(326*mm,H-548*mm,315*mm,H-473*mm,331*mm,H-398*mm,341*mm,H-322*mm)
text(414,488,'GİDİŞ',10.5,'HaasBold',ORANGE)
text(454,488,'DÖNÜŞ',10.5,'HaasBold',COOL)

# Technological compost / root layer
rect(0,674,500,26,PANEL_2)
text(20,686,'TEKNOLOJİK KOMPOST',11.8,'HaasBold',ORANGE)
text(151,686,'ESKİ CİHAZ',11.2,'HaasBold',SOFT)
arrow(221,682,247,682,ORANGE,.65)
text(258,686,'DONANIM',11.2,'HaasBold',SOFT)
arrow(322,682,348,682,ORANGE,.65)
text(359,686,'YENİ SİSTEM',11.2,'HaasBold',WHITE)
right(480,696,'AFTERLIFE / Domestic Second-Life Computing System',8.8,'Haas',SOFT)

c.showPage(); c.save()
subprocess.run([
    'pdftoppm','-png','-singlefile','-scale-to-x','2926','-scale-to-y','4096',
    str(PDF),str(PNG.with_suffix(''))
],check=True)
print(PDF); print(PNG)
