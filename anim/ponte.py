"""Vídeo 18: por que a Ponte Rio-Niterói balançava (vórtices e atenuadores dinâmicos).

python ponte.py <pasta> <saida.mp4> [inicio] [fim]
"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
import cresci_ep as C  # noqa: E402
import trevo as T  # noqa: E402
import semaforo as S  # noqa: E402
import janela as J  # noqa: E402

W, H, FPS, SR = C.W, C.H, C.FPS, C.SR
AMARELO = T.AMARELO
VERM = (235, 60, 50)
MAR = (50, 120, 170)
CONC = (200, 200, 196)
ACO = (70, 110, 150)
placa, ano, seta = S.placa, S.ano, J.seta


def ponte_longe(base, t, osc=0.0, navio=True):
    """Vista lateral: pilares de concreto e o vão central de aço mais alto."""
    d = ImageDraw.Draw(base)
    d.rectangle((0, 720, W, H), fill=MAR)
    for k in range(10):
        y = 740 + k * 34
        d.line((0, y, W, y + 4 * math.sin(t + k)), fill=(70, 140, 190), width=3)
    yb = 520
    # trechos laterais de concreto
    for x in range(-40, 420, 120):
        d.rectangle((x, yb + 40, x + 30, 760), fill=CONC)
    for x in range(1520, W + 40, 120):
        d.rectangle((x, yb + 40, x + 30, 760), fill=CONC)
    sobe = 110
    d.polygon([(0, yb + 20), (420, yb + 20), (660, yb + 20 - sobe), (660, yb + 50 - sobe), (420, yb + 50),
               (0, yb + 50)], fill=CONC)
    d.polygon([(W, yb + 20), (1500, yb + 20), (1260, yb + 20 - sobe), (1260, yb + 50 - sobe), (1500, yb + 50),
               (W, yb + 50)], fill=CONC)
    for x in (540, 1350):
        d.rectangle((x, yb - 20, x + 30, 760), fill=CONC)
    # pilares altos do vão
    for x in (640, 1250):
        d.rectangle((x, yb + 20 - sobe, x + 40, 760), fill=CONC)
    yb -= sobe
    # vão central (balança)
    pts_top, pts_bot = [], []
    for i in range(41):
        x = 660 + i * 600 / 40
        dy = osc * math.sin(math.pi * i / 40)
        pts_top.append((x, yb - 10 + dy))
        pts_bot.append((x, yb + 50 + dy))
    d.polygon(pts_top + pts_bot[::-1], fill=ACO)
    if navio:
        nx = (t * 60) % (W + 600) - 300
        d.polygon([(nx - 160, 700), (nx + 160, 700), (nx + 120, 760), (nx - 120, 760)], fill=(150, 60, 50))
        d.rectangle((nx - 60, 640, nx + 40, 700), fill=(240, 240, 240))


def corte_viga(base, cx, cy, s=1.0, cor=ACO):
    d = ImageDraw.Draw(base)
    d.polygon([(cx - 260 * s, cy - 60 * s), (cx + 260 * s, cy - 60 * s), (cx + 180 * s, cy + 70 * s),
               (cx - 180 * s, cy + 70 * s)], fill=cor)
    d.rectangle((cx - 280 * s, cy - 75 * s, cx + 280 * s, cy - 55 * s), fill=(90, 90, 96))


def vortices(base, cx, cy, t, forca=1.0):
    """Redemoinhos alternados saindo atrás da viga (vento vindo da esquerda)."""
    d = ImageDraw.Draw(base)
    for k in range(14):
        y = cy - 260 + k * 40
        x0 = (t * 300 + k * 90) % 700
        d.line((x0 - 200, y, x0 - 80, y), fill=(220, 235, 250), width=4)
    periodo = 1.2
    for j in range(5):
        fase = (t / periodo + j * 0.5) % 2.5
        x = cx + 280 + fase * 260
        lado = 1 if (int(t / periodo + j * 0.5) % 2) else -1
        lado = 1 if j % 2 else -1
        y = cy + lado * 70
        r = 30 + 30 * fase
        a0 = t * 5 * lado
        pts = [(x + (r * (i / 30)) * math.cos(a0 + i * 0.5 * lado), y + (r * (i / 30)) * math.sin(a0 + i * 0.5 * lado))
               for i in range(31)]
        d.line(pts, fill=(255, 255, 255), width=5)


def amortecedor(base, cx, cy, desloc, s=1.0):
    """Massa presa em mola dentro da caixa de aço."""
    d = ImageDraw.Draw(base)
    d.rectangle((cx - 120 * s, cy - 220 * s, cx + 120 * s, cy + 220 * s), outline=(200, 200, 210), width=6)
    yb = cy + 200 * s
    ym = cy - 20 * s + desloc
    pts = [(cx + (30 * s if i % 2 else -30 * s), yb - (yb - (ym + 50 * s)) * i / 12) for i in range(13)]
    d.line(pts, fill=(220, 220, 220), width=6)
    d.rectangle((cx - 80 * s, ym - 50 * s, cx + 80 * s, ym + 50 * s), fill=(160, 70, 60))


class Video(J.Video):
    def c_gancho(self, t, tl):
        base = J.ceu((120, 170, 220), (210, 230, 245))
        osc = 26 * math.sin(t * 2.2) if self.lt(1, t) < 0 else 26 * math.sin(t * 2.2) * C.clamp(1 - (self.lt(1, t) - 3))
        ponte_longe(base, t, osc)
        if tl > 3:
            placa(base, "13 KM SOBRE O MAR", 400, 60, 52)
        return base

    def c_titulo(self, t, tl):
        base = Image.new("RGBA", (W, H), C.PRETO + (255,))
        k = max(0.05, C.back_out(tl / 0.6))
        C.texto_c(base, "Por que a ponte Rio-Niterói", W / 2, 330, int(76 * k), C.BRANCO)
        C.texto_c(base, "BALANÇAVA?", W / 2, 470, int(150 * k), AMARELO)
        return base

    def c_vao(self, t, tl):
        base = J.ceu((120, 170, 220), (210, 230, 245))
        ponte_longe(base, t, 0)
        d = ImageDraw.Draw(base)
        ano(base, "1974")
        if tl > 4:
            seta(d, 680, 330, 1240, 330, AMARELO, 8)
            seta(d, 1240, 330, 680, 330, AMARELO, 8)
            C.texto_c(base, "300 m sem pilar", 960, 280, 56, (30, 40, 60))
        if tl > 7:
            d.line((1310, 420, 1310, 720), fill=AMARELO, width=6)
            C.texto_c(base, "72 m", 1410, 560, 56, (30, 40, 60))
        return base

    def c_vortices(self, t, tl):
        a4 = self.lt(4, t)
        base = Image.new("RGBA", (W, H), (40, 90, 140, 255))
        osc = 0 if a4 < 0 else 40 * C.clamp(a4 / 5) * math.sin(t * 2 * math.pi / 2.4)
        vortices(base, 620, 540 + osc, t)
        corte_viga(base, 620, 540 + osc, 1.0)
        C.texto_c(base, "VENTO", 180, 260, 56, (220, 235, 250))
        if a4 < 0:
            placa(base, "REDEMOINHOS ALTERNADOS", W / 2, 60, 52)
        else:
            placa(base, "CADA UM DÁ UM EMPURRÃOZINHO", W / 2, 60, 50)
        return base

    def c_balanco(self, t, tl):
        base = J.ceu((150, 200, 240), (220, 240, 255))
        d = ImageDraw.Draw(base)
        d.rectangle((0, 900, W, H), fill=(120, 170, 90))
        amp = 0.2 + 0.6 * C.clamp(tl / 6.0)
        a = amp * math.sin(t * 2.4)
        px, py = W / 2, 120
        L = 600
        x, y = px + L * math.sin(a), py + L * math.cos(a)
        d.line((px - 300, py, px + 300, py), fill=(110, 80, 50), width=24)
        d.line((px, py, x, y), fill=(90, 90, 90), width=6)
        d.rectangle((x - 80, y - 10, x + 80, y + 10), fill=(180, 120, 60))
        d.ellipse((x - 40, y - 120, x + 40, y - 40), fill=(220, 160, 120))
        if math.cos(t * 2.4) > 0.9:
            C.texto_c(base, "EMPURRA!", px - 500, 500, 80, VERM)
        placa(base, "EMPURRÃO NA HORA CERTA", W / 2, 60, 52)
        return base

    def c_atenuador(self, t, tl):
        a7 = self.lt(7, t)
        base = Image.new("RGBA", (W, H), (35, 40, 50, 255))
        d = ImageDraw.Draw(base)
        if a7 < 0:
            ano(base, "2004")
            d.rectangle((200, 300, W - 200, 820), outline=ACO, width=14)
            for i in range(8):
                amortecedor(base, 330 + i * 180, 560, 30 * math.sin(t * 3 + 3.14), 0.7)
            placa(base, "32 CONJUNTOS DE MOLA E PESO", W / 2, 60, 52)
            C.texto_c(base, "COPPE / UFRJ", W / 2, 900, 56, AMARELO)
        else:
            osc = 50 * math.sin(t * 2.2)
            d.rectangle((560, 380 + osc, 1360, 780 + osc), outline=ACO, width=14)
            amortecedor(base, W / 2, 580 + osc, -0.9 * osc * 2, 1.0)
            C.texto_c(base, "PONTE", 400, 580 + osc, 56, (150, 190, 230))
            C.texto_c(base, "PESO AO CONTRÁRIO", 1560, 580, 46, AMARELO)
            placa(base, "ROUBA A ENERGIA DO BALANÇO", W / 2, 60, 50)
        return base

    def c_resultado(self, t, tl):
        base = J.ceu((120, 170, 220), (210, 230, 245))
        k = C.clamp((tl - 1) / 3)
        osc = 26 * (1 - 0.9 * k) * math.sin(t * 2.2)
        ponte_longe(base, t, osc)
        if tl > 1:
            C.texto_c(base, f"-{int(90 * k)}%", W / 2, 250, 170, AMARELO, stroke=12, stroke_cor=(30, 40, 60))
            placa(base, "OSCILAÇÃO COM VENTO FORTE", W / 2, 60, 50)
        return base

    def c_final(self, t, tl):
        base = J.ceu((250, 150, 100), (255, 210, 160))
        ponte_longe(base, t, 2 * math.sin(t * 2.2), navio=False)
        return base

    def cta(self, base, tl, texto):
        lay = Image.new("RGBA", (W, H), (0, 0, 0, int(170 * C.clamp(tl / 0.4))))
        base.alpha_composite(lay)
        C.texto_c(base, "Que obra famosa", W / 2, 470, 80, C.BRANCO, alpha=C.clamp(tl / 0.4))
        C.texto_c(base, "você quer ver explicada?", W / 2, 580, 90, AMARELO, alpha=C.clamp(tl / 0.4))
        C.texto_c(base, "Conta nos comentários", W / 2, 700, 50, C.BRANCO, extra=False,
                  alpha=C.clamp((tl - 0.3) / 0.4))


HOLD = {"gancho": 0.4, "titulo": 2.6, "vao": 0.5, "vortices": 0.5, "balanco": 0.5, "atenuador": 0.5,
        "resultado": 0.5, "final": 0.8}
NOME = "curiosidade_ponte"
EXIBE = [("mil novecentos e setenta e quatro", "1974"), ("dois mil e quatro", "2004"),
         ("trezentos metros", "300 metros"), ("setenta e dois metros", "72 metros"), ("trinta e dois", "32"),
         ("noventa por cento", "90%"), ("treze quilômetros", "13 quilômetros")]


def main():
    J.main_generico(sys.modules[__name__])


if __name__ == "__main__":
    main()
