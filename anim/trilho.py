"""Vídeo 15: por que os trilhos de trem ficam sobre pedras (o lastro).

python trilho.py <pasta> <saida.mp4> [inicio] [fim]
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
BRITA = [(150, 145, 140), (125, 120, 118), (170, 165, 158), (110, 106, 104)]
DORM = (120, 85, 55)
ACO = (95, 100, 110)
TERRA = (150, 110, 75)
placa, ano, seta = S.placa, S.ano, J.seta


def pedras(d, x0, y0, x1, y1, semente=2, r=22, desloc=0.0):
    rng = np.random.default_rng(semente)
    n = int((x1 - x0) * (y1 - y0) / (r * r * 2.2))
    for i in range(n):
        x = rng.uniform(x0, x1) + desloc * math.sin(i)
        y = rng.uniform(y0, y1)
        k = rng.integers(5, 7)
        pts = [(x + r * rng.uniform(0.6, 1.1) * math.cos(a), y + r * rng.uniform(0.6, 1.1) * math.sin(a))
               for a in np.linspace(0, 2 * math.pi, k, endpoint=False) + rng.uniform(0, 1)]
        d.polygon(pts, fill=BRITA[i % 4], outline=(90, 88, 86))


def corte(base, t, peso=0.0, agua=0.0, mostra_rotulos=False):
    """Corte transversal da via: terra, lastro em trapézio, dormente, dois trilhos."""
    d = ImageDraw.Draw(base)
    d.rectangle((0, 820, W, H), fill=TERRA)
    d.polygon([(260, 820), (560, 600), (1360, 600), (1660, 820)], fill=(120, 116, 112))
    pedras(d, 300, 610, 1620, 815, 3)
    d.rectangle((520, 560, 1400, 620), fill=DORM)
    for x in (700, 1220):
        d.rectangle((x - 18, 440, x + 18, 560), fill=ACO)
        d.rectangle((x - 50, 430, x + 50, 460), fill=ACO)
        d.rectangle((x - 60, 545, x + 60, 565), fill=ACO)
    if mostra_rotulos:
        C.texto_c(base, "TRILHO", 1220, 380, 48, (60, 60, 70))
        C.texto_c(base, "DORMENTE", 960, 520, 44, (250, 250, 250))
        C.texto_c(base, "LASTRO", 960, 720, 56, AMARELO)
        C.texto_c(base, "CHÃO", 960, 870, 50, (250, 240, 220))
    if peso > 0:
        # a força vai se abrindo em leque até o chão
        for x in (700, 1220):
            for k in range(-4, 5):
                seta(d, x, 470, x + k * 60 * peso, 470 + 400 * peso, (255, 90 + 15 * abs(k), 40), 6)
    if agua > 0:
        for k in range(26):
            x = 320 + (k * 53) % 1300
            y = 560 + ((t * 220 + k * 40) % 420)
            if y < 820:
                d.ellipse((x - 8, y - 12, x + 8, y + 12), fill=(90, 160, 230))


_FUNDO_VIA = None


def via_cima(base, t, x_trem=None):
    """Via vista de cima, em perspectiva simples."""
    global _FUNDO_VIA
    if _FUNDO_VIA is None:
        _FUNDO_VIA = Image.new("RGBA", (W, H), (110, 150, 90, 255))
        dd = ImageDraw.Draw(_FUNDO_VIA)
        dd.polygon([(760, 0), (1160, 0), (1700, H), (220, H)], fill=(130, 126, 122))
        pedras(dd, 300, 0, 1620, H, 7, 14)
    base.paste(_FUNDO_VIA)
    d = ImageDraw.Draw(base)
    for i in range(14):
        f = ((i + t * 2) % 14) / 14
        y = f * f * H
        w = 260 + 520 * f
        h = 8 + 34 * f
        d.rectangle((W / 2 - w, y, W / 2 + w, y + h), fill=DORM)
    for s_ in (-1, 1):
        d.line((W / 2 + s_ * 90, 0, W / 2 + s_ * 420, H), fill=ACO, width=18)


def trem_lado(base, x, by, s=1.0):
    d = ImageDraw.Draw(base)
    for k in range(3):
        x0 = x - k * 560 * s
        d.rounded_rectangle((x0 - 260 * s, by - 300 * s, x0 + 260 * s, by - 60 * s), 30 * s, fill=(200, 60, 50))
        d.rectangle((x0 - 230 * s, by - 260 * s, x0 + 230 * s, by - 190 * s), fill=(230, 240, 250))
        for dx in (-170, 170):
            d.ellipse((x0 + (dx - 45) * s, by - 100 * s, x0 + (dx + 45) * s, by - 10 * s), fill=(40, 40, 46))


class Video(J.Video):
    def c_gancho(self, t, tl):
        a1 = self.lt(1, t)
        base = Image.new("RGBA", (W, H))
        via_cima(base, t)
        if tl > 3 and a1 < 0:
            placa(base, "SOBRA DE OBRA?", W / 2, 60, 56)
        if a1 > 0:
            placa(base, "4 TRABALHOS", W / 2, 60, 70)
        return base

    def c_titulo(self, t, tl):
        base = Image.new("RGBA", (W, H), C.PRETO + (255,))
        k = max(0.05, C.back_out(tl / 0.6))
        C.texto_c(base, "Por que os trilhos ficam", W / 2, 330, int(76 * k), C.BRANCO)
        C.texto_c(base, "SOBRE PEDRAS?", W / 2, 470, int(140 * k), AMARELO)
        return base

    def c_camadas(self, t, tl):
        base = J.ceu((150, 200, 240), (220, 240, 255))
        corte(base, t, mostra_rotulos=tl > 1.0)
        return base

    def c_peso(self, t, tl):
        a4 = self.lt(4, t)
        base = J.ceu((150, 200, 240), (220, 240, 255))
        if a4 < 0:
            d = ImageDraw.Draw(base)
            d.rectangle((0, 820, W, H), fill=TERRA)
            d.rectangle((0, 700, W, 820), fill=(120, 116, 112))
            d.rectangle((0, 690, W, 712), fill=ACO)
            trem_lado(base, 400 + (tl * 200) % 1600, 700)
            placa(base, "MILHARES DE TONELADAS", W / 2, 60, 56)
            if tl > 4:
                for x in (400 + (tl * 200) % 1600 - 170, 400 + (tl * 200) % 1600 + 170):
                    ImageDraw.Draw(base).ellipse((x - 18, 680, x + 18, 716), outline=VERM, width=6)
        else:
            corte(base, t, peso=C.ease_out(C.clamp(a4 / 4.0)))
            placa(base, "A FORÇA SE ABRE ATÉ O CHÃO AGUENTAR", W / 2, 60, 48)
        return base

    def c_agua(self, t, tl):
        base = J.ceu((110, 130, 160), (180, 195, 215))
        d = ImageDraw.Draw(base)
        for k in range(60):
            x = (k * 137) % W
            y = (k * 53 + t * 900) % 420
            d.line((x, y, x - 8, y + 30), fill=(170, 200, 240), width=4)
        corte(base, t, agua=1.0)
        placa(base, "A CHUVA PASSA ENTRE AS PEDRAS", W / 2, 60, 50)
        return base

    def c_trava(self, t, tl):
        base = Image.new("RGBA", (W, H), (245, 240, 228, 255))
        d = ImageDraw.Draw(base)
        # esquerda: seixo redondo escorrega; direita: brita trava
        for i, (titulo, redondo) in enumerate((("REDONDA: ESCORREGA", True), ("BRITA: TRAVA", False))):
            cx = 500 + i * 920
            d.rectangle((cx - 380, 460, cx + 380, 900), fill=(200, 195, 188))
            rng = np.random.default_rng(9 + i)
            for k in range(60):
                x = cx - 360 + rng.uniform(0, 720)
                y = 600 + rng.uniform(0, 280)
                if redondo:
                    d.ellipse((x - 26, y - 26, x + 26, y + 26), fill=BRITA[k % 4], outline=(90, 88, 86))
                else:
                    pts = [(x + 28 * math.cos(a), y + 24 * math.sin(a))
                           for a in np.linspace(0, 6.28, 5, endpoint=False) + rng.uniform(0, 1)]
                    d.polygon(pts, fill=BRITA[k % 4], outline=(90, 88, 86))
            desl = 80 * math.sin(t * 2) if redondo else 4 * math.sin(t * 2)
            d.rectangle((cx - 300 + desl, 540, cx + 300 + desl, 600), fill=DORM)
            C.texto_c(base, titulo, cx, 380, 56, VERM if redondo else (40, 140, 80))
        return base

    def c_vibra(self, t, tl):
        base = J.ceu((150, 200, 240), (220, 240, 255))
        corte(base, t)
        d = ImageDraw.Draw(base)
        for k in range(5):
            r = 60 + ((t * 200 + k * 60) % 300)
            a = max(0, 255 - int(r * 0.8))
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(lay).arc((960 - r, 600 - r * 0.5, 960 + r, 600 + r * 0.5), 0, 180,
                                    fill=(255, 200, 60, a), width=6)
            base.alpha_composite(lay)
        placa(base, "AMORTECE VIBRAÇÃO E BARULHO", W / 2, 60, 50)
        if tl > 5:
            placa(base, "E O MATO CRESCE MENOS", W / 2, 180, 46, C.BRANCO)
        return base

    def c_ajuste(self, t, tl):
        base = J.ceu((150, 200, 240), (220, 240, 255))
        d = ImageDraw.Draw(base)
        d.rectangle((0, 820, W, H), fill=TERRA)
        pedras(d, 0, 700, W, 815, 11, 18)
        k = C.clamp((tl - 3.0) / 3.0)
        for x in range(0, W, 140):
            dy = (1 - k) * 40 * math.sin(x / 300)
            d.rectangle((x + 10, 670 + dy, x + 110, 700 + dy), fill=DORM)
        pts = [(x, 662 + (1 - k) * 40 * math.sin(x / 300)) for x in range(0, W + 20, 20)]
        d.line(pts, fill=ACO, width=18)
        # a máquina socadora
        mx = W / 2 + 200 * math.sin(tl * 0.5)
        d.rounded_rectangle((mx - 260, 380, mx + 260, 600), 30, fill=(250, 190, 40))
        for dx in (-120, 0, 120):
            y = 600 + 60 * abs(math.sin(t * 8 + dx))
            d.rectangle((mx + dx - 12, 600, mx + dx + 12, y), fill=(60, 60, 66))
        placa(base, "SOCAR PEDRA E NIVELAR DE NOVO", W / 2, 60, 50)
        return base

    def c_laje(self, t, tl):
        base = Image.new("RGBA", (W, H), (60, 62, 70, 255))
        d = ImageDraw.Draw(base)
        d.rectangle((0, 640, W, 820), fill=(170, 170, 175))
        d.rectangle((0, 820, W, H), fill=(90, 90, 96))
        for x in range(60, W, 200):
            d.rectangle((x, 600, x + 80, 640), fill=(140, 140, 146))
        d.rectangle((0, 585, W, 603), fill=ACO)
        placa(base, "LAJE DE CONCRETO: SEM PEDRA", W / 2, 60, 50)
        if tl > 4:
            placa(base, "MAIS CARA PRA CONSTRUIR", W / 2, 180, 48, VERM)
        return base

    def c_final(self, t, tl):
        base = Image.new("RGBA", (W, H))
        via_cima(base, t)
        return base

    def cta(self, base, tl, texto):
        lay = Image.new("RGBA", (W, H), (0, 0, 0, int(170 * C.clamp(tl / 0.4))))
        base.alpha_composite(lay)
        C.texto_c(base, "Que coisa de trem", W / 2, 470, 80, C.BRANCO, alpha=C.clamp(tl / 0.4))
        C.texto_c(base, "você quer ver explicada?", W / 2, 580, 90, AMARELO, alpha=C.clamp(tl / 0.4))
        C.texto_c(base, "Conta nos comentários", W / 2, 700, 50, C.BRANCO, extra=False,
                  alpha=C.clamp((tl - 0.3) / 0.4))


HOLD = {"gancho": 0.4, "titulo": 2.6, "camadas": 0.5, "peso": 0.5, "agua": 0.5, "trava": 0.5, "vibra": 0.5,
        "ajuste": 0.5, "laje": 0.5, "final": 0.8}
NOME = "curiosidade_trilho"
EXIBE = []


def main():
    J.main_generico(sys.modules[__name__])


if __name__ == "__main__":
    main()
