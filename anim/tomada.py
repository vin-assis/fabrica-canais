"""Vídeo 11: por que a tomada brasileira tem três pinos.

python tomada.py <pasta> <saida.mp4> [inicio] [fim]
"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).parent))
import cresci_ep as C  # noqa: E402
import trevo as T  # noqa: E402
import semaforo as S  # noqa: E402
import janela as J  # noqa: E402

W, H, FPS, SR = C.W, C.H, C.FPS, C.SR
AMARELO = T.AMARELO
VERM = (235, 60, 50)
VERDE = (60, 190, 100)
PAREDE = (236, 228, 214)
placa, ano, seta = S.placa, S.ano, J.seta


def hexa(cx, cy, r):
    return [(cx + r * math.cos(math.radians(30 + 60 * k)), cy + r * math.sin(math.radians(30 + 60 * k)))
            for k in range(6)]


def tomada(base, cx, cy, s=1.0, furo=1.0, destaque=None):
    """Tomada NBR 14136 de frente. furo = escala do diâmetro dos furos (1.0 = 10 A, 1.2 = 20 A)."""
    d = ImageDraw.Draw(base)
    d.rounded_rectangle((cx - 260 * s, cy - 260 * s, cx + 260 * s, cy + 260 * s), 50 * s, fill=(250, 250, 250),
                        outline=(200, 200, 205), width=int(6 * s) + 1)
    d.polygon(hexa(cx, cy, 175 * s), fill=(225, 225, 230), outline=(180, 180, 188))
    d.polygon(hexa(cx, cy, 150 * s), fill=(205, 205, 212))
    furos = [(-70, 20), (70, 20), (0, -60)]
    for i, (dx, dy) in enumerate(furos):
        r = 22 * s * furo
        cor = (40, 40, 46)
        if destaque and i in destaque:
            cor = destaque[i]
        d.ellipse((cx + dx * s - r, cy + dy * s - r, cx + dx * s + r, cy + dy * s + r), fill=cor)


def plugue(base, cx, cy, s=1.0, pinos=3, grosso=False, rot=0):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((cx - 140 * s, cy - 120 * s, cx + 140 * s, cy + 120 * s), 40 * s, fill=(245, 245, 248),
                        outline=(190, 190, 196), width=int(5 * s) + 1)
    d.rectangle((cx - 40 * s, cy + 110 * s, cx + 40 * s, cy + 260 * s), fill=(235, 235, 238))
    r = (13 if not grosso else 16) * s
    xs = [(-70, 20), (70, 20), (0, -60)][:pinos]
    for dx, dy in xs:
        d.line((cx + dx * s, cy + dy * s, cx + dx * s, cy + dy * s - 150 * s), fill=(200, 175, 90), width=int(2 * r))
    if rot:
        lay = lay.rotate(rot, center=(cx, cy))
    base.alpha_composite(lay)


def velho(base, tipo, cx, cy, s=1.0):
    """Plugues antigos: 'chato', 'redondo', 'misto'."""
    d = ImageDraw.Draw(base)
    d.rounded_rectangle((cx - 110 * s, cy - 70 * s, cx + 110 * s, cy + 70 * s), 26 * s, fill=(30, 30, 34))
    d.rectangle((cx - 30 * s, cy + 70 * s, cx + 30 * s, cy + 180 * s), fill=(30, 30, 34))
    for i, dx in enumerate((-50, 50)):
        if tipo == "chato" or (tipo == "misto" and i == 0):
            d.rectangle((cx + dx * s - 20 * s, cy - 180 * s, cx + dx * s + 20 * s, cy - 70 * s), fill=(210, 185, 100))
        else:
            d.line((cx + dx * s, cy - 70 * s, cx + dx * s, cy - 170 * s), fill=(200, 175, 90), width=int(14 * s))
            d.ellipse((cx + dx * s - 7 * s, cy - 177 * s, cx + dx * s + 7 * s, cy - 163 * s), fill=(200, 175, 90))


def geladeira(base, cx, by, s=1.0, choque=0.0, terra=False, t=0.0):
    d = ImageDraw.Draw(base)
    d.rounded_rectangle((cx - 170 * s, by - 620 * s, cx + 170 * s, by), 30 * s, fill=(230, 235, 240),
                        outline=(170, 175, 185), width=int(6 * s))
    d.line((cx - 170 * s, by - 400 * s, cx + 170 * s, by - 400 * s), fill=(170, 175, 185), width=int(6 * s))
    for y in (by - 520 * s, by - 300 * s):
        d.rectangle((cx + 120 * s, y, cx + 135 * s, y + 80 * s), fill=(150, 155, 165))
    if choque > 0:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lay)
        dl.rounded_rectangle((cx - 180 * s, by - 630 * s, cx + 180 * s, by + 10 * s), 34 * s,
                             outline=(255, 220, 60, int(200 * choque)), width=int(18 * s))
        base.alpha_composite(lay.filter(ImageFilter.GaussianBlur(6)))
    if terra:
        # caminho da corrente: carcaça -> fio terra -> chão
        pts = [(cx + 170 * s, by - 200 * s), (cx + 330 * s, by - 200 * s), (cx + 330 * s, by + 40 * s)]
        d.line(pts, fill=VERDE, width=int(12 * s))
        k = (t * 1.5) % 1
        seg = int(k * 2)
        f = (k * 2) % 1
        p = (pts[seg][0] + (pts[seg + 1][0] - pts[seg][0]) * f, pts[seg][1] + (pts[seg + 1][1] - pts[seg][1]) * f)
        d.ellipse((p[0] - 16, p[1] - 16, p[0] + 16, p[1] + 16), fill=AMARELO)
        for i in range(3):
            w = (60 - i * 18) * s
            d.line((cx + 330 * s - w, by + 40 * s + i * 18 * s, cx + 330 * s + w, by + 40 * s + i * 18 * s), fill=VERDE,
                   width=int(8 * s))


class Video(J.Video):
    def c_gancho(self, t, tl):
        a1 = self.lt(1, t)
        base = Image.new("RGBA", (W, H), PAREDE + (255,))
        tomada(base, W / 2, H / 2 - 20, 1.3)
        if tl > 4.5 and a1 < 0:
            placa(base, "3 FUROS + BURACO DE 6 LADOS", W / 2, 60, 50)
        if a1 > 0:
            plugue(base, W / 2 + 520, H / 2 + 120, 0.7, 2, rot=-15)
            placa(base, "SÓ PRA VENDER ADAPTADOR?", W / 2, 60, 50, VERM)
        return base

    def c_titulo(self, t, tl):
        base = Image.new("RGBA", (W, H), C.PRETO + (255,))
        k = max(0.05, C.back_out(tl / 0.6))
        C.texto_c(base, "Por que a tomada", W / 2, 330, int(76 * k), C.BRANCO)
        C.texto_c(base, "TEM 3 PINOS?", W / 2, 470, int(150 * k), AMARELO)
        return base

    def c_bagunca(self, t, tl):
        a3 = self.lt(3, t)
        base = Image.new("RGBA", (W, H), PAREDE + (255,))
        ano(base, "ANTES")
        for i, tp in enumerate(("chato", "redondo", "misto")):
            k = C.back_out((tl - 0.6 - i * 1.4) / 0.4)
            if k > 0:
                velho(base, tp, 420 + i * 540, 560, 1.4 * k)
                C.texto_c(base, {"chato": "CHATO", "redondo": "REDONDO", "misto": "CHATO + REDONDO"}[tp], 420 + i * 540,
                          900, 44, (60, 60, 70))
        if a3 > 0:
            lay = Image.new("RGBA", (W, H), (255, 80, 40, int(60 + 40 * math.sin(t * 6))))
            base.alpha_composite(lay)
            placa(base, "FROUXO, ESQUENTANDO, DEDO NO METAL", W / 2, 60, 48, VERM)
        return base

    def c_norma(self, t, tl):
        a5 = self.lt(5, t)
        base = Image.new("RGBA", (W, H), (220, 232, 245, 255))
        d = ImageDraw.Draw(base)
        if a5 < 0:
            ano(base, "1998")
            # globo simples (IEC)
            cx, cy, r = 520, 560, 230
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(90, 160, 230))
            for k in (-1, 0, 1):
                d.arc((cx - r * 0.45 + k * 0, cy - r, cx + r * 0.45, cy + r), 90, 270, fill=(255, 255, 255), width=5)
                d.line((cx - r, cy + k * r * 0.5, cx + r, cy + k * r * 0.5), fill=(255, 255, 255), width=4)
            C.texto_c(base, "IEC", cx, 860, 70, (40, 60, 100))
            seta(d, 800, 560, 1100, 560, AMARELO, 14)
            # documento
            d.rectangle((1180, 300, 1600, 860), fill=(255, 255, 255), outline=(150, 150, 160), width=6)
            C.texto_c(base, "NBR", 1390, 400, 80, (40, 60, 100))
            C.texto_c(base, "14136", 1390, 500, 90, (40, 60, 100))
            for i in range(5):
                d.line((1240, 600 + i * 45, 1540, 600 + i * 45), fill=(200, 200, 210), width=8)
        else:
            ano(base, "2011")
            k = C.back_out((a5 - 0.5) / 0.4)
            tomada(base, W / 2, H / 2, 1.1 * max(0.05, k))
            if a5 > 2:
                placa(base, "OBRIGATÓRIO NAS LOJAS", W / 2, 60, 56)
        return base

    def c_terra(self, t, tl):
        a7 = self.lt(7, t)
        base = Image.new("RGBA", (W, H), PAREDE + (255,))
        if a7 < 0:
            dest = {}
            if tl > 1.0:
                dest = {0: VERM, 1: VERM}
            if tl > 3.0:
                dest[2] = VERDE
            tomada(base, W / 2, H / 2, 1.4, destaque=dest)
            if tl > 1.0:
                C.texto_c(base, "ENERGIA", W / 2 - 300, 760, 60, VERM)
            if tl > 3.0:
                C.texto_c(base, "TERRA", W / 2, 140, 70, VERDE)
        else:
            geladeira(base, W / 2 - 160, 960, 1.2, choque=C.clamp((a7 - 1.0) / 1.0),
                      terra=a7 > 4.0, t=t)
            placa(base, "FIO SOLTO ENCOSTA NA CARCAÇA", W / 2, 60, 48, VERM)
            if a7 > 4.0:
                placa(base, "A CORRENTE VAI PRA TERRA", W / 2 + 420, 300, 46, VERDE)
        return base

    def c_poco(self, t, tl):
        base = Image.new("RGBA", (W, H), PAREDE + (255,))
        d = ImageDraw.Draw(base)
        # corte lateral da parede com a tomada afundada
        d.rectangle((900, 150, 1500, 950), fill=(200, 190, 175))
        d.rectangle((900, 380, 1160, 720), fill=(225, 225, 230))
        d.rectangle((1100, 470, 1160, 490), fill=(200, 175, 90))
        d.rectangle((1100, 610, 1160, 630), fill=(200, 175, 90))
        # plugue entrando
        x = 520 + 300 * C.ease_out(C.clamp(tl / 3.0))
        d.rounded_rectangle((x - 260, 400, x, 700), 30, fill=(245, 245, 248), outline=(190, 190, 196), width=5)
        d.line((x, 480, x + 220, 480), fill=(200, 175, 90), width=24)
        d.line((x, 620, x + 220, 620), fill=(200, 175, 90), width=24)
        if tl > 3.5:
            # dedo tentando: não alcança
            d.rounded_rectangle((420, 760, 880, 860), 50, fill=(210, 160, 125))
            C.texto_c(base, "O DEDO NÃO ALCANÇA", W / 2, 140, 70, VERM)
        else:
            C.texto_c(base, "TOMADA AFUNDADA", W / 2, 140, 70, (60, 60, 70))
        return base

    def c_grossura(self, t, tl):
        a10 = self.lt(10, t)
        base = Image.new("RGBA", (W, H), PAREDE + (255,))
        d = ImageDraw.Draw(base)
        if a10 < 0:
            for i, (mm, amp, r) in enumerate((("4 mm", "10 A", 40), ("4,8 mm", "20 A", 48))):
                cx = 620 + i * 680
                d.rectangle((cx - r, 240, cx + r, 640), fill=(200, 175, 90))
                d.ellipse((cx - r, 210, cx + r, 270), fill=(220, 195, 110))
                C.texto_c(base, mm, cx, 720, 80, (40, 40, 46))
                C.texto_c(base, "até " + amp, cx, 820, 60, (90, 90, 100))
        else:
            tomada(base, W / 2 - 300, H / 2, 1.0, furo=1.0)
            y = 300 + 160 * C.ease_out(C.clamp(a10 / 1.5))
            bate = a10 > 1.5
            dx = 10 * math.sin(t * 40) if bate and a10 < 2.5 else 0
            d.line((W / 2 + 300 + dx, y, W / 2 + 300 + dx, y + 260), fill=(200, 175, 90), width=46)
            C.texto_c(base, "20 A", W / 2 + 300, 200, 70, VERM)
            if bate:
                C.texto_c(base, "NÃO ENTRA", W / 2 + 300, 820, 80, VERM)
        return base

    def c_adaptador(self, t, tl):
        base = Image.new("RGBA", (W, H), PAREDE + (255,))
        tomada(base, W / 2, H / 2, 1.2)
        d = ImageDraw.Draw(base)
        d.rounded_rectangle((W / 2 - 200, H / 2 - 160, W / 2 + 200, H / 2 + 160), 40, fill=(60, 60, 66))
        calor = C.clamp((tl - 2.0) / 3.0)
        if calor > 0:
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            dl = ImageDraw.Draw(lay)
            dl.ellipse((W / 2 - 330, H / 2 - 300, W / 2 + 330, H / 2 + 300),
                       fill=(255, 90, 30, int(170 * calor * (0.8 + 0.2 * math.sin(t * 8)))))
            base.alpha_composite(lay.filter(ImageFilter.GaussianBlur(50)))
        placa(base, "ADAPTADOR ENGANA A PROTEÇÃO", W / 2, 60, 50, VERM)
        return base

    def c_final(self, t, tl):
        base = Image.new("RGBA", (W, H), PAREDE + (255,))
        tomada(base, W / 2, H / 2 - 20, 1.3, destaque={2: VERDE} if (tl % 2) < 1 else None)
        return base

    def cta(self, base, tl, texto):
        lay = Image.new("RGBA", (W, H), (0, 0, 0, int(170 * C.clamp(tl / 0.4))))
        base.alpha_composite(lay)
        C.texto_c(base, "Que coisa da sua casa", W / 2, 470, 80, C.BRANCO, alpha=C.clamp(tl / 0.4))
        C.texto_c(base, "você quer ver explicada?", W / 2, 580, 90, AMARELO, alpha=C.clamp(tl / 0.4))
        C.texto_c(base, "Conta nos comentários", W / 2, 700, 50, C.BRANCO, extra=False,
                  alpha=C.clamp((tl - 0.3) / 0.4))


HOLD = {"gancho": 0.4, "titulo": 2.6, "bagunca": 0.5, "norma": 0.5, "terra": 0.5, "poco": 0.5, "grossura": 0.5,
        "adaptador": 0.5, "final": 0.8}
NOME = "curiosidade_tomada"
EXIBE = [("quatorze mil cento e trinta e seis", "14136"), ("mil novecentos e noventa e oito", "1998"),
         ("dois mil e onze", "2011"), ("quatro vírgula oito", "4,8"), ("quatro milímetros", "4 milímetros")]


def main():
    J.main_generico(sys.modules[__name__])


if __name__ == "__main__":
    main()
