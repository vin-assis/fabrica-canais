"""Vídeo 17: por que o pneu é preto (negro de fumo).

python pneu.py <pasta> <saida.mp4> [inicio] [fim]
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).parent))
import cresci_ep as C  # noqa: E402
import trevo as T  # noqa: E402
import semaforo as S  # noqa: E402
import janela as J  # noqa: E402

W, H, FPS, SR = C.W, C.H, C.FPS, C.SR
AMARELO = T.AMARELO
VERM = (235, 60, 50)
FUNDO = (245, 240, 228)
placa, ano, seta = S.placa, S.ano, J.seta


def pneu(base, cx, cy, r, cor=(35, 35, 38), rot=0.0, faixa=False, gasto=0.0, rachado=0.0):
    d = ImageDraw.Draw(base)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=cor)
    clara = tuple(min(255, c + 30) for c in cor)
    for k in range(24):
        a = rot + k * math.pi / 12
        x1, y1 = cx + r * math.cos(a), cy + r * math.sin(a)
        x2, y2 = cx + (r - 26 * (1 - gasto)) * math.cos(a + 0.06), cy + (r - 26 * (1 - gasto)) * math.sin(a + 0.06)
        d.line((x1, y1, x2, y2), fill=clara, width=10)
    if faixa:
        d.ellipse((cx - r * 0.78, cy - r * 0.78, cx + r * 0.78, cy + r * 0.78), fill=(250, 250, 245))
        d.ellipse((cx - r * 0.66, cy - r * 0.66, cx + r * 0.66, cy + r * 0.66), fill=cor)
    d.ellipse((cx - r * 0.55, cy - r * 0.55, cx + r * 0.55, cy + r * 0.55), fill=(185, 190, 198))
    for k in range(5):
        a = rot + k * 2 * math.pi / 5
        d.ellipse((cx + r * 0.3 * math.cos(a) - 14, cy + r * 0.3 * math.sin(a) - 14,
                   cx + r * 0.3 * math.cos(a) + 14, cy + r * 0.3 * math.sin(a) + 14), fill=(120, 125, 132))
    if rachado > 0:
        for k in range(int(8 * rachado)):
            a = k * 0.8
            x, y = cx + r * 0.85 * math.cos(a), cy + r * 0.85 * math.sin(a)
            d.line((x, y, x + 30 * math.cos(a + 1.3), y + 30 * math.sin(a + 1.3)), fill=(120, 100, 80), width=5)


def seringueira(base, x, by, t, corte=1.0):
    d = ImageDraw.Draw(base)
    d.rectangle((x - 70, by - 700, x + 70, by), fill=(120, 90, 60))
    for k in range(6):
        d.ellipse((x - 320 + k * 60, by - 980 + (k % 2) * 60, x - 20 + k * 60, by - 700 + (k % 2) * 60),
                  fill=(60, 140 + k * 8, 70))
    if corte > 0:
        for k in range(4):
            y = by - 420 + k * 40
            d.line((x - 70, y, x + 50, y + 30), fill=(90, 60, 40), width=8)
        d.polygon([(x + 70, by - 260), (x + 210, by - 260), (x + 190, by - 160), (x + 90, by - 160)],
                  fill=(150, 150, 160))
        nivel = 20 + 60 * ((t * 0.3) % 1)
        d.rectangle((x + 95, by - 160 - nivel * 0.9, x + 185, by - 165), fill=(250, 250, 245))
        y = by - 290 + ((t * 120) % 60)
        d.ellipse((x + 52, y - 10, x + 72, y + 14), fill=(250, 250, 245))


def fuligem(base, cx, cy, t, n=180, r=320):
    d = ImageDraw.Draw(base)
    rng = np.random.default_rng(4)
    for i in range(n):
        a = rng.uniform(0, 2 * math.pi)
        rr = r * math.sqrt(rng.uniform(0, 1))
        x = cx + rr * math.cos(a) + 6 * math.sin(t * 2 + i)
        y = cy + rr * math.sin(a) + 6 * math.cos(t * 2 + i)
        s = rng.uniform(4, 10)
        d.ellipse((x - s, y - s, x + s, y + s), fill=(25, 25, 28))


def cadeias(base, cx, cy, t, k_negro=0.0, larg=900, alt=520):
    """Cadeias de borracha (linhas onduladas) e grãos de negro de fumo prendendo as linhas."""
    d = ImageDraw.Draw(base)
    d.rounded_rectangle((cx - larg / 2, cy - alt / 2, cx + larg / 2, cy + alt / 2), 30, fill=(250, 246, 236),
                        outline=(200, 195, 185), width=6)
    for j in range(9):
        y0 = cy - alt / 2 + 40 + j * (alt - 80) / 8
        pts = [(cx - larg / 2 + 30 + i * (larg - 60) / 40,
                y0 + 18 * math.sin(i * 0.7 + j + (1 - k_negro) * math.sin(t * 3 + j) * 2)) for i in range(41)]
        d.line(pts, fill=(200, 150, 90), width=6)
    if k_negro > 0:
        rng = np.random.default_rng(8)
        for i in range(int(60 * k_negro)):
            x = rng.uniform(cx - larg / 2 + 40, cx + larg / 2 - 40)
            y = rng.uniform(cy - alt / 2 + 40, cy + alt / 2 - 40)
            d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=(25, 25, 28))


class Video(J.Video):
    def c_gancho(self, t, tl):
        a1 = self.lt(1, t)
        base = Image.new("RGBA", (W, H), FUNDO + (255,))
        d = ImageDraw.Draw(base)
        if a1 < 0:
            pneu(base, W / 2 - 330, 560, 300, rot=tl * 2)
            if tl > 3.5:
                d.rounded_rectangle((W / 2 + 160, 330, W / 2 + 620, 790), 60, fill=(248, 244, 225),
                                    outline=(200, 195, 170), width=6)
                C.texto_c(base, "borracha natural", W / 2 + 390, 860, 50, (90, 80, 60))
                C.texto_c(base, "?", W / 2 + 390, 520, 200, (200, 150, 60))
        else:
            pneu(base, W / 2, 560, 320, cor=(235, 232, 220), rot=tl * 2)
            placa(base, "OS PRIMEIROS ERAM CLAROS", W / 2, 60, 56)
        return base

    def c_titulo(self, t, tl):
        base = Image.new("RGBA", (W, H), C.PRETO + (255,))
        k = max(0.05, C.back_out(tl / 0.6))
        C.texto_c(base, "Por que o", W / 2, 330, int(76 * k), C.BRANCO)
        C.texto_c(base, "PNEU É PRETO?", W / 2, 470, int(140 * k), AMARELO)
        return base

    def c_seringueira(self, t, tl):
        a3 = self.lt(3, t)
        if a3 < 0:
            base = J.ceu((140, 200, 150), (220, 240, 210))
            seringueira(base, 700, 1000, t)
            placa(base, "LÁTEX DA SERINGUEIRA", 1300, 60, 52)
            if tl > 5:
                d = ImageDraw.Draw(base)
                d.rounded_rectangle((1150, 520, 1550, 820), 50, fill=(248, 244, 225), outline=(200, 195, 170),
                                    width=6)
                C.texto_c(base, "seca: massa clara", 1350, 880, 48, (60, 70, 60))
            return base
        base = Image.new("RGBA", (W, H), FUNDO + (255,))
        k = C.clamp(a3 / 4.0)
        pneu(base, W / 2, 560, 300, cor=(235, 232, 220), rot=t, gasto=k, rachado=C.clamp((a3 - 3) / 2))
        placa(base, "MOLE: GASTA, ESQUENTA E RACHA", W / 2, 60, 52, VERM)
        return base

    def c_antigos(self, t, tl):
        base = J.ceu((170, 200, 230), (230, 235, 240))
        d = ImageDraw.Draw(base)
        d.rectangle((0, 820, W, H), fill=(170, 150, 120))
        x = -400 + (tl * 220) % (W + 800)
        d.rounded_rectangle((x - 300, 500, x + 260, 700), 30, fill=(40, 40, 46))
        d.rectangle((x - 150, 380, x + 120, 520), fill=(40, 40, 46))
        for dx in (-200, 160):
            pneu(base, x + dx, 760, 90, cor=(235, 232, 220), rot=-tl * 4)
        ano(base, "ANOS 1900")
        placa(base, "PÓ BRANCO NA BORRACHA", 520, 60, 50)
        if tl > 6:
            placa(base, "DURAVAM POUCO", W / 2, 260, 56, VERM)
        return base

    def c_negro(self, t, tl):
        base = Image.new("RGBA", (W, H), (30, 30, 36, 255))
        d = ImageDraw.Draw(base)
        if tl < 6:
            # chama com pouco ar soltando fuligem
            d.rectangle((W / 2 - 200, 760, W / 2 + 200, 900), fill=(110, 110, 118))
            for k in range(6):
                h = 140 + 40 * math.sin(t * 9 + k)
                d.polygon([(W / 2 - 150 + k * 60, 760), (W / 2 - 120 + k * 60, 760), (W / 2 - 135 + k * 60, 760 - h)],
                          fill=(255, 150, 40))
            for k in range(40):
                y = 600 - ((t * 140 + k * 25) % 500)
                x = W / 2 + 100 * math.sin(k * 1.7 + t)
                d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=(70, 70, 76))
            placa(base, "QUEIMAR ÓLEO COM POUCO AR", W / 2, 60, 52)
        else:
            base = Image.new("RGBA", (W, H), FUNDO + (255,))
            fuligem(base, W / 2, 520, t, 260, 300)
            placa(base, "NEGRO DE FUMO: QUASE CARBONO PURO", W / 2, 60, 50)
        return base

    def c_reforco(self, t, tl):
        base = Image.new("RGBA", (W, H), FUNDO + (255,))
        cadeias(base, W / 2, 520, t, C.clamp((tl - 1.5) / 3.0))
        if tl > 5:
            placa(base, "COSTURA A BORRACHA POR DENTRO", W / 2, 60, 50)
        return base

    def c_sol(self, t, tl):
        base = J.ceu((110, 170, 235), (200, 230, 255))
        d = ImageDraw.Draw(base)
        d.ellipse((150, 80, 390, 320), fill=(255, 210, 60))
        pneu(base, W / 2 + 300, 600, 300, rot=0.2)
        for k in range(6):
            x0, y0 = 380 + k * 40, 300 + k * 30
            f = ((t * 1.2 + k * 0.15) % 1)
            x, y = x0 + (W / 2 + 120 - x0) * f, y0 + (520 - y0) * f
            d.line((x, y, x + 50, y + 35), fill=(190, 120, 255), width=8)
        placa(base, "ABSORVE O ULTRAVIOLETA", W / 2, 60, 52)
        if tl > 4:
            placa(base, "PROTETOR SOLAR DO PNEU", 560, 700, 46, C.BRANCO)
        return base

    def c_calor(self, t, tl):
        base = Image.new("RGBA", (W, H), FUNDO + (255,))
        pneu(base, W / 2, 540, 330, rot=t * 3)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lay)
        k = 1 - C.clamp((tl - 1) / 4.0)
        dl.ellipse((W / 2 - 330, 210, W / 2 + 330, 870), outline=(255, 90, 30, int(190 * k)), width=60)
        base.alpha_composite(lay.filter(ImageFilter.GaussianBlur(18)))
        d = ImageDraw.Draw(base)
        for j in range(8):
            a = j * math.pi / 4
            seta(d, W / 2 + 360 * math.cos(a), 540 + 360 * math.sin(a), W / 2 + 470 * math.cos(a),
                 540 + 470 * math.sin(a), (255, 140, 60), 8)
        placa(base, "ESQUENTA MENOS, DURA MAIS", W / 2, 60, 52)
        return base

    def c_faixa(self, t, tl):
        base = Image.new("RGBA", (W, H), FUNDO + (255,))
        pneu(base, W / 2, 540, 330, rot=t, faixa=True)
        placa(base, "FAIXA BRANCA: SÓ ENFEITE", W / 2, 60, 52)
        if tl > 3:
            placa(base, "NO CHÃO, CONTINUA PRETO", W / 2, 930 - 70, 46, C.BRANCO)
        return base

    def c_final(self, t, tl):
        base = J.ceu((110, 170, 235), (200, 230, 255))
        d = ImageDraw.Draw(base)
        d.rectangle((0, 800, W, H), fill=(80, 82, 88))
        for x in range(-100, W + 100, 260):
            d.rectangle((x + (tl * 300) % 260, 880, x + 140 + (tl * 300) % 260, 900), fill=(240, 240, 240))
        pneu(base, W / 2, 600, 200, rot=-tl * 6)
        return base

    def cta(self, base, tl, texto):
        lay = Image.new("RGBA", (W, H), (0, 0, 0, int(170 * C.clamp(tl / 0.4))))
        base.alpha_composite(lay)
        C.texto_c(base, "Que coisa do carro", W / 2, 470, 80, C.BRANCO, alpha=C.clamp(tl / 0.4))
        C.texto_c(base, "você quer ver explicada?", W / 2, 580, 90, AMARELO, alpha=C.clamp(tl / 0.4))
        C.texto_c(base, "Conta nos comentários", W / 2, 700, 50, C.BRANCO, extra=False,
                  alpha=C.clamp((tl - 0.3) / 0.4))


HOLD = {"gancho": 0.4, "titulo": 2.6, "seringueira": 0.5, "antigos": 0.5, "negro": 0.5, "reforco": 0.5,
        "sol": 0.5, "calor": 0.5, "faixa": 0.5, "final": 0.8}
NOME = "curiosidade_pneu"
EXIBE = [("século vinte", "século 20")]


def main():
    J.main_generico(sys.modules[__name__])


if __name__ == "__main__":
    main()
