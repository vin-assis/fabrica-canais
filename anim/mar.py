"""Vídeo 14: por que o mar é salgado.

python mar.py <pasta> <saida.mp4> [inicio] [fim]
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
import cresci_ep as C  # noqa: E402
import trevo as T  # noqa: E402
import semaforo as S  # noqa: E402
import janela as J  # noqa: E402

W, H, FPS, SR = C.W, C.H, C.FPS, C.SR
AMARELO = T.AMARELO
VERM = (235, 60, 50)
MAR, MAR2 = (40, 120, 190), (25, 85, 150)
ROCHA = (130, 115, 100)
placa, ano, seta = S.placa, S.ano, J.seta
CEU = J.CEU


def ondas(d, y0, t, cor=MAR, amp=14):
    pts = [(x, y0 + amp * math.sin(x / 70 + t * 2)) for x in range(0, W + 20, 20)]
    d.polygon(pts + [(W, H), (0, H)], fill=cor)


def chuva(d, t, x0=0, x1=W, y0=150, y1=700, n=70):
    for k in range(n):
        x = x0 + (k * 137) % (x1 - x0)
        y = y0 + (k * 53 + t * 900) % (y1 - y0)
        d.line((x, y, x - 8, y + 30), fill=(170, 200, 240), width=4)


def nuvem(d, cx, cy, s=1.0, cor=(235, 238, 245)):
    for dx, dy, r in ((0, 0, 80), (80, -30, 100), (170, 0, 80), (85, 25, 90)):
        d.ellipse((cx + (dx - r) * s, cy + (dy - r) * s, cx + (dx + r) * s, cy + (dy + r) * s), fill=cor)


def bolinhas(d, x0, y0, x1, y1, n, t, cores, vel=(0, 0), r=10, semente=1):
    rng = np.random.default_rng(semente)
    px = rng.uniform(x0, x1, n)
    py = rng.uniform(y0, y1, n)
    for i in range(n):
        x = x0 + (px[i] - x0 + vel[0] * t) % (x1 - x0)
        y = y0 + (py[i] - y0 + vel[1] * t) % (y1 - y0)
        d.ellipse((x - r, y - r, x + r, y + r), fill=cores[i % len(cores)])


class Video(J.Video):
    def c_gancho(self, t, tl):
        a1 = self.lt(1, t)
        base = CEU.copy()
        d = ImageDraw.Draw(base)
        nuvem(d, 260, 200, 1.0)
        chuva(d, t, 120, 700, 260, 760, 30)
        # rio descendo até o mar
        d.polygon([(0, 760), (900, 700), (1300, 820), (W, 820), (W, H), (0, H)], fill=(90, 150, 80))
        d.polygon([(200, 760), (330, 760), (1350, 840), (1200, 860)], fill=(110, 170, 220))
        ondas(d, 820, t, MAR)
        J.nuvens(base, t, 30, -60, 0.6)
        if tl > 2.5 and a1 < 0:
            C.texto_c(base, "DOCE", 420, 560, 70, (60, 130, 220))
            C.texto_c(base, "SALGADO", 1600, 880, 80, C.BRANCO)
            C.texto_c(base, "?", W / 2, 300, 200, AMARELO)
        if a1 > 0:
            placa(base, "A RESPOSTA ESTÁ NAS PEDRAS", W / 2, 60, 52)
        return base

    def c_titulo(self, t, tl):
        base = Image.new("RGBA", (W, H), C.PRETO + (255,))
        k = max(0.05, C.back_out(tl / 0.6))
        C.texto_c(base, "Por que o", W / 2, 330, int(76 * k), C.BRANCO)
        C.texto_c(base, "MAR É SALGADO?", W / 2, 470, int(140 * k), AMARELO)
        return base

    def c_chuva(self, t, tl):
        a3 = self.lt(3, t)
        base = J.ceu((120, 140, 170), (190, 205, 220))
        d = ImageDraw.Draw(base)
        nuvem(d, 500, 180, 1.4, (200, 205, 215))
        nuvem(d, 1200, 160, 1.6, (200, 205, 215))
        chuva(d, t, 200, 1700, 250, 760, 80)
        d.polygon([(0, 760), (500, 620), (900, 700), (1400, 600), (W, 720), (W, H), (0, H)], fill=ROCHA)
        if a3 < 0:
            placa(base, "CHUVA + GÁS CARBÔNICO = LEVEMENTE ÁCIDA", W / 2, 60, 46)
        else:
            k = C.clamp(a3 / 4.0)
            bolinhas(d, 200, 760, 1700, 1000, int(40 * k) + 1, t, [(250, 250, 250), (240, 200, 80), (200, 120, 220)],
                     (0, -10), 9, 3)
            placa(base, "DISSOLVE MINERAIS DAS PEDRAS", W / 2, 60, 50)
            for i, (txt, cor) in enumerate((("sódio", (250, 250, 250)), ("cálcio", (240, 200, 80)),
                                            ("potássio", (200, 120, 220)))):
                if a3 > 3 + i * 0.8:
                    C.texto_c(base, txt, 520 + i * 440, 880, 56, cor)
        return base

    def c_rio(self, t, tl):
        base = J.ceu((140, 190, 235), (210, 235, 250))
        d = ImageDraw.Draw(base)
        d.rectangle((0, 520, W, H), fill=(90, 150, 80))
        pts = [(x, 640 + 90 * math.sin(x / 260)) for x in range(-20, W + 40, 40)]
        d.line(pts, fill=(110, 170, 220), width=150, joint="curve")
        for k in range(24):
            x = (k * 83 + t * 160) % (W + 100) - 50
            y = 640 + 90 * math.sin(x / 260) + ((k * 37) % 80 - 40)
            cor = [(250, 250, 250), (240, 200, 80), (200, 120, 220)][k % 3]
            d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=cor)
        seta(d, 1500, 400, 1800, 400, AMARELO, 12)
        C.texto_c(base, "MAR", 1650, 330, 64, MAR2)
        if tl > 4:
            placa(base, "TÃO POUCO QUE NEM DÁ GOSTO", W / 2, 60, 50)
        return base

    def c_evapora(self, t, tl):
        a6 = self.lt(6, t)
        base = J.ceu((120, 180, 240), (200, 230, 255))
        d = ImageDraw.Draw(base)
        d.ellipse((1550, 80, 1750, 280), fill=(255, 210, 60))
        ondas(d, 620, t, MAR)
        nuvem(d, 700, 200, 1.0)
        # gotinhas subindo (água) e sal ficando
        for k in range(18):
            x = 300 + k * 80
            y = 600 - ((t * 120 + k * 50) % 380)
            d.ellipse((x - 9, y - 12, x + 9, y + 12), fill=(150, 200, 255))
        if a6 < 0:
            bolinhas(d, 0, 680, W, 1000, 30, t, [(250, 250, 250)], (20, 0), 9, 4)
            placa(base, "A ÁGUA SOBE. O SAL FICA.", W / 2, 60, 56)
        else:
            n = int(30 + 90 * C.clamp(a6 / 6.0))
            bolinhas(d, 0, 680, W, 1000, n, t, [(250, 250, 250)], (20, 0), 9, 4)
            placa(base, "MILHÕES DE ANOS", W / 2, 60, 56)
        return base

    def c_fundo(self, t, tl):
        base = Image.new("RGBA", (W, H), (15, 40, 80, 255))
        d = ImageDraw.Draw(base)
        d.polygon([(0, 900), (700, 860), (900, 700), (1000, 700), (1200, 860), (W, 900), (W, H), (0, H)],
                  fill=(60, 50, 50))
        for k in range(14):
            y = 690 - ((t * 140 + k * 45) % 600)
            x = 950 + 40 * math.sin(k * 1.3 + t)
            r = 10 + (k % 3) * 6
            d.ellipse((x - r, y - r, x + r, y + r), fill=(180, 190, 200) if k % 2 else (120, 220, 140))
        d.ellipse((920, 670, 980, 720), fill=(255, 120, 40))
        placa(base, "FONTES QUENTES NO FUNDO DO MAR", W / 2, 60, 50)
        if tl > 5:
            C.texto_c(base, "cloro", 1300, 400, 70, (120, 220, 140))
            C.texto_c(base, "+ sódio = sal de cozinha", 1300, 490, 50, C.BRANCO)
        return base

    def c_quanto(self, t, tl):
        a = tl
        base = Image.new("RGBA", (W, H), (245, 240, 228, 255))
        d = ImageDraw.Draw(base)
        if a < 6.5:
            d.rounded_rectangle((520, 260, 820, 860), 40, fill=(190, 225, 250), outline=(120, 150, 180), width=8)
            C.texto_c(base, "1 litro", 670, 890, 56, (40, 60, 90))
            k = C.clamp((a - 1.0) / 2.0)
            d.polygon([(1150, 860), (1550, 860), (1350, 860 - 300 * k)], fill=(250, 250, 250), outline=(200, 200, 200))
            C.texto_c(base, "35 g de sal", 1350, 890, 64, (40, 60, 90))
        else:
            d.rectangle((0, 0, W, H), fill=(140, 190, 235))
            k = C.clamp((a - 6.5) / 2.5)
            d.rectangle((0, 820 - 420 * k, W, 820), fill=(250, 250, 250))
            d.rectangle((0, 820, W, H), fill=(90, 150, 80))
            for i in range(6):
                x = 200 + i * 300
                d.rectangle((x, 820 - 380, x + 120, 820), fill=(90, 100, 120))
                for j in range(9):
                    d.rectangle((x + 15, 820 - 360 + j * 40, x + 105, 820 - 340 + j * 40), fill=(200, 220, 240))
            placa(base, "SAL DA ALTURA DE UM PRÉDIO", W / 2, 60, 52)
        return base

    def c_morto(self, t, tl):
        base = J.ceu((230, 190, 140), (250, 230, 200))
        d = ImageDraw.Draw(base)
        d.rectangle((0, 520, W, H), fill=(210, 170, 120))
        d.ellipse((260, 560, 1660, 1000), fill=(90, 170, 190))
        # pessoa boiando
        y = 760 + 8 * math.sin(t * 2)
        d.rounded_rectangle((760, y - 30, 1160, y + 30), 30, fill=(230, 170, 130))
        d.ellipse((1150, y - 50, 1230, y + 30), fill=(230, 170, 130))
        d.rectangle((900, y - 34, 1000, y + 34), fill=(240, 90, 90))
        placa(base, "MAR MORTO: SÓ ENTRA ÁGUA E EVAPORA", W / 2, 60, 48)
        if tl > 5:
            placa(base, "BOIA SEM ESFORÇO", W / 2, 400, 56, C.BRANCO)
        return base

    def c_final(self, t, tl):
        base = J.ceu((250, 150, 100), (255, 210, 160))
        d = ImageDraw.Draw(base)
        d.ellipse((W / 2 - 120, 400, W / 2 + 120, 640), fill=(255, 220, 120))
        ondas(d, 560, t, (60, 110, 170))
        return base

    def cta(self, base, tl, texto):
        lay = Image.new("RGBA", (W, H), (0, 0, 0, int(170 * C.clamp(tl / 0.4))))
        base.alpha_composite(lay)
        C.texto_c(base, "Que coisa da natureza", W / 2, 470, 80, C.BRANCO, alpha=C.clamp(tl / 0.4))
        C.texto_c(base, "você quer ver explicada?", W / 2, 580, 90, AMARELO, alpha=C.clamp(tl / 0.4))
        C.texto_c(base, "Conta nos comentários", W / 2, 700, 50, C.BRANCO, extra=False,
                  alpha=C.clamp((tl - 0.3) / 0.4))


HOLD = {"gancho": 0.4, "titulo": 2.6, "chuva": 0.5, "rio": 0.5, "evapora": 0.5, "fundo": 0.5, "quanto": 0.5,
        "morto": 0.5, "final": 0.8}
NOME = "curiosidade_mar"
EXIBE = [("trinta e cinco gramas", "35 gramas")]


def main():
    J.main_generico(sys.modules[__name__])


if __name__ == "__main__":
    main()
