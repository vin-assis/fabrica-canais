"""Vídeo 19: por que o Cristo Redentor leva tanto raio.

python cristo.py <pasta> <saida.mp4> [inicio] [fim]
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
import brs as B  # noqa: E402

W, H, FPS, SR = C.W, C.H, C.FPS, C.SR
AMARELO = T.AMARELO
VERM = (235, 60, 50)
PEDRA = (200, 200, 190)
placa, ano, seta = S.placa, S.ano, J.seta


def tempestade():
    return J.ceu((40, 45, 70), (90, 95, 120))


def nuvem_escura(d, cx, cy, s=1.0):
    for dx, dy, r in ((0, 0, 120), (130, -50, 150), (270, 0, 120), (140, 40, 130), (-120, 20, 100)):
        d.ellipse((cx + (dx - r) * s, cy + (dy - r) * s, cx + (dx + r) * s, cy + (dy + r) * s), fill=(70, 72, 90))


def morro(d, cx, by, s=1.0, cor=(60, 100, 70)):
    d.polygon([(cx - 700 * s, by), (cx - 260 * s, by - 380 * s), (cx - 60 * s, by - 520 * s), (cx + 80 * s, by - 520 * s),
               (cx + 200 * s, by - 420 * s), (cx + 700 * s, by)], fill=cor)


def estatua(d, cx, by, s=1.0, cor=PEDRA):
    """Silhueta simples de uma estátua de braços abertos sobre pedestal."""
    d.rectangle((cx - 40 * s, by - 120 * s, cx + 40 * s, by), fill=cor)
    d.polygon([(cx - 34 * s, by - 120 * s), (cx + 34 * s, by - 120 * s), (cx + 22 * s, by - 330 * s),
               (cx - 22 * s, by - 330 * s)], fill=cor)
    d.rectangle((cx - 170 * s, by - 330 * s, cx + 170 * s, by - 300 * s), fill=cor)
    d.ellipse((cx - 22 * s, by - 380 * s, cx + 22 * s, by - 330 * s), fill=cor)


def raio(d, x0, y0, x1, y1, semente=1, cor=(255, 245, 160), larg=10):
    rng = np.random.default_rng(semente)
    pts = [(x0, y0)]
    n = 9
    for i in range(1, n):
        f = i / n
        pts.append((x0 + (x1 - x0) * f + rng.uniform(-50, 50), y0 + (y1 - y0) * f))
    pts.append((x1, y1))
    d.line(pts, fill=cor, width=larg)


_MAPA = None


class Video(J.Video):
    def c_gancho(self, t, tl):
        base = tempestade()
        d = ImageDraw.Draw(base)
        morro(d, W / 2, H)
        estatua(d, W / 2, H - 520, 0.9)
        nuvem_escura(d, 600, 140, 1.2)
        nuvem_escura(d, 1300, 120, 1.0)
        f = (tl % 2.5)
        if f < 0.25:
            raio(d, 1100, 200, W / 2, H - 860, int(tl / 2.5))
            base.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(120 * (1 - f / 0.25)))))
        if tl > 5:
            C.texto_c(base, "~6 raios por ano", W / 2, 120, 80, AMARELO, stroke=10, stroke_cor=(30, 30, 40))
        return base

    def c_titulo(self, t, tl):
        base = Image.new("RGBA", (W, H), C.PRETO + (255,))
        k = max(0.05, C.back_out(tl / 0.6))
        C.texto_c(base, "Por que o Cristo Redentor", W / 2, 330, int(76 * k), C.BRANCO)
        C.texto_c(base, "LEVA TANTO RAIO?", W / 2, 470, int(140 * k), AMARELO)
        return base

    def c_pais(self, t, tl):
        global _MAPA
        if _MAPA is None:
            _MAPA = B.base_mapa(*B.CAM_BR).convert("RGBA") if hasattr(B, "CAM_BR") else \
                B.base_mapa(16, -54, -15).convert("RGBA")
        base = _MAPA.copy()
        d = ImageDraw.Draw(base)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(lay).rectangle((0, 160, W, 760), fill=(255, 190, 60, 60))
        base.alpha_composite(lay)
        rng = np.random.default_rng(int(t * 6))
        for _ in range(3):
            x, y = rng.uniform(700, 1250), rng.uniform(250, 850)
            raio(d, x, y - 80, x + 10, y + 20, int(t * 10), larg=5)
        placa(base, "UM DOS PAÍSES COM MAIS RAIOS DO MUNDO", W / 2, 60, 48)
        placa(base, "ZONA TROPICAL: CALOR + UMIDADE", W / 2, 880, 46, C.BRANCO)
        return base

    def c_altura(self, t, tl):
        base = tempestade()
        d = ImageDraw.Draw(base)
        d.rectangle((0, 900, W, H), fill=(60, 80, 100))
        for k in range(14):
            x = 60 + k * 130
            h = 80 + (k * 53) % 140
            if 700 < x < 1250:
                continue
            d.rectangle((x, 900 - h, x + 90, 900), fill=(90, 95, 110))
        morro(d, W / 2, 900, 0.8)
        estatua(d, W / 2, 900 - 0.8 * 520, 0.6)
        nuvem_escura(d, W / 2 - 160, 120, 1.0)
        k = C.clamp((tl - 4) / 2)
        if k > 0:
            d.line((W / 2 + 10, 250, W / 2 + 10, 900 - 0.8 * 520 - 230), fill=AMARELO, width=6)
            C.texto_c(base, "caminho mais curto", W / 2 + 280, 380, 48, AMARELO)
        placa(base, "MAIS DE 700 M ACIMA DO MAR", 460, 60, 50)
        return base

    def c_raio(self, t, tl):
        base = tempestade()
        d = ImageDraw.Draw(base)
        morro(d, W / 2, H)
        estatua(d, W / 2, H - 520, 0.9)
        nuvem_escura(d, W / 2 - 160, 120, 1.3)
        for k in range(10):
            C.texto_c(base, "-", W / 2 - 400 + k * 90, 250, 70, (255, 230, 100))
        k1 = C.clamp((tl - 3) / 2.5)
        k2 = C.clamp((tl - 4) / 2.0)
        topo = H - 520 - 0.9 * 380
        if k1 > 0:
            raio(d, W / 2 + 20, 280, W / 2 + 20, 280 + (topo - 280) * 0.6 * k1, 3, larg=6)
        if k2 > 0:
            d.line((W / 2, topo, W / 2, topo - (topo - 280) * 0.4 * k2), fill=(200, 230, 255), width=6)
        if tl > 6.5:
            raio(d, W / 2 + 20, 280, W / 2, topo, 3, larg=14)
            base.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(110 * max(0, 1 - (tl - 6.5) / 0.4)))))
        placa(base, "A FAÍSCA DO CHÃO ENCONTRA A DA NUVEM", W / 2, 960 - 100, 46, C.BRANCO)
        return base

    def c_pararaio(self, t, tl):
        base = tempestade()
        d = ImageDraw.Draw(base)
        morro(d, W / 2, H, 1.0, (60, 80, 70))
        cx, by = W / 2, H - 520
        estatua(d, cx, by, 0.9, (170, 170, 165))
        topo = by - 0.9 * 380
        d.line((cx, topo, cx, topo - 50), fill=AMARELO, width=8)
        cabo = [(cx, topo), (cx + 60, topo + 60), (cx + 60, by), (cx + 120, H)]
        d.line(cabo, fill=AMARELO, width=8)
        f = (tl * 0.8) % 1
        seg = min(2, int(f * 3))
        g = (f * 3) % 1
        p = (cabo[seg][0] + (cabo[seg + 1][0] - cabo[seg][0]) * g, cabo[seg][1] + (cabo[seg + 1][1] - cabo[seg][1]) * g)
        d.ellipse((p[0] - 18, p[1] - 18, p[0] + 18, p[1] + 18), fill=(255, 255, 200))
        placa(base, "PARA-RAIOS: A CORRENTE VAI PRO CHÃO", W / 2, 60, 48)
        return base

    def c_dedo(self, t, tl):
        base = Image.new("RGBA", (W, H), (230, 230, 225, 255))
        d = ImageDraw.Draw(base)
        ano(base, "JAN/2014")
        d.rounded_rectangle((300, 460, 1200, 640), 80, fill=PEDRA)
        for k in range(4):
            y = 400 + k * 70
            ln = 380 if k in (1, 2) else 320
            if k == 1 and tl > 2.5:
                ln = 300
            d.rounded_rectangle((1150, y, 1150 + ln, y + 60), 30, fill=PEDRA)
        for k in range(30):
            x, y = 320 + (k * 97) % 1400, 420 + (k * 53) % 260
            d.rectangle((x, y, x + 28, y + 28), outline=(180, 180, 170), width=2)
        if tl > 2.0:
            C.texto_c(base, "dedo médio", 1700, 360, 52, VERM)
        if tl > 2.5:
            d.ellipse((1400, 420, 1520, 520), outline=VERM, width=8)
        placa(base, "REVESTIDO DE PEDRA-SABÃO", W / 2, 860, 48, C.BRANCO)
        return base

    def c_final(self, t, tl):
        base = J.ceu((250, 150, 100), (255, 210, 160))
        d = ImageDraw.Draw(base)
        morro(d, W / 2, H, 1.0, (70, 90, 70))
        estatua(d, W / 2, H - 520, 0.9, (230, 220, 210))
        return base

    def cta(self, base, tl, texto):
        lay = Image.new("RGBA", (W, H), (0, 0, 0, int(170 * C.clamp(tl / 0.4))))
        base.alpha_composite(lay)
        C.texto_c(base, "Que lugar do Brasil", W / 2, 470, 80, C.BRANCO, alpha=C.clamp(tl / 0.4))
        C.texto_c(base, "você quer ver explicado?", W / 2, 580, 90, AMARELO, alpha=C.clamp(tl / 0.4))
        C.texto_c(base, "Conta nos comentários", W / 2, 700, 50, C.BRANCO, extra=False,
                  alpha=C.clamp((tl - 0.3) / 0.4))


HOLD = {"gancho": 0.4, "titulo": 2.6, "pais": 0.5, "altura": 0.5, "raio": 0.5, "pararaio": 0.5, "dedo": 0.5,
        "final": 0.8}
NOME = "curiosidade_cristo"
EXIBE = [("dois mil e catorze", "2014"), ("setecentos metros", "700 metros")]


def main():
    J.main_generico(sys.modules[__name__])


if __name__ == "__main__":
    main()
