"""Vídeo 9: por que a janela do avião é redonda (o Comet, a pressurização e a fadiga do metal).

python janela.py <pasta> <saida.mp4> [inicio] [fim]
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).parent))
import cresci_ep as C  # noqa: E402
import trevo as T  # noqa: E402
import semaforo as S  # noqa: E402

W, H, FPS, SR = C.W, C.H, C.FPS, C.SR
AMARELO = T.AMARELO
VERM = (235, 60, 50)
AZUL = (70, 150, 240)
FUSE = (236, 238, 242)
FUSE2 = (190, 196, 206)
placa, ano = S.placa, S.ano


def ceu(c1=(90, 160, 235), c2=(200, 230, 255)):
    g = np.linspace(0, 1, H)[:, None, None]
    arr = (np.array(c1)[None, None] * (1 - g) + np.array(c2)[None, None] * g).repeat(W, 1)
    return Image.fromarray(arr.astype(np.uint8)).convert("RGBA")


CEU = ceu()


def nuvens(base, t, vel=60, y0=0, escala=1.0):
    d = ImageDraw.Draw(base)
    for k in range(6):
        x = (k * 410 - t * vel * (1 + k % 3 * 0.3)) % (W + 600) - 300
        y = y0 + 150 + (k * 173) % 600
        s = escala * (0.7 + 0.15 * (k % 3))
        for dx, dy, r in ((0, 0, 70), (70, -30, 90), (150, 0, 70), (75, 20, 80)):
            d.ellipse((x + (dx - r) * s, y + (dy - r) * s, x + (dx + r) * s, y + (dy + r) * s), fill=(255, 255, 255))


def janela_forma(d, cx, cy, w, h, raio, **kw):
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), raio, **kw)


def aviao(base, x, y, s=1.0, janelas="oval", quebra=0.0, cor=FUSE):
    """Avião de lado, nariz à direita; (x, y) = centro da fuselagem."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    L, R = 520 * s, 70 * s
    # cauda
    d.polygon([(x - L, y - R * 0.4), (x - L - 40 * s, y - 230 * s), (x - L + 90 * s, y - 230 * s),
               (x - L + 200 * s, y - R * 0.6)], fill=cor)
    d.rounded_rectangle((x - L, y - R, x + L, y + R), R, fill=cor, outline=FUSE2, width=max(2, int(4 * s)))
    d.ellipse((x + L - 130 * s, y - R, x + L + 60 * s, y + R), fill=cor)
    d.polygon([(x + L - 10 * s, y - 40 * s), (x + L + 40 * s, y - 20 * s), (x + L + 30 * s, y - 5 * s),
               (x + L - 20 * s, y - 10 * s)], fill=(60, 80, 110))
    # asa
    d.polygon([(x - 60 * s, y + 20 * s), (x + 120 * s, y + 20 * s), (x - 120 * s, y + 200 * s),
               (x - 230 * s, y + 200 * s)], fill=FUSE2)
    d.line((x - L + 40 * s, y + 18 * s, x + L - 20 * s, y + 18 * s), fill=(60, 110, 200), width=max(2, int(10 * s)))
    for k in range(14):
        cx = x - L + 170 * s + k * 52 * s
        if janelas == "oval":
            janela_forma(d, cx, y - 22 * s, 22 * s, 32 * s, 10 * s, fill=(70, 100, 140))
        else:
            janela_forma(d, cx, y - 22 * s, 30 * s, 28 * s, 3 * s, fill=(70, 100, 140))
    if quebra > 0:
        # a fuselagem se separa em dois pedaços (sem nada além disso)
        corte = int(x - 40 * s)
        a = lay.crop((0, 0, corte, H))
        b = lay.crop((corte, 0, W, H))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        lay.alpha_composite(a.rotate(-8 * quebra, center=(corte, y)), (int(-30 * quebra), int(40 * quebra)))
        lay.alpha_composite(b.rotate(6 * quebra, center=(0, y)), (corte + int(30 * quebra), int(20 * quebra)))
    base.alpha_composite(lay)


def janelao(base, t, forma="oval", noite=False):
    """Close na janela, vista de dentro da cabine."""
    base.paste((228, 226, 220), (0, 0, W, H))
    d = ImageDraw.Draw(base)
    cx, cy = W / 2, H / 2 - 20
    w, h = (560, 760) if forma == "oval" else (700, 640)
    raio = 220 if forma == "oval" else 18
    janela_forma(d, cx, cy, w + 120, h + 120, raio + 50, fill=(205, 202, 195))
    mascara = Image.new("L", (W, H), 0)
    janela_forma(ImageDraw.Draw(mascara), cx, cy, w, h, raio, fill=255)
    fora = ceu((250, 140, 90), (255, 210, 150)) if noite else CEU.copy()
    nuvens(fora, t, 90, 120, 1.1)
    base.paste(fora, (0, 0), mascara)
    janela_forma(d, cx, cy, w, h, raio, outline=(170, 166, 158), width=14)


def seta(d, x1, y1, x2, y2, cor, larg=10):
    d.line((x1, y1, x2, y2), fill=cor, width=larg)
    a = math.atan2(y2 - y1, x2 - x1)
    p = 26
    d.polygon([(x2, y2), (x2 - p * math.cos(a - 0.45), y2 - p * math.sin(a - 0.45)),
               (x2 - p * math.cos(a + 0.45), y2 - p * math.sin(a + 0.45))], fill=cor)


def clipe(base, cx, cy, ang, quebrado=False, s=1.0):
    """Clipe de papel visto de cima; a ponta direita dobra em 'ang' graus em torno de (cx, cy)."""
    d = ImageDraw.Draw(base)
    cor, lw = (150, 160, 175), int(16 * s)
    esq = [(cx, cy - 60 * s), (cx - 300 * s, cy - 60 * s), (cx - 360 * s, cy), (cx - 300 * s, cy + 60 * s),
           (cx, cy + 60 * s)]
    d.line(esq, fill=cor, width=lw, joint="curve")
    a = math.radians(ang)
    ponta = [(cx, cy + 60 * s), (cx + 240 * s, cy + 60 * s), (cx + 290 * s, cy + 10 * s), (cx + 240 * s, cy - 30 * s),
             (cx + 40 * s, cy - 30 * s)]
    rot = [(cx + (px - cx) * math.cos(a) - (py - cy - 60 * s) * math.sin(a),
            cy + 60 * s + (px - cx) * math.sin(a) + (py - cy - 60 * s) * math.cos(a)) for px, py in ponta]
    if quebrado:
        rot = [(px + 40 * s, py + 30 * s) for px, py in rot]
    d.line(rot, fill=cor, width=lw, joint="curve")
    if quebrado:
        C.texto_c(base, "CRAC!", cx + 80 * s, cy - 200 * s, int(110 * s), VERM)


def fluxo(base, cx, cy, forma, t, calor=1.0):
    """Linhas de força contornando um furo quadrado ou redondo numa chapa."""
    d = ImageDraw.Draw(base)
    d.rounded_rectangle((cx - 400, cy - 330, cx + 400, cy + 330), 20, fill=(200, 206, 214))
    r = 120
    if calor > 0 and forma == "quadrado":
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lay)
        for sx in (-1, 1):
            for sy in (-1, 1):
                x, y = cx + sx * r, cy + sy * r
                dl.ellipse((x - 70, y - 70, x + 70, y + 70), fill=(255, 60, 40, int(200 * calor)))
        base.alpha_composite(lay.filter(ImageFilter.GaussianBlur(22)))
    elif calor > 0:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lay)
        dl.ellipse((cx - r - 40, cy - r - 40, cx + r + 40, cy + r + 40), outline=(255, 190, 60, int(110 * calor)),
                   width=40)
        base.alpha_composite(lay.filter(ImageFilter.GaussianBlur(18)))
    for k in range(-6, 7):
        y0 = cy + k * 48
        pts = []
        for i in range(81):
            x = cx - 380 + i * 9.5
            dx = x - cx
            if forma == "redondo":
                dist = math.hypot(dx, y0 - cy)
                desvio = (r * r * 1.3) / max(dist, r) ** 2 * (y0 - cy) * max(0, 1 - abs(dx) / 360)
            else:
                lim = r + 18
                if abs(y0 - cy) < lim and abs(dx) < lim + 60:
                    alvo = (lim + 6) * (1 if y0 >= cy else -1) + (y0 - cy) * 0.15
                    f = max(0, 1 - max(0, abs(dx) - lim) / 60)
                    desvio = (alvo - (y0 - cy)) * f
                else:
                    desvio = 0
            pts.append((x, y0 + desvio))
        d.line(pts, fill=(60, 110, 200), width=4)
        # pontinho correndo na linha
        j = int((t * 30 + k * 7) % 81)
        px, py = pts[j]
        d.ellipse((px - 7, py - 7, px + 7, py + 7), fill=(30, 70, 160))
    if forma == "quadrado":
        d.rectangle((cx - r, cy - r, cx + r, cy + r), fill=(40, 44, 52))
    else:
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(40, 44, 52))


class Video(T.Video):
    def __init__(self, segs):
        self.segs = segs
        self.cenas = [(s["t0"], s["texto"]) for s in segs if s["p"] == "CENA"]
        self.falas = {}
        k = 0
        for s in segs:
            if s["p"] == "NARRADOR":
                self.falas[k] = s
                k += 1

    def lt(self, k, t):
        return t - self.fala(k)

    def c_gancho(self, t, tl):
        base = Image.new("RGBA", (W, H))
        a1 = self.lt(1, t)
        if a1 < 0 or (a1 % 2.4) < 1.6:
            janelao(base, t, "oval")
            if tl > 2.2:
                placa(base, "NUNCA QUADRADA", W / 2, 60, 56)
        else:
            janelao(base, t, "quadrada")
            d = ImageDraw.Draw(base)
            d.line((W / 2 - 330, 150, W / 2 + 330, 850), fill=VERM, width=26)
            d.line((W / 2 + 330, 150, W / 2 - 330, 850), fill=VERM, width=26)
        return base

    def c_titulo(self, t, tl):
        base = Image.new("RGBA", (W, H), C.PRETO + (255,))
        k = max(0.05, C.back_out(tl / 0.6))
        C.texto_c(base, "Por que a", W / 2, 330, int(76 * k), C.BRANCO)
        C.texto_c(base, "JANELA DO AVIÃO", W / 2, 460, int(130 * k), AMARELO)
        C.texto_c(base, "é redonda?", W / 2, 600, int(76 * k), C.BRANCO)
        return base

    def c_comet(self, t, tl):
        a3, a4 = self.lt(3, t), self.lt(4, t)
        if a4 >= 0:
            base = ceu((150, 160, 175), (205, 210, 215))
            d = ImageDraw.Draw(base)
            d.rectangle((0, 760, W, H), fill=(120, 124, 130))
            aviao(base, W / 2, 660, 1.2, "quadrada", cor=(225, 228, 232))
            k = C.back_out((a4 - 0.6) / 0.35)
            if k > 0:
                lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                C.texto_c(lay, "PROIBIDOS DE VOAR", W / 2, 320, int(110 * k) + 1, VERM)
                base.alpha_composite(lay.rotate(-8, center=(W / 2, 320)))
            ano(base, "1954")
            return base
        base = CEU.copy()
        nuvens(base, t, 120)
        if a3 < 0:
            x = -700 + (tl * 260) % (W + 1500)
            aviao(base, x, 520, 1.0, "quadrada")
            ano(base, "1952")
            placa(base, "DE HAVILLAND COMET", 520, 60, 52)
            if tl > 6.5:
                # zoom nas janelas
                lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                d = ImageDraw.Draw(lay)
                d.ellipse((1260, 620, 1720, 1000), fill=(255, 255, 255, 235), outline=(40, 44, 52, 255), width=8)
                for i in range(3):
                    janela_forma(d, 1340 + i * 120, 810, 90, 84, 10, fill=(70, 100, 140))
                base.alpha_composite(lay)
                placa(base, "QUASE QUADRADAS", 1490, 540, 44)
        else:
            ano(base, "JAN/1954" if a3 < 6.5 else "ABR/1954")
            quebra = C.clamp((a3 % 6.5 - 2.5) / 1.5)
            aviao(base, W / 2, 500, 1.0, "quadrada", quebra=quebra)
            placa(base, "PERTO DE ELBA" if a3 < 6.5 else "PERTO DE NÁPOLES", W / 2, 820, 52, C.BRANCO)
        return base

    def c_pressao(self, t, tl):
        a5, a6, a7 = self.lt(5, t), self.lt(6, t), self.lt(7, t)
        base = ceu((20, 40, 90), (120, 170, 230))
        d = ImageDraw.Draw(base)
        # régua de altitude
        d.rectangle((120, 120, 150, 940), fill=(255, 255, 255))
        if a7 > 0:
            fase = (a7 % 3.0) / 3.0
            alt = math.sin(math.pi * fase)
            ciclos = int(a7 / 3.0) + 1
            placa(base, f"CICLOS: {ciclos * 1000 if a7 > 4 else ciclos}", 1480, 80, 56)
        else:
            alt = C.ease_out(C.clamp(a5 / 4.0))
        y = 920 - 760 * alt
        d.polygon([(165, y), (215, y - 22), (215, y + 22)], fill=AMARELO)
        C.texto_c(base, "11 km", 260, 160, 44, C.BRANCO, extra=False)
        C.texto_c(base, "chão", 260, 925, 44, C.BRANCO, extra=False)
        # corte da fuselagem
        infla = alt if a6 > 0 else 0.0
        cx, cy = W / 2 + 80, H / 2 + 20
        r = 280 + 26 * infla
        d.ellipse((cx - r - 24, cy - r - 24, cx + r + 24, cy + r + 24), fill=FUSE2)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(250, 240, 225))
        d.rectangle((cx - r * 0.8, cy + r * 0.35, cx + r * 0.8, cy + r * 0.42), fill=(120, 110, 100))
        for i in range(4):
            sx = cx - r * 0.6 + i * r * 0.4
            d.rounded_rectangle((sx - 34, cy + r * 0.05, sx + 34, cy + r * 0.35), 10, fill=(70, 110, 190))
        if a6 > 0 and infla > 0.15:
            for j in range(10):
                a = j * math.pi / 5
                x1, y1 = cx + (r - 60) * math.cos(a), cy + (r - 60) * math.sin(a)
                x2, y2 = cx + (r + 70 + 40 * infla) * math.cos(a), cy + (r + 70 + 40 * infla) * math.sin(a)
                seta(d, x1, y1, x2, y2, AMARELO, 8)
            placa(base, "AR BOMBEADO PRA DENTRO", cx, 60 if a7 <= 0 else 960, 46)
        elif a6 <= 0 and alt > 0.6:
            placa(base, "LÁ FORA: AR RAREFEITO", cx, 60, 48, C.BRANCO)
        return base

    def c_clipe(self, t, tl):
        a9 = self.lt(9, t)
        base = Image.new("RGBA", (W, H), (245, 240, 228, 255))
        if a9 < 0:
            n = int(tl / 0.45)
            quebrou = n >= 20
            ang = 0 if quebrou else 35 * math.sin(math.pi * (tl / 0.45))
            clipe(base, W / 2, H / 2, ang, quebrou, 1.6)
            placa(base, f"DOBRAS: {min(n, 20)}", W / 2, 80, 60)
        else:
            d = ImageDraw.Draw(base)
            d.rounded_rectangle((260, 220, W - 260, 860), 30, fill=(200, 206, 214), outline=(150, 156, 166), width=6)
            for k in range(30):
                x = 300 + (k * 97) % (W - 600)
                y = 260 + (k * 53) % 560
                d.ellipse((x - 10, y - 10, x + 10, y + 10), fill=(165, 170, 180))
            comp = 40 + 520 * C.clamp(a9 / 6.5)
            pts = [(W / 2 - comp / 2 + i * comp / 12, H / 2 + 20 * math.sin(i * 1.7)) for i in range(13)]
            d.line(pts, fill=(40, 40, 46), width=6)
            placa(base, f"CICLO {int(1 + a9 * 400)}", W / 2, 80, 56)
            placa(base, "TRINCA", W / 2, 900, 46, VERM)
        return base

    def c_tanque(self, t, tl):
        a11 = self.lt(11, t)
        base = Image.new("RGBA", (W, H), (60, 66, 76, 255))
        d = ImageDraw.Draw(base)
        d.rectangle((120, 230, W - 120, 1000), fill=(60, 130, 190), outline=(200, 205, 215), width=10)
        for k in range(8):
            y = 260 + k * 90 + 10 * math.sin(tl * 2 + k)
            d.line((140, y, W - 140, y + 6), fill=(90, 160, 215), width=3)
        infla = 0.5 + 0.5 * math.sin(tl * 3)
        aviao(base, W / 2 - 40, 640, 1.25 + 0.015 * infla, "quadrada")
        total = 3057
        if a11 < 0:
            n = int(min(2900, tl * 110))
        else:
            n = int(min(total, 2900 + a11 * 60))
        placa(base, f"CICLOS: {n}", W / 2, 70, 64)
        if a11 > 3.0:
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            dl = ImageDraw.Draw(lay)
            dl.ellipse((1240, 120, 1780, 660), fill=(250, 250, 250, 245), outline=(40, 44, 52, 255), width=8)
            janela_forma(dl, 1510, 390, 260, 240, 14, fill=(70, 100, 140))
            k = C.clamp((a11 - 3.6) / 1.5)
            dl.line([(1640, 270), (1640 + 60 * k, 270 - 50 * k), (1640 + 110 * k, 270 - 40 * k)], fill=VERM, width=10)
            base.alpha_composite(lay)
            if a11 > 5.0:
                placa(base, "O CANTO", 1510, 680, 48, VERM)
        return base

    def c_cantos(self, t, tl):
        a12, a13 = self.lt(12, t), self.lt(13, t)
        base = Image.new("RGBA", (W, H), (245, 240, 228, 255))
        if a13 < 0:
            # água contornando a pedra
            d = ImageDraw.Draw(base)
            d.rectangle((0, 200, W, 880), fill=(110, 170, 220))
            for k in range(-5, 6):
                y0 = 540 + k * 60
                pts = []
                for i in range(97):
                    x = i * 20
                    dist = math.hypot(x - W / 2, y0 - 540)
                    desvio = 140 * 140 * 1.2 / max(dist, 140) ** 2 * (y0 - 540) * max(0, 1 - abs(x - W / 2) / 700)
                    pts.append((x, y0 + desvio))
                d.line(pts, fill=(220, 240, 255), width=5)
                j = int((t * 40 + k * 9) % 97)
                d.ellipse((pts[j][0] - 8, pts[j][1] - 8, pts[j][0] + 8, pts[j][1] + 8), fill=(255, 255, 255))
            d.ellipse((W / 2 - 140, 400, W / 2 + 140, 680), fill=(120, 110, 100))
            placa(base, "FORÇA = ÁGUA EM VOLTA DA PEDRA", W / 2, 60, 50)
        else:
            calor = C.clamp((a13 - 2.5) / 1.0)
            fluxo(base, W / 2 - 460, 540, "redondo", t, calor * 0.6)
            fluxo(base, W / 2 + 460, 540, "quadrado", t, calor)
            C.texto_c(base, "REDONDO", W / 2 - 460, 150, 60, (60, 110, 200))
            C.texto_c(base, "CANTO RETO", W / 2 + 460, 150, 60, VERM)
            if a13 > 5.5:
                placa(base, "A TRINCA NASCE AQUI", W / 2 + 460, 930, 46, VERM)
        return base

    def c_hoje(self, t, tl):
        a15 = self.lt(15, t)
        base = CEU.copy()
        nuvens(base, t, 120)
        if a15 < 0:
            aviao(base, W / 2, 520, 1.25, "oval")
            if tl > 1.5:
                lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                d = ImageDraw.Draw(lay)
                d.ellipse((1260, 620, 1720, 1000), fill=(255, 255, 255, 235), outline=(40, 44, 52, 255), width=8)
                for i in range(3):
                    janela_forma(d, 1360 + i * 110, 810, 70, 110, 34, fill=(70, 100, 140))
                base.alpha_composite(lay)
                placa(base, "CANTOS ARREDONDADOS", 1490, 540, 44)
            if tl > 5.0:
                placa(base, "TESTE DE FADIGA ANTES DE VOAR", W / 2, 60, 48)
        else:
            d = ImageDraw.Draw(base)
            cx, cy, r = W / 2, H / 2 + 30, 300
            d.ellipse((cx - r - 24, cy - r - 24, cx + r + 24, cy + r + 24), fill=FUSE2)
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(250, 240, 225))
            for j in range(12):
                a = j * math.pi / 6
                seta(d, cx + (r - 70) * math.cos(a), cy + (r - 70) * math.sin(a),
                     cx + (r + 90) * math.cos(a), cy + (r + 90) * math.sin(a), AMARELO, 8)
            placa(base, "TUBO REDONDO: PRESSÃO IGUAL", W / 2, 60, 50)
        return base

    def c_final(self, t, tl):
        base = Image.new("RGBA", (W, H))
        janelao(base, t, "oval", noite=True)
        return base

    def cta(self, base, tl, texto):
        lay = Image.new("RGBA", (W, H), (0, 0, 0, int(170 * C.clamp(tl / 0.4))))
        base.alpha_composite(lay)
        C.texto_c(base, "Que coisa do avião", W / 2, 470, 80, C.BRANCO, alpha=C.clamp(tl / 0.4))
        C.texto_c(base, "você quer ver explicada?", W / 2, 580, 90, AMARELO, alpha=C.clamp(tl / 0.4))
        C.texto_c(base, "Conta nos comentários", W / 2, 700, 50, C.BRANCO, extra=False,
                  alpha=C.clamp((tl - 0.3) / 0.4))


HOLD = {"gancho": 0.4, "titulo": 2.6, "comet": 0.5, "pressao": 0.5, "clipe": 0.5, "tanque": 0.5, "cantos": 0.5,
        "hoje": 0.5, "final": 0.8}

EXIBE_JANELA = [("mil novecentos e cinquenta e dois", "1952"), ("mil novecentos e cinquenta e quatro", "1954")]


def main_generico(mod):
    """Render comum aos vídeos de curiosidade: mod tem Video, HOLD, NOME e EXIBE."""
    import subprocess
    import wave
    pasta, saida = Path(sys.argv[1]), sys.argv[2]
    ini = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
    fim = float(sys.argv[4]) if len(sys.argv) > 4 else None
    T.HOLD.clear()
    T.HOLD.update(mod.HOLD)
    C.carrega(pasta)
    C.EXIBE[:0] = mod.EXIBE
    nome = mod.NOME
    rot = json.loads((pasta / f"{nome}.json").read_text())
    rel = {r["i"]: r for r in json.loads((pasta / f"{nome}_rel.json").read_text())}
    ouvidas = json.loads((pasta / f"{nome}_palavras.json").read_text())
    voz = C.le_audio(pasta / f"{nome}.mp3")
    segs, dur = T.linha_do_tempo(rot["falas"], rel, voz, ouvidas)
    v = mod.Video(segs)
    fim = min(dur, fim or dur)
    mix = T.mixa(segs, dur, v)
    wav = Path(saida).with_suffix(".wav")
    pcm = (np.clip(mix[int(ini * SR):int(fim * SR)], -1, 1) * 32767).astype(np.int16)
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print(f"duração {dur:.1f} s", flush=True)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", str(wav), "-af", "highpass=f=70,loudnorm=I=-14:TP=-1.5:LRA=11",
                           "-ar", "48000", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", saida],
                          stdin=subprocess.PIPE)
    for k in range(int((fim - ini) * FPS)):
        ff.stdin.write(v.frame(ini + k / FPS).tobytes())
        if k % (FPS * 20) == 0:
            print(f"  {ini + k / FPS:.0f} s", flush=True)
    ff.stdin.close()
    ff.wait()
    Path(saida).with_suffix(".tempos.json").write_text(json.dumps(
        [{"i": s["i"], "p": s["p"], "texto": s["texto"][:40], "t0": round(s["t0"], 2)} for s in segs],
        ensure_ascii=False))


NOME = "curiosidade_janela"
EXIBE = EXIBE_JANELA


def main():
    main_generico(sys.modules[__name__])


if __name__ == "__main__":
    main()
