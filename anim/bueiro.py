"""Vídeo 10: por que a tampa de bueiro é redonda.

python bueiro.py <pasta> <saida.mp4> [inicio] [fim]
"""
import json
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
FERRO, FERRO2 = (88, 84, 80), (60, 57, 54)
ASF = (70, 72, 76)
placa, ano, seta = S.placa, S.ano, J.seta


def asfalto():
    rng = np.random.default_rng(5)
    arr = np.full((H, W, 3), ASF, np.int16) + rng.integers(-10, 10, (H, W, 1))
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")


ASFALTO = asfalto()


def tampa_redonda(base, cx, cy, r, rot=0.0):
    d = ImageDraw.Draw(base)
    d.ellipse((cx - r - 16, cy - r - 16, cx + r + 16, cy + r + 16), fill=(110, 108, 104))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=FERRO)
    for k in range(-4, 5):
        for j in range(-4, 5):
            a = math.radians(rot)
            x, y = k * r / 5, j * r / 5
            xr, yr = cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a)
            if math.hypot(xr - cx, yr - cy) < r * 0.82:
                d.rectangle((xr - r * 0.05, yr - r * 0.05, xr + r * 0.05, yr + r * 0.05), fill=FERRO2)
    d.ellipse((cx - r * 0.86, cy - r * 0.86, cx + r * 0.86, cy + r * 0.86), outline=FERRO2, width=6)


def tampa_quadrada(base, cx, cy, l, rot=0.0, cor=FERRO):
    a = math.radians(rot)
    pts = [(cx + l / 2 * (sx * math.cos(a) - sy * math.sin(a)), cy + l / 2 * (sx * math.sin(a) + sy * math.cos(a)))
           for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    d = ImageDraw.Draw(base)
    d.polygon(pts, fill=cor, outline=FERRO2)


def barra(base, cx, cy, comp, ang, cor=FERRO, esp=26):
    """Tampa vista de perfil (de lado), uma barra girando sobre o buraco visto de cima."""
    a = math.radians(ang)
    dx, dy = comp / 2 * math.cos(a), comp / 2 * math.sin(a)
    d = ImageDraw.Draw(base)
    d.line((cx - dx, cy - dy, cx + dx, cy + dy), fill=cor, width=esp)


def reuleaux_pts(cx, cy, larg, rot):
    r = larg
    a0 = math.radians(rot)
    vert = [(cx + r / math.sqrt(3) * math.cos(a0 + k * 2 * math.pi / 3),
             cy + r / math.sqrt(3) * math.sin(a0 + k * 2 * math.pi / 3)) for k in range(3)]
    pts = []
    for k in range(3):
        c = vert[k]
        p1, p2 = vert[(k + 1) % 3], vert[(k + 2) % 3]
        a1 = math.atan2(p1[1] - c[1], p1[0] - c[0])
        a2 = math.atan2(p2[1] - c[1], p2[0] - c[0])
        dl = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi
        for i in range(21):
            a = a1 + dl * i / 20
            pts.append((c[0] + r * math.cos(a), c[1] + r * math.sin(a)))
    return pts


def reuleaux(base, cx, cy, larg, rot, cor=FERRO, topo=None, chao=None):
    """Triângulo de Reuleaux; com topo, encosta na reta de cima; com chao, apoia no chão."""
    pts = reuleaux_pts(cx, cy, larg, rot)
    if topo is not None:
        dy = topo - min(p[1] for p in pts)
        pts = [(x, y + dy) for x, y in pts]
    elif chao is not None:
        dy = chao - max(p[1] for p in pts)
        pts = [(x, y + dy) for x, y in pts]
    ImageDraw.Draw(base).polygon(pts, fill=cor, outline=FERRO2)


def capacete(base, x, y, s=1.0):
    d = ImageDraw.Draw(base)
    d.chord((x - 60 * s, y - 60 * s, x + 60 * s, y + 50 * s), 180, 360, fill=(250, 200, 40))
    d.rectangle((x - 75 * s, y - 8 * s, x + 75 * s, y + 4 * s), fill=(230, 180, 30))
    d.ellipse((x - 45 * s, y, x + 45 * s, y + 90 * s), fill=(200, 145, 110))
    d.rectangle((x - 60 * s, y + 90 * s, x + 60 * s, y + 260 * s), fill=(240, 120, 40))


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
        a1 = self.lt(1, t)
        base = ASFALTO.copy()
        d = ImageDraw.Draw(base)
        for x in range(0, W, 260):
            d.rectangle((x, 520, x + 140, 545), fill=(235, 235, 235))
        if a1 < 0:
            tampa_redonda(base, W / 2, H / 2 + 20, 260, tl * 4)
        else:
            k = C.ease_out(C.clamp(a1 / 0.6))
            tampa_quadrada(base, W / 2, H / 2 + 20, 480 * k + 10)
            if a1 > 1.2:
                C.texto_c(base, "?", W / 2, H / 2, 260, AMARELO)
        return base

    def c_titulo(self, t, tl):
        base = Image.new("RGBA", (W, H), C.PRETO + (255,))
        k = max(0.05, C.back_out(tl / 0.6))
        C.texto_c(base, "Por que a", W / 2, 330, int(76 * k), C.BRANCO)
        C.texto_c(base, "TAMPA DE BUEIRO", W / 2, 460, int(130 * k), AMARELO)
        C.texto_c(base, "é redonda?", W / 2, 600, int(76 * k), C.BRANCO)
        return base

    def c_diagonal(self, t, tl):
        a2, a3 = self.lt(2, t), self.lt(3, t)
        if a3 < 0:
            base = ASFALTO.copy()
            d = ImageDraw.Draw(base)
            cx, cy, l = W / 2, H / 2 + 30, 420
            d.rectangle((cx - l / 2 - 20, cy - l / 2 - 20, cx + l / 2 + 20, cy + l / 2 + 20), fill=(110, 108, 104))
            d.rectangle((cx - l / 2, cy - l / 2, cx + l / 2, cy + l / 2), fill=(15, 15, 18))
            k = C.clamp((a2 - 1.0) / 2.0)
            if a2 > 1.0:
                pts = [(cx - l / 2, cy - l / 2), (cx + l / 2, cy + l / 2)]
                for i in range(12):
                    if i % 2 == 0:
                        p = [pts[0][j] + (pts[1][j] - pts[0][j]) * i / 12 for j in range(2)]
                        q = [pts[0][j] + (pts[1][j] - pts[0][j]) * (i + 1) / 12 for j in range(2)]
                        d.line((p[0], p[1], q[0], q[1]), fill=AMARELO, width=8)
                placa(base, "DIAGONAL: MAIOR QUE O LADO", W / 2, 60, 50)
            # a tampa, vista de lado, gira até cair pela diagonal
            ang = 45 * C.ease_out(C.clamp((a2 - 3.0) / 2.0))
            queda = C.clamp((a2 - 5.5) / 1.2)
            comp = l * (1 - 0.6 * queda)
            if queda < 1:
                barra(base, cx, cy, comp, ang, (120, 116, 110) if queda == 0 else (90, 88, 84), int(26 * (1 - queda)) + 4)
            if queda >= 1:
                C.texto_c(base, "CAIU!", W / 2, 900, 120, VERM)
            return base
        # corte: galeria com um trabalhador lá embaixo
        base = Image.new("RGBA", (W, H), (120, 95, 70, 255))
        d = ImageDraw.Draw(base)
        d.rectangle((0, 0, W, 180), fill=ASF)
        d.rectangle((W / 2 - 190, 0, W / 2 + 190, H), fill=(40, 38, 40))
        capacete(base, W / 2, 680, 1.2)
        y = 180 + 300 * C.clamp((a3 - 0.5) / 2.0)
        barra(base, W / 2, y, 300, 80, FERRO, 30)
        seta(d, W / 2 + 260, 220, W / 2 + 260, 520, VERM, 14)
        placa(base, "DEZENAS DE QUILOS", W / 2, 60, 50, VERM)
        return base

    def c_redonda(self, t, tl):
        base = ASFALTO.copy()
        d = ImageDraw.Draw(base)
        cx, cy, r = W / 2, H / 2 + 30, 230
        d.ellipse((cx - r - 20, cy - r - 20, cx + r + 20, cy + r + 20), fill=(110, 108, 104))
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(15, 15, 18))
        ang = (tl * 40) % 180
        barra(base, cx, cy, 2 * r + 60, ang, (130, 126, 120), 26)
        a = math.radians(ang)
        for s_ in (-1, 1):
            x, y = cx + s_ * (r + 30) * math.cos(a), cy + s_ * (r + 30) * math.sin(a)
            d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=AMARELO)
        placa(base, "MESMA LARGURA EM QUALQUER DIREÇÃO", W / 2, 60, 46)
        if tl > 6:
            placa(base, "SEMPRE MAIOR QUE O BURACO", W / 2, 860, 46, C.BRANCO)
        return base

    def c_rolar(self, t, tl):
        a5 = self.lt(5, t)
        base = ASFALTO.copy()
        d = ImageDraw.Draw(base)
        if a5 < 0:
            cx, cy, r = W / 2, H / 2 + 30, 230
            d.ellipse((cx - r - 20, cy - r - 20, cx + r + 20, cy + r + 20), fill=(110, 108, 104))
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(15, 15, 18))
            fase = (tl % 2.0) / 2.0
            k = C.ease_out(C.clamp(fase / 0.5))
            tampa_redonda(base, cx, cy - 300 * (1 - k), r - 8, (int(tl / 2.0) * 73) % 360)
            placa(base, "ENCAIXA DE QUALQUER JEITO", W / 2, 60, 50)
        else:
            d.rectangle((0, 820, W, H), fill=(95, 95, 100))
            x = -200 + (a5 * 240) % (W + 500)
            r = 150
            d.ellipse((x - r, 820 - 2 * r, x + r, 820), fill=FERRO, outline=FERRO2, width=16)
            a = a5 * 240 / r
            d.line((x, 820 - r, x + r * 0.8 * math.cos(a), 820 - r + r * 0.8 * math.sin(a)), fill=FERRO2, width=14)
            capacete(base, x - 260, 560, 1.0)
            d.line((x - 200, 700, x - 60, 700), fill=(240, 120, 40), width=30)
            placa(base, "PESADA DEMAIS PRA CARREGAR: ROLA", W / 2, 60, 48)
        return base

    def c_tubo(self, t, tl):
        base = Image.new("RGBA", (W, H), (150, 115, 80, 255))
        d = ImageDraw.Draw(base)
        rng = np.random.default_rng(2)
        for _ in range(160):
            x, y = rng.integers(0, W), rng.integers(200, H)
            d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(130, 98, 68))
        d.rectangle((0, 0, W, 200), fill=ASF)
        cx, cy, r = W / 2, 620, 260
        d.ellipse((cx - r - 30, cy - r - 30, cx + r + 30, cy + r + 30), fill=(170, 170, 170))
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(40, 38, 40))
        k = 0.5 + 0.5 * math.sin(tl * 3)
        for j in range(12):
            a = j * math.pi / 6
            seta(d, cx + (r + 200 + 30 * k) * math.cos(a), cy + (r + 200 + 30 * k) * math.sin(a),
                 cx + (r + 50) * math.cos(a), cy + (r + 50) * math.sin(a), AMARELO, 10)
        placa(base, "A TERRA EMPURRA POR IGUAL", W / 2, 60, 50)
        return base

    def c_quadradas(self, t, tl):
        base = ASFALTO.copy()
        d = ImageDraw.Draw(base)
        cx, cy, l = W / 2 - 330, H / 2 + 60, 340
        d.rectangle((cx - l / 2 - 20, cy - l / 2 - 20, cx + l / 2 + 20, cy + l / 2 + 20), fill=(110, 108, 104))
        ab = 50 + 25 * math.sin(tl * 2)
        d.rectangle((cx - l / 2, cy - l / 2, cx + l / 2, cy + l / 2), fill=(15, 15, 18))
        d.polygon([(cx - l / 2, cy - l / 2), (cx + l / 2, cy - l / 2), (cx + l / 2, cy - l / 2 - ab * 3),
                   (cx - l / 2, cy - l / 2 - ab * 3)], fill=FERRO)
        for x in (cx - l / 3, cx + l / 3):
            d.rectangle((x - 22, cy - l / 2 - 14, x + 22, cy - l / 2 + 14), fill=AMARELO)
        C.texto_c(base, "DOBRADIÇA", cx, 880, 56, AMARELO)
        # caixa rasa, em corte
        bx = W / 2 + 420
        d.rectangle((bx - 260, 420, bx + 260, 600), fill=(120, 95, 70))
        d.rectangle((bx - 200, 440, bx + 200, 580), fill=(40, 38, 40))
        d.rectangle((bx - 230, 405, bx + 230, 435), fill=FERRO)
        C.texto_c(base, "CAIXA RASA", bx, 880, 56, AMARELO)
        return base

    def c_reuleaux(self, t, tl):
        a10 = self.lt(10, t)
        base = Image.new("RGBA", (W, H), (245, 240, 228, 255))
        d = ImageDraw.Draw(base)
        larg = 420
        if a10 < 0:
            cx, cy = W / 2, H / 2 + 40
            d.line((300, cy - larg / 2 - 4, W - 300, cy - larg / 2 - 4), fill=(60, 110, 200), width=10)
            d.line((300, cy + larg / 2 + 4, W - 300, cy + larg / 2 + 4), fill=(60, 110, 200), width=10)
            rot = tl * 50
            # centro que mantém a largura entre as duas retas
            reuleaux(base, cx, cy, larg, rot, topo=cy - larg / 2)
            placa(base, "TRIÂNGULO DE REULEAUX", W / 2, 60, 52)
            if tl > 4:
                placa(base, "LARGURA SEMPRE IGUAL", W / 2, 860, 46, (60, 110, 200))
        else:
            d.rectangle((0, 820, W, H), fill=(180, 170, 155))
            x = 300 + a10 * 180
            rot = a10 * 90
            reuleaux(base, x, 600, larg * 0.7, rot, chao=820)
            placa(base, "ROLA AOS TRANCOS", W / 2, 60, 52, VERM)
        return base

    def c_final(self, t, tl):
        base = ASFALTO.copy()
        tampa_redonda(base, W / 2, H / 2 + 20, 280, tl * 4)
        return base

    def cta(self, base, tl, texto):
        lay = Image.new("RGBA", (W, H), (0, 0, 0, int(170 * C.clamp(tl / 0.4))))
        base.alpha_composite(lay)
        C.texto_c(base, "Que coisa da rua", W / 2, 470, 80, C.BRANCO, alpha=C.clamp(tl / 0.4))
        C.texto_c(base, "você quer ver explicada?", W / 2, 580, 90, AMARELO, alpha=C.clamp(tl / 0.4))
        C.texto_c(base, "Conta nos comentários", W / 2, 700, 50, C.BRANCO, extra=False,
                  alpha=C.clamp((tl - 0.3) / 0.4))


HOLD = {"gancho": 0.4, "titulo": 2.6, "diagonal": 0.5, "redonda": 0.5, "rolar": 0.5, "tubo": 0.5, "quadradas": 0.5,
        "reuleaux": 0.5, "final": 0.8}
NOME = "curiosidade_bueiro"
EXIBE = []


def main():
    J.main_generico(sys.modules[__name__])


if __name__ == "__main__":
    main()
