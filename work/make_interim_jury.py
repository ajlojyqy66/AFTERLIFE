from pathlib import Path
import subprocess
import make_afterlife_technological_compost as d
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm

d.W, d.H = 500*mm, 700*mm
OUT = d.ROOT / 'outputs'
PDF = OUT / 'AFTERLIFE_Ara_Juri_50x70.pdf'
PNG = OUT / 'AFTERLIFE_Ara_Juri_4K.png'
c = canvas.Canvas(str(PDF), pagesize=(d.W,d.H), pageCompression=1)
c.setTitle('AFTERLIFE | Teknolojik Kompost | Ara Jüri')
c.setAuthor('Robin Polat')
c.setFillColor(d.WHITE)
c.rect(0,0,d.W,d.H,fill=1,stroke=0)

def t(x,y,s,size=18,font='Haas',color=d.BLACK):
    d.txt(c,x,y,s,size,font,color)

def p(x,y,s,w,size=18,color=d.DARK):
    return d.wrapped(c,x,y,s,size,w,size*0.46,'Haas',color)

def section(x,y,n,title):
    t(x,y,n,16,'HaasBold',d.ORANGE)
    t(x+15,y,title,22,'HaasBold')

t(24,26,'AFTERLIFE',25,'HaasBold')
d.right_txt(c,476,26,'ARA JÜRİ / TASARIM ARAŞTIRMASI',14,'HaasMedium',d.GRAY)
t(24,63,'TEKNOLOJİK',56,'HaasBold')
t(24,86,'KOMPOST',56,'HaasBold')
t(24,103,'Geçmişin donanımı, yeni bir yaşamı besler.',23,'HaasMedium',d.ORANGE)

section(24,130,'01','BAŞLANGIÇ SORUSU')
t(24,146,'Bir cihazın ömrü bittiğinde, içindeki kapasite de biter mi?',24,'HaasMedium')
p(24,159,'Çekmecede kalan telefon, laptop ve konsollar; hâlâ kullanılabilir işlem gücü, bellek ve sensörler taşıyabilir.',270)
p(326,159,'2050 senaryosu: Hesaplamaya erişim kiralandıkça, sahip olduğumuz donanım yeniden değer kazanabilir.',150,17)

section(24,200,'02','ARAŞTIRMADAN TASARIM KARARINA')
for x,title,body in [
    (24,'KASA / ERİŞİM','Donanıma müdahale edebilmek için açık bir iskelet.'),
    (180,'YENİDEN KULLANIM','Farklı kartları kabul eden değişebilir bağlantılar.'),
    (336,'TEKNOLOJİK KOMPOST','Eski parçalarla beslenerek büyüyen bir sistem.')]:
    t(x,216,title,16,'HaasBold',d.ORANGE)
    p(x,228,body,140,18)

section(24,270,'03','GELİNEN NOKTA')
t(24,291,'COMPUTE',30,'HaasBold')
t(24,305,'ORGANISM',30,'HaasBold')
p(24,323,'Eski elektronik kartları ortak bir hesaplama altyapısında bir araya getiren, dallanarak büyüyen ürün önerisi.',166,20)
t(24,378,'İSKELETİN HER DALI ÇALIŞIR.',17,'HaasBold',d.ORANGE)
p(24,390,'Taşıma, güç, veri ve soğutma; tüm yapıya yayılan ortak bir ağ olarak düşünülür.',161,18)
t(24,429,'2050 / TERMAL DOLAŞIM',16,'HaasBold')
p(24,441,'İskelet içindeki kapalı mikrokanallarda iki fazlı sıvı dolaşımı: geliştirilmesi ve sınanması gereken bir tasarım varsayımı.',161,17)

# Retain the approved product image and its original aspect ratio.
d.draw_image(c,'organism',199,263,277,308,'contain')
t(24,497,'GEÇMİŞİN KAYNAKLARI',15,'HaasBold',d.GRAY)
for key,x,label in [('phone_board',24,'TELEFON'),('laptop_board',81,'LAPTOP'),('console_board',138,'KONSOL')]:
    d.draw_image(c,key,x,505,48,38,'contain')
    t(x,552,label,13,'HaasMedium',d.GRAY)

t(24,579,'ESKİ PARÇALAR YENİ SİSTEMİ GÜBRELER.',28,'HaasBold')
t(24,593,'BİRLİKTE YENİDEN HAYATA DÖNERLER.',28,'HaasBold',d.ORANGE)

section(24,620,'04','BİR SONRAKİ ADIM')
for x,title,body in [
    (24,'BAĞLANTIYI DENE','Bir kart ve sökülebilir adaptör için fiziksel maket.'),
    (180,'BÜYÜMEYİ SIN A','Farklı kartlarla dal, erişim ve denge denemeleri.'),
    (336,'ÇALIŞMAYI GÖSTER','Küçük bir yerel görev; ekleme ve çıkarma senaryosu.')]:
    title=title.replace('SIN A','SINA')
    t(x,636,title,17,'HaasBold',d.ORANGE)
    p(x,648,body,140,17)
t(24,684,'Robin Polat  /  20191304047',15,'HaasMedium')
d.right_txt(c,476,684,'AFTERLIFE / ARAŞTIRMA → ÖNERİ → DENEME',13,'HaasMedium',d.GRAY)
c.showPage()
c.save()
subprocess.run(['pdftoppm','-png','-singlefile','-scale-to-x','2926','-scale-to-y','4096',str(PDF),str(PNG.with_suffix(''))],check=True)
print(PDF)
print(PNG)
