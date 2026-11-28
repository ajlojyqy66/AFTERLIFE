import subprocess
import make_afterlife_technological_compost as d
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm

d.W,d.H=500*mm,700*mm
out=d.ROOT/'outputs'
pdf=out/'AFTERLIFE_Ara_Juri_50x70.pdf'
png=out/'AFTERLIFE_Ara_Juri_4K.png'
d.IMAGES.update({'open_case':d.ROOT/'work/research_assets/open_case.jpg','framework':d.ROOT/'work/research_assets/framework_mainboard.jpg'})
c=canvas.Canvas(str(pdf),pagesize=(d.W,d.H),pageCompression=1)
c.setTitle('AFTERLIFE | Birlikte Hayata Dönüş | Ara Jüri')
c.setAuthor('Robin Polat')
c.setFillColor(d.WHITE);c.rect(0,0,d.W,d.H,fill=1,stroke=0)
def t(x,y,s,size=24,font='HaasMedium',color=d.BLACK):
    d.txt(c,x,y,s,size,font,color)
def center(y,s,size,font='HaasBold',color=d.BLACK):
    c.setFillColor(color);c.setFont(font,size);c.drawCentredString(250*mm,d.H-y*mm,s)
def photo(key,x,y,w,h):
    d.draw_image(c,key,x,y,w,h,'contain')

t(23,25,'AFTERLIFE',26,'HaasBold')
d.right_txt(c,477,25,'ARA JÜRİ',18,'HaasMedium',d.GRAY)
center(63,'BİRLİKTE',80)
center(96,'HAYATA DÖNÜŞ.',80,color=d.ORANGE)
center(116,'Eski donanım, yeni bir sistemi gübreler.',28,'HaasMedium')

# One dominant, centrally aligned image; supporting photos describe its origins.
photo('organism',105,137,290,435)
t(22,167,'KAYNAK',25,'HaasBold',d.ORANGE)
photo('old_devices',22,180,83,63)
t(22,257,'Eski cihazlar',23)
photo('phone_board',26,279,76,58)
t(22,351,'Yaşayan kartlar',23)
photo('console_board',24,373,80,62)
t(22,449,'Yeni kapasite',23)

t(397,167,'ARAŞTIRMA',23,'HaasBold',d.ORANGE)
photo('open_case',397,180,81,63)
t(397,257,'Açık yapı',23)
photo('framework',397,279,81,58)
t(397,351,'Yeniden kullanım',21)
photo('laptop_board',397,373,81,62)
t(397,449,'Ortak bağlantı',22)

center(579,'TEKNOLOJİK KOMPOST',34,color=d.ORANGE)
center(593,'Eski kartlarla büyüyen, güç, veri ve soğutmayı',24,'HaasMedium')
center(604,'tüm iskelete dağıtan bir bilgisayar önerisi.',24,'HaasMedium')

t(23,632,'SIRADA',21,'HaasBold',d.ORANGE)
for x,n,title,a,b in [(23,'01','BAĞLA','Sökülebilir','adaptör maketi'),(182,'02','BÜYÜT','Farklı kartlarla','yerleşim denemesi'),(341,'03','ÇALIŞTIR','Küçük bir yerel','görev prototipi')]:
    t(x,649,n,21,'HaasBold',d.ORANGE)
    t(x+16,649,title,25,'HaasBold')
    t(x,661,a,21,'Haas',d.DARK)
    t(x,671,b,21,'Haas',d.DARK)
t(23,691,'Robin Polat / 20191304047',16,'HaasMedium')
d.right_txt(c,477,691,'2050 / SPEKÜLATİF TASARIM',16,'HaasMedium',d.GRAY)
c.showPage();c.save()
subprocess.run(['pdftoppm','-png','-singlefile','-scale-to-x','2926','-scale-to-y','4096',str(pdf),str(png.with_suffix(''))],check=True)
print(pdf)
