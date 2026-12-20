# NOVA: Kayıp Bilincin Peşinde
# Algoritma ve Programlama - Python / Pygame
# Harici resim veya ses dosyası gerektirmez.
import math
import random
import pygame

pygame.init()
W, H = 1000, 650
ekran = pygame.display.set_mode((W, H))
pygame.display.set_caption('NOVA | Kayıp Bilincin Peşinde')
saat = pygame.time.Clock()

BEYAZ = (236, 245, 255)
SOLUK = (151, 175, 205)
TURKUAZ = (54, 245, 224)
MOR = (174, 111, 255)
PEMBE = (255, 91, 155)
SARI = (255, 215, 101)
YESIL = (108, 246, 145)
MAVI = (86, 156, 255)
PANEL = (15, 22, 43)
ALAN = pygame.Rect(30, 135, 940, 440)
PORTAL = pygame.Rect(908, 490, 48, 64)
BASLANGIC = (74, 205)
RENKLER = [TURKUAZ, MOR, SARI, PEMBE]
RENK_ADLARI = ['Turkuaz', 'Mor', 'Sarı', 'Pembe']

fontlar = {boy: pygame.font.SysFont('arial', boy, bold=boy >= 30)
            for boy in (15, 17, 19, 22, 25, 30, 36, 46, 64)}

BOLUMLER = [
    ('Terk Edilmiş Laboratuvar', '01 / UYANIŞ', TURKUAZ,
     'NOVA, boş bir laboratuvarda gözlerini açar.',
     '5 enerji kristalini topla, sonra çıkış portalına git.',
     'Yön tuşları / WASD: hareket'),
    ('Neon Şehir', '02 / ZAMAN KIRILMASI', MOR,
     'Şehrin sokaklarında arızalı devriye robotları dolaşıyor.',
     '4 veri küresini topla. Zamanı dondurarak devriyeleri geç.',
     'SPACE: zamanı 3 saniye dondur (7 saniyede yenilenir)'),
    ('Karanlık Tüneller', '03 / KAYIP SİNYAL', MAVI,
     'Tünellerde ışık yok. Hafızanın izleri duvarların ardında.',
     '4 sinyal işaretini bul ve labirentten çık.',
     'SPACE: radarı 2 saniye aç (5 saniyede yenilenir)'),
    ('Robot Fabrikası', '04 / HAFIZA PROTOKOLÜ', PEMBE,
     'Eski bir üretim hattı NOVA’nın kimliğini tanıyor.',
     'Gösterilen 4 rengi sırayla, ilgili terminallerde E ile gir.',
     'E: terminali kullan | SPACE: renk dizisini tekrar göster'),
    ('Yapay Zekâ Merkezi', '05 / SON BAĞLANTI', YESIL,
     'NOVA, şehrin enerji ağını yeniden kurabilecek tek robot.',
     '3 enerji terminalini hedef değerlerine getir ve portala git.',
     'E: yakın terminali ve sonraki terminali bir kademe artır')
]

# Her sahnenin duvarları ve nesneleri ayrı listelerde tutulur.
DUVARLAR = [
    [(275, 135, 32, 220), (515, 365, 32, 210), (740, 135, 32, 215)],
    [(315, 135, 30, 150), (565, 425, 30, 150), (795, 135, 30, 170)],
    [(220, 135, 24, 330), (410, 245, 24, 330),
     (600, 135, 24, 330), (790, 245, 24, 330)],
    [(390, 135, 32, 155), (580, 420, 32, 155)],
    [(330, 135, 30, 145), (650, 430, 30, 145)]
]
NESNE_KONUMLARI = [
    [(165, 245), (380, 190), (465, 480), (660, 250), (860, 415)],
    [(190, 465), (430, 200), (690, 480), (880, 210)],
    [(320, 520), (510, 190), (700, 520), (875, 190)],
    [], []
]
TERMINAL_KONUMLARI = [(160, 215), (835, 215), (160, 490), (835, 410)]
ENERJI_KONUMLARI = [(200, 400), (500, 225), (800, 390)]
ENERJI_ADLARI = ['ŞEHİR', 'LAB', 'MERKEZ']
HEDEF = [2, 1, 2]

# Devriye: merkez x, merkez y, hareket mesafesi, yön, hız, faz.
DEVRİYE_VERISI = [
    [(430, 350, 110, 'y', 1.6, 0), (830, 365, 110, 'y', 1.8, 2)],
    [(230, 350, 145, 'y', 2.1, 0), (480, 355, 150, 'y', 2.4, 1),
     (720, 350, 150, 'y', 2.2, 2), (880, 350, 145, 'y', 2.5, 3)],
    [],
    [(300, 355, 130, 'y', 1.8, 0), (700, 350, 135, 'y', 2.1, 2)],
    []
]

rng = random.Random(2186)
yildizlar = [(rng.randrange(W), rng.randrange(H), rng.randrange(1, 3))
             for _ in range(110)]


def yazi(metin, x, y, boy=22, renk=BEYAZ, merkez=True):
    resim = fontlar[boy].render(str(metin), True, renk)
    ekran.blit(resim, resim.get_rect(center=(x, y)) if merkez else (x, y))


def kutu(rect, dolgu=PANEL, kenar=None, radius=12):
    pygame.draw.rect(ekran, dolgu, rect, border_radius=radius)
    if kenar:
        pygame.draw.rect(ekran, kenar, rect, 2, border_radius=radius)


def isik(x, y, renk, yaricap):
    # Yarı saydam halkalar neon ışık etkisi oluşturur.
    s = pygame.Surface((yaricap * 2, yaricap * 2), pygame.SRCALPHA)
    for r, alfa in [(yaricap, 18), (int(yaricap * .72), 30),
                    (int(yaricap * .45), 55)]:
        pygame.draw.circle(s, (*renk, alfa), (yaricap, yaricap), r)
    ekran.blit(s, (x - yaricap, y - yaricap))


def robot_ciz(x, y, t, renk=TURKUAZ, buyukluk=1):
    # Tek bir küçük yüzeyde çizim yapıp menüde büyütüyoruz.
    s = pygame.Surface((70, 76), pygame.SRCALPHA)
    z = int(math.sin(t * 5) * 2)
    pygame.draw.ellipse(s, (4, 8, 19, 160), (12, 64, 46, 8))
    pygame.draw.line(s, SOLUK, (35, 14+z), (35, 5+z), 3)
    pygame.draw.circle(s, PEMBE, (35, 5+z), 4)
    pygame.draw.rect(s, (90, 100, 160), (18, 40+z, 34, 24), border_radius=7)
    pygame.draw.rect(s, (188, 211, 231), (12, 14+z, 46, 32), border_radius=9)
    pygame.draw.rect(s, (12, 24, 44), (17, 19+z, 36, 22), border_radius=6)
    goz = 2 if int(t * 10) % 47 == 0 else 5
    for gx in (26, 44):
        pygame.draw.rect(s, renk, (gx-4, 29+z-goz, 8, goz*2), border_radius=3)
    pygame.draw.circle(s, renk, (35, 52+z), 6)
    pygame.draw.rect(s, SOLUK, (8, 43+z, 8, 15), border_radius=4)
    pygame.draw.rect(s, SOLUK, (54, 43+z, 8, 15), border_radius=4)
    for fx in (19, 39):
        pygame.draw.rect(s, (205, 221, 239), (fx, 62+z, 12, 5), border_radius=2)
    if buyukluk != 1:
        s = pygame.transform.smoothscale(s, (int(70*buyukluk), int(76*buyukluk)))
    ekran.blit(s, s.get_rect(center=(x, y)))


def arka_plan(bolum, t):
    renk = BOLUMLER[bolum][2]
    taban = [(12, 22, 39), (29, 13, 44), (9, 15, 29),
             (36, 15, 34), (10, 30, 36)][bolum]
    ekran.fill(taban)
    for x, y, r in yildizlar:
        pygame.draw.circle(ekran, (53, 65, 89), (x, y), r)
    for x in range(30, 971, 40):
        pygame.draw.line(ekran, (35, 45, 65), (x, 135), (x, 575))
    for y in range(135, 576, 40):
        pygame.draw.line(ekran, (35, 45, 65), (30, y), (970, y))
    pygame.draw.rect(ekran, renk, ALAN, 2, border_radius=8)
    # Her mekân için ayrı dekoratif desen.
    if bolum == 0:
        for x in range(90, 940, 145):
            pygame.draw.rect(ekran, (34, 62, 75), (x, 145, 54, 25), border_radius=5)
            pygame.draw.line(ekran, renk, (x+8, 153), (x+46, 153), 2)
    elif bolum == 1:
        for x in range(55, 940, 70):
            pygame.draw.rect(ekran, (54, 30, 77), (x, 548, 45, 22))
            pygame.draw.line(ekran, renk, (x, 548), (x+45, 548), 2)
    elif bolum == 2:
        for x in range(55, 940, 95):
            pygame.draw.circle(ekran, (28, 45, 65), (x, 155), 8, 2)
    elif bolum == 3:
        for y in (300, 330, 360):
            pygame.draw.line(ekran, (79, 35, 61), (40, y), (960, y), 3)
            for x in range(50, 960, 55):
                pygame.draw.line(ekran, (79, 35, 61), (x, y-7), (x+12, y+7), 2)
    else:
        for r in (60, 95, 135):
            pygame.draw.circle(ekran, (23, 62, 65), (500, 365), r, 2)
        for x in (200, 500, 800):
            pygame.draw.line(ekran, (26, 70, 72), (x, 165), (x, 540), 3)


def kristal_ciz(x, y, t, renk):
    y += int(math.sin(t*4+x)*4)
    isik(x, y, renk, 29)
    pygame.draw.polygon(ekran, renk, [(x,y-15),(x+11,y),(x,y+15),(x-11,y)])
    pygame.draw.line(ekran, BEYAZ, (x,y-12), (x,y+10), 2)


def portal_ciz(acik, t):
    renk = TURKUAZ if acik else SOLUK
    x, y = PORTAL.center
    if acik:
        isik(x, y, renk, 55)
    kutu(PORTAL, (14, 28, 48), renk, 10)
    for i in range(3):
        yy = PORTAL.top + 10 + int((t*35+i*17) % 44)
        pygame.draw.line(ekran, renk, (PORTAL.left+7, yy), (PORTAL.right-7, yy), 2)
    yazi('ÇIKIŞ' if acik else 'KİLİTLİ', x, PORTAL.top-12, 15, renk)


class Oyun:
    def __init__(self):
        self.durum = 'menu'
        self.bolum = 0
        self.puan = 0
        self.can = 3
        self.sure = 0.0
        self.en_iyi = 0
        self.t = 0.0
        self.parcaciklar = []
        self.mesaj = ''
        self.mesaj_sure = 0
        self.sahne_hazirla()

    def sahne_hazirla(self):
        self.robot = pygame.Rect(0, 0, 32, 38)
        self.robot.center = BASLANGIC
        self.duvarlar = [pygame.Rect(*d) for d in DUVARLAR[self.bolum]]
        self.nesneler = [pygame.Rect(x-13, y-13, 26, 26)
                         for x,y in NESNE_KONUMLARI[self.bolum]]
        self.devriye_zamani = 0.0
        self.koruma = 1.5
        self.guc = 0.0
        self.bekleme = 0.0
        self.parcaciklar = []
        self.mesaj_sure = 0
        self.dizi = random.sample(range(4), 4)
        self.dizi_adim = 0
        self.goster = 5.0
        self.enerji = [0, 0, 0]
        self.terminal = [pygame.Rect(x-32,y-32,64,64) for x,y in TERMINAL_KONUMLARI]
        self.enerji_terminal = [pygame.Rect(x-40,y-34,80,68) for x,y in ENERJI_KONUMLARI]

    def yeni_oyun(self):
        self.bolum, self.puan, self.can = 0, 0, 3
        self.sure = 0.0
        self.sahne_hazirla()
        self.durum = 'giris'

    def bildir(self, mesaj):
        self.mesaj, self.mesaj_sure = mesaj, 2.8

    def patlama(self, x, y, renk):
        for i in range(18):
            a = random.uniform(0, math.tau)
            v = random.uniform(30, 120)
            self.parcaciklar.append([float(x),float(y),math.cos(a)*v,
                                     math.sin(a)*v,.65,renk])

    def hedef_tamam(self):
        if self.bolum <= 2:
            return not self.nesneler
        if self.bolum == 3:
            return self.dizi_adim == 4
        return self.enerji == HEDEF

    def devriyeler(self):
        sonuc = []
        for x,y,mesafe,yon,hiz,faz in DEVRİYE_VERISI[self.bolum]:
            kayma = int(math.sin(self.devriye_zamani*hiz+faz)*mesafe)
            cx,cy = (x+kayma,y) if yon == 'x' else (x,y+kayma)
            sonuc.append(pygame.Rect(cx-19,cy-19,38,38))
        return sonuc

    def hareket(self, dx, dy):
        # X ve Y eksenlerini ayrı kontrol etmek duvar boyunca kaymayı sağlar.
        self.robot.x += dx
        for d in self.duvarlar:
            if self.robot.colliderect(d):
                if dx > 0: self.robot.right = d.left
                elif dx < 0: self.robot.left = d.right
        self.robot.y += dy
        for d in self.duvarlar:
            if self.robot.colliderect(d):
                if dy > 0: self.robot.bottom = d.top
                elif dy < 0: self.robot.top = d.bottom
        self.robot.clamp_ip(ALAN.inflate(-8,-8))

    def guc_kullan(self):
        if self.bolum in (1,2) and self.bekleme <= 0:
            self.guc = 3.0 if self.bolum == 1 else 2.0
            self.bekleme = 7.0 if self.bolum == 1 else 5.0
            self.bildir('Zaman donduruldu!' if self.bolum == 1 else 'Radar etkin!')
        elif self.bolum == 3 and not self.hedef_tamam():
            self.goster = 5.0
            self.bildir('Hafıza dizisi yeniden gösteriliyor.')

    def terminal_kullan(self):
        if self.bolum not in (3,4):
            return
        if self.bolum == 3 and not self.hedef_tamam():
            for i, r in enumerate(self.terminal):
                if self.robot.colliderect(r.inflate(35,35)):
                    if i == self.dizi[self.dizi_adim]:
                        self.dizi_adim += 1
                        if self.dizi_adim == 4:
                            self.puan += 300
                        self.patlama(*r.center, RENKLER[i])
                        self.bildir('Doğru bağlantı!')
                    else:
                        self.puan = max(0,self.puan-50)
                        self.dizi_adim = 0
                        self.goster = 5.0
                        self.bildir('Dizi sıfırlandı. Tekrar dene!')
                    return
        elif self.bolum == 4:
            for i,r in enumerate(self.enerji_terminal):
                if self.robot.colliderect(r.inflate(35,35)):
                    # Bir terminal komşusunu da etkiler; mod 3 ile 0-1-2 döngüsü.
                    self.enerji[i] = (self.enerji[i]+1)%3
                    j = (i+1)%3
                    self.enerji[j] = (self.enerji[j]+1)%3
                    self.patlama(*r.center, YESIL)
                    self.bildir('Enerji ağı güncellendi.')
                    return
        self.bildir('Bir terminale yaklaş ve E tuşuna bas.')

    def tus(self, k):
        if self.durum == 'menu':
            if k == pygame.K_RETURN: self.yeni_oyun()
            elif k == pygame.K_ESCAPE: return False
        elif self.durum == 'giris':
            if k == pygame.K_RETURN: self.durum = 'oyun'
            elif k == pygame.K_ESCAPE: self.durum = 'menu'
        elif self.durum == 'oyun':
            if k in (pygame.K_p, pygame.K_ESCAPE): self.durum = 'duraklat'
            elif k == pygame.K_SPACE: self.guc_kullan()
            elif k == pygame.K_e: self.terminal_kullan()
        elif self.durum == 'duraklat':
            if k in (pygame.K_p, pygame.K_RETURN): self.durum = 'oyun'
            elif k == pygame.K_ESCAPE: self.durum = 'menu'
        elif self.durum == 'gecis':
            if k == pygame.K_RETURN:
                self.bolum += 1
                self.can = min(3,self.can+1)
                self.sahne_hazirla()
                self.durum = 'giris'
        elif self.durum == 'karar':
            if k in (pygame.K_1, pygame.K_KP1): self.durum = 'final1'
            elif k in (pygame.K_2, pygame.K_KP2): self.durum = 'final2'
        elif self.durum in ('kayip','final1','final2'):
            if k == pygame.K_r: self.yeni_oyun()
            elif k == pygame.K_ESCAPE: self.durum = 'menu'
        return True

    def guncelle(self, dt):
        self.t += dt
        if self.durum != 'oyun': return
        self.sure += dt
        self.koruma = max(0,self.koruma-dt)
        self.guc = max(0,self.guc-dt)
        self.bekleme = max(0,self.bekleme-dt)
        self.goster = max(0,self.goster-dt)
        self.mesaj_sure = max(0,self.mesaj_sure-dt)
        if not (self.bolum == 1 and self.guc > 0):
            self.devriye_zamani += dt
        tuslar = pygame.key.get_pressed()
        dx = int(tuslar[pygame.K_RIGHT] or tuslar[pygame.K_d])-int(tuslar[pygame.K_LEFT] or tuslar[pygame.K_a])
        dy = int(tuslar[pygame.K_DOWN] or tuslar[pygame.K_s])-int(tuslar[pygame.K_UP] or tuslar[pygame.K_w])
        hiz = 270*dt/(math.sqrt(2) if dx and dy else 1)
        self.hareket(round(dx*hiz),round(dy*hiz))
        for n in self.nesneler[:]:
            if self.robot.colliderect(n):
                self.nesneler.remove(n)
                self.puan += 100
                self.patlama(*n.center,BOLUMLER[self.bolum][2])
        for d in self.devriyeler():
            if self.robot.colliderect(d) and self.koruma <= 0:
                self.can -= 1
                self.koruma = 2.0
                self.bildir('Enerji azaldı! Kısa süreli koruma etkin.')
                self.patlama(*self.robot.center,PEMBE)
        for p in self.parcaciklar[:]:
            p[0] += p[2]*dt
            p[1] += p[3]*dt
            p[4] -= dt
            if p[4] <= 0: self.parcaciklar.remove(p)
        if self.can <= 0:
            self.en_iyi = max(self.en_iyi,self.puan)
            self.durum = 'kayip'
        elif self.hedef_tamam() and self.robot.colliderect(PORTAL):
            self.puan += 150
            self.en_iyi = max(self.en_iyi,self.puan)
            self.durum = 'gecis' if self.bolum < 4 else 'karar'

    def panel_ciz(self):
        renk = BOLUMLER[self.bolum][2]
        kutu((25,15,950,105),PANEL,renk)
        yazi(BOLUMLER[self.bolum][0],45,24,30,renk,False)
        yazi(f'SAHNE {self.bolum+1}/5',850,45,19,BEYAZ)
        yazi(f'PUAN {self.puan:04d}',48,79,19,SARI,False)
        yazi('ENERJİ',245,79,17,SOLUK,False)
        for i in range(3):
            kutu((320+i*28,80,22,15),PEMBE if i<self.can else (49,49,70),None,4)
        yazi(f'SÜRE {int(self.sure)//60:02d}:{int(self.sure)%60:02d}',485,79,19,BEYAZ,False)
        if self.bolum <= 2:
            hedef = f'KALAN: {len(self.nesneler)}'
        elif self.bolum == 3:
            hedef = f'DİZİ: {self.dizi_adim}/4'
        else:
            hedef = 'HEDEF: 2 / 1 / 2'
        yazi(hedef,790,89,19,renk)
        for i in range(5):
            kutu((865+i*17,72,12,5),renk if i<=self.bolum else (62,65,85),None,2)

    def oyun_ciz(self):
        renk = BOLUMLER[self.bolum][2]
        arka_plan(self.bolum,self.t)
        for d in self.duvarlar:
            kutu(d,(45,56,83),renk,5)
        for n in self.nesneler:
            kristal_ciz(*n.center,self.t,renk)
        for d in self.devriyeler():
            isik(*d.center,PEMBE,32)
            kutu(d,(73,32,62),PEMBE,9)
            pygame.draw.rect(ekran,(21,20,42),d.inflate(-10,-13),border_radius=5)
            pygame.draw.circle(ekran,MAVI if self.bolum==1 and self.guc>0 else SARI,d.center,5)
        if self.bolum == 3:
            for i,r in enumerate(self.terminal):
                isik(*r.center,RENKLER[i],43)
                kutu(r,(28,32,53),RENKLER[i])
                pygame.draw.circle(ekran,RENKLER[i],r.center,15)
                yazi(RENK_ADLARI[i],r.centerx,r.bottom+13,15,RENKLER[i])
                if self.robot.colliderect(r.inflate(35,35)):
                    yazi('E',r.centerx,r.top-12,17,BEYAZ)
        if self.bolum == 4:
            for i,r in enumerate(self.enerji_terminal):
                dogru = self.enerji[i] == HEDEF[i]
                c = YESIL if dogru else MOR
                isik(*r.center,c,55)
                kutu(r,(20,42,51),c)
                yazi(ENERJI_ADLARI[i],r.centerx,r.top+13,15,c)
                yazi(f'{self.enerji[i]} / {HEDEF[i]}',r.centerx,r.centery+10,25,BEYAZ)
                if self.robot.colliderect(r.inflate(35,35)):
                    yazi('E',r.centerx,r.top-13,17,BEYAZ)
            yazi('Şehir → Lab → Merkez → Şehir',500,365,19,YESIL)
        portal_ciz(self.hedef_tamam(),self.t)
        for x,y,vx,vy,omur,c in self.parcaciklar:
            pygame.draw.circle(ekran,c,(int(x),int(y)),max(1,int(omur*5)))
        if self.koruma<=0 or int(self.t*10)%2==0:
            robot_ciz(*self.robot.center,self.t,renk)
        if self.bolum == 2:
            # Karanlık katman: robot çevresi ve radar dışında görüş sınırlı.
            sis = pygame.Surface((W,H),pygame.SRCALPHA)
            sis.fill((2,5,15,236))
            r = 175 if self.guc>0 else 83
            pygame.draw.circle(sis,(2,5,15,150),self.robot.center,r+24)
            pygame.draw.circle(sis,(0,0,0,0),self.robot.center,r)
            ekran.blit(sis,(0,0))
            if self.guc>0:
                pygame.draw.circle(ekran,MAVI,self.robot.center,int(40+(self.t*90)%135),2)
                for n in self.nesneler:
                    pygame.draw.circle(ekran,MAVI,n.center,8,2)
                if self.hedef_tamam():
                    pygame.draw.circle(ekran,TURKUAZ,PORTAL.center,10,2)
        self.panel_ciz()
        kutu((25,587,950,50),PANEL,renk)
        if self.hedef_tamam():
            bilgi = 'Görev tamamlandı! Sağ alttaki portala git.'
        elif self.bolum == 0:
            bilgi = 'Kristalleri topla, devriyelerden uzak dur.'
        elif self.bolum in (1,2):
            ad = 'Zaman' if self.bolum==1 else 'Radar'
            bilgi = f'SPACE: {ad} | '+('ETKİN' if self.guc>0 else f'{self.bekleme:.1f} sn' if self.bekleme>0 else 'HAZIR')
        elif self.bolum == 3:
            bilgi = 'E: renk gir | SPACE: diziyi tekrar gör'
        else:
            bilgi = 'E: seçili terminal ve sonraki terminal +1 (2’den sonra 0)'
        yazi(bilgi,430,611,17,renk)
        yazi('P: Duraklat',870,611,17,SOLUK)
        if self.bolum == 3 and self.goster>0 and not self.hedef_tamam():
            kutu((330,250,340,120),PANEL,PEMBE)
            yazi(f'HAFIZA DİZİSİ  {self.goster:.1f} sn',500,270,17,BEYAZ)
            for j,i in enumerate(self.dizi):
                pygame.draw.circle(ekran,RENKLER[i],(395+j*70,312),17)
                yazi(j+1,395+j*70,312,15,(15,20,35))
                yazi(RENK_ADLARI[i],395+j*70,345,15,BEYAZ)
        if self.mesaj_sure>0:
            kutu((260,535,480,35),PANEL,renk)
            yazi(self.mesaj,500,552,17,BEYAZ)

    def ekran_ciz(self):
        if self.durum in ('oyun','duraklat'):
            self.oyun_ciz()
            if self.durum == 'duraklat':
                katman = pygame.Surface((W,H),pygame.SRCALPHA)
                katman.fill((4,8,20,210))
                ekran.blit(katman,(0,0))
                kutu((245,210,510,230),PANEL,TURKUAZ)
                yazi('DURAKLATILDI',500,265,36,TURKUAZ)
                yazi('P / ENTER: Devam et',500,330,22)
                yazi('ESC: Ana menüye dön',500,380,19,SOLUK)
            return
        arka_plan(self.bolum,self.t)
        kutu((100,75,800,500),(12,20,39),BOLUMLER[self.bolum][2],20)
        if self.durum == 'menu':
            yazi('2186  /  BİLİM KURGU MACERASI',500,111,17,SOLUK)
            yazi('N O V A',500,174,64,TURKUAZ)
            yazi('KAYIP BİLİNCİN PEŞİNDE',500,230,30,MOR)
            isik(500,326,TURKUAZ,86)
            robot_ciz(500,326,self.t,TURKUAZ,1.6)
            yazi('Bir robot. Beş görev. İki farklı gelecek.',500,413,25)
            kutu((310,456,380,54),(26,55,71),TURKUAZ)
            yazi('ENTER  /  MACERAYA BAŞLA',500,483,22,TURKUAZ)
            yazi('WASD / Yön tuşları: Hareket   •   ESC: Çıkış',500,544,17,SOLUK)
        elif self.durum == 'giris':
            ad,etiket,renk,hikaye,gorev,kontrol = BOLUMLER[self.bolum]
            yazi(etiket,500,126,19,renk)
            yazi(ad,500,190,36,renk)
            robot_ciz(500,272,self.t,renk,1.1)
            yazi(hikaye,500,344,22)
            yazi(gorev,500,385,19)
            yazi(kontrol,500,426,17,renk)
            kutu((320,475,360,50),(27,42,64),renk)
            yazi('ENTER  /  GÖREVE BAŞLA',500,500,22,renk)
        elif self.durum == 'gecis':
            yazi('GÖREV TAMAMLANDI',500,170,46,TURKUAZ)
            yazi(f'{self.bolum+1}/5 sahne tamamlandı',500,245,25)
            yazi('+150 bölüm bonusu',500,292,25,SARI)
            yazi(f'Toplam puan: {self.puan}',500,340,25)
            yazi('Sonraki durak: '+BOLUMLER[self.bolum+1][0],500,405,22,MOR)
            yazi('ENTER: Devam et  •  Bir enerji hakkı yenilenir',500,495,19,SOLUK)
        elif self.durum == 'karar':
            yazi('SON KARAR',500,150,46,TURKUAZ)
            yazi('NOVA artık enerji ağını kontrol edebiliyor.',500,222,22)
            yazi('Şehrin geleceğini nasıl şekillendireceksin?',500,265,22)
            kutu((195,315,610,72),(20,52,58),TURKUAZ)
            yazi('1  /  Enerjiyi bütün şehirle paylaş',500,351,25,TURKUAZ)
            kutu((195,405,610,72),(46,29,72),MOR)
            yazi('2  /  Enerjiyi araştırma merkezine aktar',500,441,25,MOR)
            yazi('Klavyeden 1 veya 2 tuşuna bas.',500,526,17,SOLUK)
        else:
            baslik,metin1,metin2,renk = {
                'final1': ('YENİ BİR UMUT','Şehrin ışıkları yeniden yandı.',
                           'NOVA enerjiyi herkesle paylaştı.',TURKUAZ),
                'final2': ('YENİ BİR GELECEK','Araştırma merkezi yeniden çalışıyor.',
                           'NOVA yeni teknolojilere kapı açtı.',MOR),
                'kayip': ('ENERJİ TÜKENDİ','NOVA’nın görevi henüz bitmedi.',
                          'Yeniden deneyerek farklı bir yol bulabilirsin.',PEMBE)
            }[self.durum]
            yazi(baslik,500,153,46,renk)
            robot_ciz(500,238,self.t,renk,1.2)
            yazi(metin1,500,310,22)
            yazi(metin2,500,345,22)
            yazi(f'PUAN: {self.puan}    SÜRE: {int(self.sure)//60:02d}:{int(self.sure)%60:02d}',500,402,25,SARI)
            yazi(f'Bu oturumun en iyi puanı: {self.en_iyi}',500,441,19,SOLUK)
            if self.durum != 'kayip':
                yazi('5/5 SAHNE TAMAMLANDI',500,476,19,YESIL)
            yazi('R: Yeniden oyna   •   ESC: Ana menü',500,522,22,renk)


def main():
    oyun = Oyun()
    calisiyor = True
    while calisiyor:
        dt = min(saat.tick(60)/1000,0.04)
        for olay in pygame.event.get():
            if olay.type == pygame.QUIT:
                calisiyor = False
            elif olay.type == pygame.KEYDOWN:
                if not oyun.tus(olay.key): calisiyor = False
        if not calisiyor: break
        oyun.guncelle(dt)
        oyun.ekran_ciz()
        pygame.display.flip()
    pygame.quit()


if __name__ == '__main__':
    main()
