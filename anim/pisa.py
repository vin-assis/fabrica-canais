"""Vídeo 4: por que a Torre de Pisa é torta (e por que nunca caiu). Vista de lado, desenhada aqui.

python pisa.py <pasta> <saida.mp4> [inicio] [fim]
"""
import json
import math
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
import cresci_ep as C  # noqa: E402
import trevo as T  # noqa: E402

W, H, FPS, SR = C.W, C.H, C.FPS, C.SR
AMARELO = T.AMARELO
CEU1, CEU2 = (120, 180, 235), (205, 230, 250)
GRAMA = (110, 170, 90)
MARMORE, SOMBRA, LINHA = (244, 238, 224), (214, 205, 188), (150, 140, 125)
CAM_A, CAM_B, CAM_C = (150, 120, 85), (120, 125, 135), (205, 180, 120)
VERM = (226, 76, 60)

# andares: (altura relativa, tipo)
ANDARES = [(1.35, "base")] + [(1.0, "arcada")] * 6 + [(0.95, "sinos")]
LARG = 1.0          # largura relativa da torre (diâmetro)
UNID = 78           # px por unidade de altura na escala 1


@lru_cache(64)
def img_andar(i, esc, cor_destaque=False):
    h_rel, tipo = ANDARES[i]
    w = int(LARG * UNID * 2.3 * esc) if tipo != "sinos" else int(LARG * UNID * 1.8 * esc)
    h = int(h_rel * UNID * esc)
    im = Image.new("RGBA", (w + 8, h + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = 4, 4, w + 4, h + 4
    d.rectangle((x0, y0, x1, y1), fill=MARMORE, outline=LINHA, width=max(1, int(2 * esc)))
    # faixa de sombra à direita (volume do cilindro)
    d.rectangle((x1 - w * 0.22, y0 + 2, x1 - 2, y1 - 2), fill=SOMBRA)
    if tipo == "base":
        n = 6
        for k in range(n):
            cx = x0 + w * (k + 0.5) / n
            aw = w / n * 0.55
            d.rectangle((cx - aw / 2, y0 + h * 0.35, cx + aw / 2, y1 - 3), fill=SOMBRA, outline=LINHA)
            d.ellipse((cx - aw / 2, y0 + h * 0.35 - aw / 2, cx + aw / 2, y0 + h * 0.35 + aw / 2), fill=SOMBRA,
                      outline=LINHA)
    else:
        n = 8 if tipo == "arcada" else 6
        d.rectangle((x0, y1 - h * 0.12, x1, y1), fill=SOMBRA)   # cornija
        for k in range(n):
            cx = x0 + w * (k + 0.5) / n
            aw = w / n * 0.62
            top = y0 + h * 0.30
            d.rectangle((cx - aw / 2, top, cx + aw / 2, y1 - h * 0.14), fill=(70, 70, 80))
            d.ellipse((cx - aw / 2, top - aw / 2, cx + aw / 2, top + aw / 2), fill=(70, 70, 80))
            d.line((cx + aw / 2 + 1, top - aw / 3, cx + aw / 2 + 1, y1 - h * 0.12), fill=MARMORE, width=max(1, int(3 * esc)))
    return im


def torre(base, gx, gy, ang, andares=8.0, esc=1.0, banana=0.0, alpha=1.0, fantasma=False):
    """Desenha a torre com a base em (gx, gy), inclinada `ang` graus para a direita (sul).
    banana: correção (graus) a cada andar acima do 3º, que deixa a torre curva.
    Monta a torre em pé numa camada e gira a camada inteira em volta da base."""
    alt = sum(h for h, _ in ANDARES) * UNID * esc
    lado = int(alt * 2.2)
    lay = Image.new("RGBA", (lado, lado), (0, 0, 0, 0))
    x, y = lado / 2, lado / 2
    a = 0.0
    cheio = int(andares)
    for i in range(min(8, cheio + 1)):
        frac = 1.0 if i < cheio else andares - cheio
        if frac <= 0.01:
            break
        im = img_andar(i, round(esc, 2))
        if frac < 1:
            hh = max(1, int(im.height * frac))
            im = im.crop((0, im.height - hh, im.width, im.height))
        if i >= 3 and banana:
            a = -banana * (i - 2)
        h = im.height - 8
        r = math.radians(a)
        cx = x + math.sin(r) * h / 2
        cy = y - math.cos(r) * h / 2
        rot = im.rotate(-a, resample=Image.BICUBIC, expand=True) if a else im
        lay.alpha_composite(rot, (int(cx - rot.width / 2), int(cy - rot.height / 2)))
        x += math.sin(r) * h
        y -= math.cos(r) * h
    if fantasma or alpha < 1:
        arr = np.array(lay)
        arr[..., 3] = (arr[..., 3] * (0.35 if fantasma else alpha)).astype(np.uint8)
        lay = Image.fromarray(arr)
    lay = lay.rotate(-ang, resample=Image.BICUBIC, center=(lado / 2, lado / 2))
    base.alpha_composite(lay, (int(gx - lado / 2), int(gy - lado / 2)))
    # topo no sistema da tela
    dx, dy = x - lado / 2, y - lado / 2
    r = math.radians(ang)
    return gx + dx * math.cos(r) - dy * math.sin(r), gy + dx * math.sin(r) + dy * math.cos(r)


def ceu(cor1=CEU1, cor2=CEU2):
    g = np.linspace(0, 1, H)[:, None, None]
    arr = (np.array(cor1)[None, None] * (1 - g) + np.array(cor2)[None, None] * g).repeat(W, 1)
    return Image.fromarray(arr.astype(np.uint8)).convert("RGBA")


@lru_cache(4)
def fundo_ceu(chao_y=880):
    im = ceu()
    d = ImageDraw.Draw(im)
    d.rectangle((0, chao_y, W, H), fill=GRAMA)
    for k in range(5):
        cx = 200 + k * 420
        d.ellipse((cx - 90, 120 + 40 * (k % 2), cx + 90, 170 + 40 * (k % 2)), fill=(250, 252, 255))
        d.ellipse((cx - 40, 95 + 40 * (k % 2), cx + 60, 165 + 40 * (k % 2)), fill=(250, 252, 255))
    return im


@lru_cache(4)
def fundo_corte(chao_y=480, mexe=0):
    """Céu em cima e o corte do solo embaixo: A (lama/areia), B (argila mole), C (areia firme)."""
    im = ceu()
    d = ImageDraw.Draw(im)
    ya, yb = chao_y + 140, chao_y + 140 + 420
    d.rectangle((0, chao_y, W, ya), fill=CAM_A)
    pts = [(x, ya + 6 * math.sin(x / 90 + mexe * 0.6)) for x in range(0, W + 10, 10)]
    d.polygon(pts + [(W, yb), (0, yb)], fill=CAM_B)
    d.rectangle((0, yb, W, H), fill=CAM_C)
    rng = np.random.default_rng(4)
    for _ in range(500):
        x, y = rng.integers(0, W), rng.integers(yb + 5, H)
        d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(180, 155, 100))
    for _ in range(300):
        x, y = rng.integers(0, W), rng.integers(chao_y + 5, ya - 5)
        d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(125, 98, 68))
    d.rectangle((0, chao_y - 8, W, chao_y), fill=GRAMA)
    return im


def seta(d, p0, p1, cor, larg=8):
    d.line((p0, p1), fill=cor, width=larg)
    ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    s = larg * 3
    d.polygon([p1, (p1[0] - s * math.cos(ang - 0.45), p1[1] - s * math.sin(ang - 0.45)),
               (p1[0] - s * math.cos(ang + 0.45), p1[1] - s * math.sin(ang + 0.45))], fill=cor)


def placa(base, txt, x, y, tam=44, cor=AMARELO, centro=True):
    f = C.fonte(tam, True)
    d = ImageDraw.Draw(base)
    lw = d.textlength(txt, font=f)
    if centro:
        x -= lw / 2 + 16
    d.rounded_rectangle((x, y, x + lw + 32, y + tam * 1.5), 14, fill=(25, 25, 30), outline=cor, width=4)
    d.text((x + 16, y + tam * 0.12), txt, font=f, fill=cor)


def ano(base, txt, x=W - 70, y=70):
    f = C.fonte(64, True)
    d = ImageDraw.Draw(base)
    lw = d.textlength(txt, font=f)
    d.rounded_rectangle((x - lw - 40, y, x, y + 100), 20, fill=(25, 25, 30))
    d.text((x - lw - 20, y + 8), txt, font=f, fill=AMARELO)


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

    # ---- cenas ----
    def c_gancho(self, t, tl):
        base = fundo_ceu().copy()
        a1 = self.lt(1, t)
        andares = min(8.0, 0.4 + tl * 0.9)
        ang = 4.0 * C.clamp((andares - 2.5) / 5.5) if andares > 2.5 else 0.3
        torre(base, W / 2 - 60, 880, ang, andares, 1.0, banana=0.25)
        if 1.5 < tl < 4.5:
            placa(base, "3 ANDARES E JÁ TORTA", W / 2 + 360, 600, 44)
        if a1 > 0:
            k = C.back_out(a1 / 0.5)
            C.texto_c(base, "?", W / 2 + 420, 420, int(260 * k) + 1, VERM)
        return base

    def c_titulo(self, t, tl):
        base = Image.new("RGBA", (W, H), C.PRETO + (255,))
        k = max(0.05, C.back_out(tl / 0.6))
        C.texto_c(base, "Por que a Torre de Pisa", W / 2, 400, int(80 * k), C.BRANCO)
        C.texto_c(base, "é TORTA", W / 2, 530, int(130 * k), AMARELO)
        C.texto_c(base, "(e nunca caiu)", W / 2, 660, int(64 * k), C.BRANCO)
        return base

    def c_solo(self, t, tl):
        a5, a6, a7 = self.lt(2, t), self.lt(3, t), self.lt(4, t)
        mexe = int(t * 6) % 12 if a7 > 3 else 0
        base = fundo_corte(480, mexe).copy()
        d = ImageDraw.Draw(base)
        gx = W / 2 - 200
        # fundação de 3 m (o corte tem 14 px por metro aprox.)
        d.rectangle((gx - 75, 480, gx + 75, 480 + 42), fill=(170, 160, 145), outline=LINHA, width=3)
        torre(base, gx, 480, 4.0, 8, 0.55, banana=0.15)
        f = C.fonte(36, True)
        if a5 > 0.5 or a6 > 0:
            al = C.clamp((a6 + 0.2) / 0.4) if a6 > -0.2 else 0
            if al:
                d.text((W - 640, 530), "LAMA E AREIA FINA · ~10 m", font=f, fill=(255, 255, 255))
            if a6 > 3:
                d.text((W - 640, 790), "ARGILA MARINHA MOLE", font=f, fill=(255, 255, 255))
                d.text((W - 640, 840), "até ~40 m", font=C.fonte(32, False), fill=(255, 255, 255))
        if a7 > 0:
            seta(d, (gx + 110, 480), (gx + 110, 522), AMARELO, 6)
            d.text((gx + 130, 478), "FUNDAÇÃO ~3 m", font=C.fonte(32, True), fill=AMARELO, stroke_width=4,
                   stroke_fill=(30, 30, 30))
            if a7 > 1.5:
                placa(base, "14.500 TONELADAS", gx + 420, 200, 44)
        return base

    def c_construcao(self, t, tl):
        a9, a10, a11, a12, a13 = (self.lt(k, t) for k in (6, 7, 8, 9, 10))
        base = fundo_ceu().copy()
        d = ImageDraw.Draw(base)
        gx = W / 2 - 300
        if a9 < 0:
            andares, a_txt = min(3.25, 0.3 + tl * 0.9), "1173"
        elif a10 < 0:
            andares, a_txt = 3.25, "1178"
        elif a11 < 0:
            andares, a_txt = 3.25, "~1272"
        elif a12 < 0:
            andares, a_txt = 3.25 + 3.75 * C.ease_out((a11 - 1) / 4), "1278"
        else:
            andares = 7 + C.ease_out(a12 / 3)
            a_txt = "1370"
        ang = 0.6 + 1.0 * C.clamp((andares - 3.25) / 4.75)
        if a13 > 0:
            # se tivessem feito tudo de uma vez: fantasma caindo
            k = C.ease_out((a13 - 1.0) / 2.5)
            torre(base, gx + 640, 880, 4 + 70 * k ** 2, 8, 0.85, fantasma=True)
            if a13 > 1:
                placa(base, "TUDO DE UMA VEZ", gx + 640, 230, 44, VERM)
        torre(base, gx, 880, ang, andares, 0.85, banana=0.12)
        ano(base, a_txt)
        if 0 < a9 < 3 or (a9 > 0 and a10 < 0):
            if a9 > 3:
                placa(base, "QUASE 100 ANOS PARADA", W / 2 + 300, 300, 46)
                # água saindo da argila
                for k in range(8):
                    ph = (t * 0.8 + k / 8) % 1
                    x = gx - 190 + k * 55
                    y = 1070 - 170 * ph
                    d.ellipse((x - 9, y - 12, x + 9, y + 12), fill=(90, 160, 240))
        if a10 > 0 and a11 < 0:
            placa(base, "O CHÃO FICA MAIS FIRME", W / 2 + 300, 300, 46)
        return base

    def c_banana(self, t, tl):
        a15, a16, a17 = self.lt(11, t), self.lt(12, t), self.lt(13, t)
        base = fundo_ceu().copy()
        d = ImageDraw.Draw(base)
        gx = W / 2 - 80
        if a16 < 0:
            # norte (esquerda) e depois sul (direita)
            k = C.clamp(a15 / 5)
            ang = -1.5 * math.sin(math.pi * min(1, k * 2)) if k < 0.5 else 3.0 * C.ease_out((k - 0.5) * 2)
            torre(base, gx, 880, ang, 8, 0.95)
            C.texto_c(base, "NORTE", 140, 980, 40, C.BRANCO)
            C.texto_c(base, "SUL", W - 140, 980, 40, C.BRANCO)
        else:
            ban = 1.6 * C.ease_out(a16 / 3)    # exagerado para dar para ver
            topo = torre(base, gx, 880, 5.0, 8, 0.95, banana=ban)
            # linha reta de referência
            r = math.radians(5.0)
            hh = sum(h for h, _ in ANDARES) * UNID * 0.95
            for s in range(0, int(hh), 30):
                p = (gx + math.sin(r) * s, 880 - math.cos(r) * s)
                d.line((p[0], p[1], p[0] + math.sin(r) * 15, p[1] - math.cos(r) * 15), fill=VERM, width=5)
            if a16 > 1:
                placa(base, "ANDARES MAIS ALTOS DE UM LADO", W / 2, 60, 40)
            if a17 > 2:
                placa(base, "TORTA E CURVA", W / 2 + 520, 460, 50)
        return base

    def c_piora(self, t, tl):
        a19, a20 = self.lt(14, t), self.lt(15, t)
        base = fundo_ceu().copy()
        d = ImageDraw.Draw(base)
        gx = W / 2 - 250
        ang = 5.0 if a20 < 0 else 5.5
        topo = torre(base, gx, 880, ang, 8, 1.0, banana=0.1)
        # prumo
        if a19 > 1:
            d.line((topo[0], topo[1], topo[0], 880), fill=(40, 40, 40), width=3)
            d.polygon([(topo[0] - 12, 880), (topo[0] + 12, 880), (topo[0], 905)], fill=(40, 40, 40))
            ano(base, "1817" if a20 < 0 else "1990")
            if a20 < 0:
                placa(base, "5°", W / 2 + 450, 380, 90)
        if a20 > 0:
            seta(d, (gx, 860), (topo[0], 860), AMARELO, 8)
            placa(base, "~4,5 m", topo[0] + 200, 760, 50)
            if a20 > 4:
                lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                ImageDraw.Draw(lay).rounded_rectangle((W / 2 + 200, 330, W / 2 + 780, 470), 20, fill=VERM + (235,))
                base.alpha_composite(lay)
                C.texto_c(base, "FECHADA", W / 2 + 490, 400, 80, C.BRANCO)
        return base

    def c_chumbo(self, t, tl):
        a22, a23 = self.lt(16, t), self.lt(17, t)
        base = fundo_ceu().copy()
        d = ImageDraw.Draw(base)
        gx = W / 2 - 80
        torre(base, gx, 880, 5.5, 8, 1.0, banana=0.1)
        n = int(C.clamp((a22 - 2.0) / 3) * 12)
        for k in range(n):
            col, lin = k % 4, k // 4
            x = gx - 360 + col * 62
            y = 880 - 34 - lin * 36
            d.rectangle((x, y, x + 58, y + 32), fill=(110, 115, 125), outline=(60, 60, 70), width=3)
        if n >= 12:
            placa(base, "600 t DE CHUMBO", gx - 240, 620, 44)
        if a23 > 0:
            placa(base, "REMENDO", W / 2 + 500, 300, 60, VERM)
        C.texto_c(base, "NORTE", 140, 980, 40, C.BRANCO)
        return base

    def c_extracao(self, t, tl):
        a25, a26, a27 = self.lt(18, t), self.lt(19, t), self.lt(20, t)
        base = fundo_corte(480, 0).copy()
        d = ImageDraw.Draw(base)
        gx = W / 2 + 60
        volta = 0.0
        if a27 > 0:
            volta = 1.2 * C.ease_out(a27 / 5)     # exagerado
        torre(base, gx, 480, 5.5 - volta, 8, 0.55, banana=0.1)
        d.rectangle((gx - 75, 480, gx + 75, 522), fill=(170, 160, 145), outline=LINHA, width=3)
        if a25 > 1:
            # terra saindo do lado norte (esquerda)
            for k in range(5):
                y = 600 + k * 22
                x1 = gx - 70 + k * 10
                d.line((x1 - 420, 490 + k * 8, x1, y), fill=(60, 60, 70), width=10)
            if a26 > 0:
                for k in range(10):
                    ph = (t * 0.6 + k / 10) % 1
                    x = gx - 70 - 420 * ph
                    y = 600 - (600 - 490) * ph
                    d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=(125, 98, 68))
                placa(base, "~20 LITROS POR DIA", gx - 520, 230, 40)
            placa(base, "TIRA TERRA DO LADO ALTO", W / 2, 40, 44)
        C.texto_c(base, "NORTE", 140, 440, 40, C.BRANCO)
        C.texto_c(base, "SUL", W - 140, 440, 40, C.BRANCO)
        return base

    def c_resultado(self, t, tl):
        a29, a30 = self.lt(21, t), self.lt(22, t)
        base = fundo_ceu().copy()
        d = ImageDraw.Draw(base)
        gx = W / 2 - 80
        topo_antes = torre(base, gx, 880, 5.5, 8, 1.0, banana=0.1, fantasma=True)
        topo = torre(base, gx, 880, 4.0, 8, 1.0, banana=0.1)
        ano(base, "2001")
        if a29 > 1.5:
            seta(d, (topo_antes[0] + 30, topo_antes[1] - 20), (topo[0] + 30, topo[1] - 20), AMARELO, 8)
            placa(base, "44 cm", topo_antes[0] + 170, topo_antes[1] - 60, 54)
        if a30 > 3:
            placa(base, "HOJE: ~4°", W / 2 + 520, 520, 54)
        return base

    def c_final(self, t, tl):
        base = fundo_ceu((250, 170, 110), (255, 220, 170)).copy() if False else ceu((240, 150, 100), (255, 215, 160))
        d = ImageDraw.Draw(base)
        d.rectangle((0, 880, W, H), fill=(90, 140, 75))
        z = 1.0 - 0.1 * C.ease_out(tl / 8)
        torre(base, W / 2 - 40, 880, 4.0, 8, round(z, 2), banana=0.1)
        return base

    def cta(self, base, tl, texto):
        lay = Image.new("RGBA", (W, H), (0, 0, 0, int(170 * C.clamp(tl / 0.4))))
        base.alpha_composite(lay)
        C.texto_c(base, "Que outra obra famosa", W / 2, 470, 76, C.BRANCO, alpha=C.clamp(tl / 0.4))
        C.texto_c(base, "você quer ver aqui?", W / 2, 580, 96, AMARELO, alpha=C.clamp(tl / 0.4))
        C.texto_c(base, "Conta nos comentários", W / 2, 700, 50, C.BRANCO, extra=False, alpha=C.clamp((tl - 0.3) / 0.4))


HOLD = {"gancho": 0.4, "titulo": 2.6, "solo": 0.6, "construcao": 0.6, "banana": 0.6, "piora": 0.6, "chumbo": 0.6,
        "extracao": 0.6, "resultado": 0.6, "final": 0.8}

EXIBE_PISA = [("mil cento e setenta e três", "1173"), ("mil cento e setenta e oito", "1178"),
              ("mil duzentos e setenta e dois", "1272"), ("mil trezentos e sessenta", "1360"),
              ("mil trezentos e setenta", "1370"), ("mil oitocentos e dezessete", "1817"),
              ("mil novecentos e noventa", "1990"), ("dois mil e um", "2001"),
              ("catorze mil e quinhentas", "14.500"), ("seiscentas", "600"), ("quarenta e quatro", "44"),
              ("quarenta", "40"), ("vinte", "20"), ("dez", "10")]


def main():
    import subprocess
    import wave
    pasta, saida = Path(sys.argv[1]), sys.argv[2]
    ini = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
    fim = float(sys.argv[4]) if len(sys.argv) > 4 else None
    T.HOLD.clear()
    T.HOLD.update(HOLD)
    C.carrega(pasta)
    C.EXIBE[:0] = EXIBE_PISA
    nome = "curiosidade_pisa"
    rot = json.loads((pasta / f"{nome}.json").read_text())
    rel = {r["i"]: r for r in json.loads((pasta / f"{nome}_rel.json").read_text())}
    ouvidas = json.loads((pasta / f"{nome}_palavras.json").read_text())
    voz = C.le_audio(pasta / f"{nome}.mp3")
    segs, dur = T.linha_do_tempo(rot["falas"], rel, voz, ouvidas)
    v = Video(segs)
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
                           "-r", str(FPS), "-i", "-", "-i", str(wav), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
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


if __name__ == "__main__":
    main()
