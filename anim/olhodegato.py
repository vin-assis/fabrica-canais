"""Vídeo 5: por que o olho de gato da estrada brilha sem pilha (retrorreflexão, Percy Shaw, tachas no Brasil).

python olhodegato.py <pasta> <saida.mp4> [inicio] [fim]
"""
import json
import math
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).parent))
import cresci_ep as C  # noqa: E402
import trevo as T  # noqa: E402

W, H, FPS, SR = C.W, C.H, C.FPS, C.SR
AMARELO = T.AMARELO
NOITE1, NOITE2 = (10, 14, 32), (28, 34, 64)
ASF = (52, 54, 60)
LUZ = (255, 240, 170)
VERM = (226, 76, 60)
AZUL = (90, 170, 255)
HZ = 430          # linha do horizonte na estrada em perspectiva


def ceu_noite():
    g = np.linspace(0, 1, H)[:, None, None]
    arr = (np.array(NOITE1)[None, None] * (1 - g) + np.array(NOITE2)[None, None] * g).repeat(W, 1)
    return Image.fromarray(arr.astype(np.uint8)).convert("RGBA")


def persp(x, z, cx=W / 2):
    """x em metros (0 = meio da pista), z em metros à frente da câmera -> ponto na tela."""
    f = 900.0
    hcam = 1.2
    y = HZ + f * hcam / max(z, 0.5)
    return cx + f * x / max(z, 0.5), y


@lru_cache(2)
def estrada_noite():
    im = ceu_noite()
    d = ImageDraw.Draw(im)
    d.rectangle((0, HZ, W, H), fill=(18, 22, 18))
    a = persp(-4.0, 1.0)
    b = persp(4.0, 1.0)
    c = persp(4.0, 600)
    e = persp(-4.0, 600)
    d.polygon([a, b, c, e], fill=ASF)
    # bordas brancas
    for xb in (-3.7, 3.7):
        d.line([persp(xb, 1.0), persp(xb, 600)], fill=(150, 150, 150), width=5)
    rng = np.random.default_rng(3)
    for _ in range(120):
        x, y = rng.integers(0, W), rng.integers(0, HZ - 40)
        r = rng.random() * 1.6 + 0.4
        d.ellipse((x - r, y - r, x + r, y + r), fill=(220, 220, 240))
    return im


def brilho(base, x, y, r, cor=LUZ, forca=1.0):
    if forca <= 0.02 or r < 0.5:
        return
    lay = Image.new("RGBA", (int(r * 8) + 4, int(r * 8) + 4), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    c = lay.width / 2
    d.ellipse((c - r * 2.6, c - r * 2.6, c + r * 2.6, c + r * 2.6), fill=cor + (int(70 * forca),))
    lay = lay.filter(ImageFilter.GaussianBlur(max(1, r * 0.9)))
    d = ImageDraw.Draw(lay)
    d.ellipse((c - r, c - r * 0.6, c + r, c + r * 0.6), fill=cor + (int(255 * forca),))
    base.alpha_composite(lay, (int(x - c), int(y - c)))


def carro_traseira(base, cx, cy, esc=1.0):
    """Carro visto de trás (o nosso), embaixo da tela."""
    d = ImageDraw.Draw(base)
    w, h = 520 * esc, 230 * esc
    d.rounded_rectangle((cx - w / 2, cy - h, cx + w / 2, cy), 40 * esc, fill=(40, 70, 120))
    d.rounded_rectangle((cx - w * 0.36, cy - h - 110 * esc, cx + w * 0.36, cy - h + 30 * esc), 40 * esc,
                        fill=(36, 62, 108))
    d.rounded_rectangle((cx - w * 0.30, cy - h - 90 * esc, cx + w * 0.30, cy - h + 5 * esc), 26 * esc,
                        fill=(20, 26, 40))
    for s in (-1, 1):
        d.rounded_rectangle((cx + s * w * 0.40 - 50 * esc, cy - h * 0.62, cx + s * w * 0.40 + 50 * esc, cy - h * 0.42),
                            10 * esc, fill=(200, 30, 30))


def facho(base, alpha=70):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.polygon([persp(-6.5, 3), persp(-1.0, 60), persp(4.5, 60), persp(6.5, 3)], fill=LUZ + (alpha,))
    base.alpha_composite(lay.filter(ImageFilter.GaussianBlur(30)))


def seta(d, p0, p1, cor, larg=8):
    d.line((p0, p1), fill=cor, width=larg)
    ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    s = larg * 3
    d.polygon([p1, (p1[0] - s * math.cos(ang - 0.45), p1[1] - s * math.sin(ang - 0.45)),
               (p1[0] - s * math.cos(ang + 0.45), p1[1] - s * math.sin(ang + 0.45))], fill=cor)


def raio(d, pts, k, cor=LUZ, larg=8):
    """Desenha a polilinha `pts` até a fração k, com ponta de seta."""
    seg = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    tot = sum(seg) * C.clamp(k)
    if tot <= 0:
        return
    feito = [pts[0]]
    for i, s in enumerate(seg):
        if tot <= s:
            f = tot / s
            p = (pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f)
            feito.append(p)
            break
        feito.append(pts[i + 1])
        tot -= s
    if len(feito) > 2:
        d.line(feito[:-1], fill=cor, width=larg, joint="curve")
    seta(d, feito[-2], feito[-1], cor, larg)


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


def gato(base, cx, cy, esc=1.0, olhos=1.0, corpo=(30, 30, 38)):
    """Silhueta de gato sentado, original, com olhos que brilham."""
    d = ImageDraw.Draw(base)
    s = esc
    d.ellipse((cx - 110 * s, cy - 40 * s, cx + 110 * s, cy + 200 * s), fill=corpo)          # corpo
    d.ellipse((cx - 85 * s, cy - 170 * s, cx + 85 * s, cy - 10 * s), fill=corpo)            # cabeça
    d.polygon([(cx - 80 * s, cy - 120 * s), (cx - 70 * s, cy - 215 * s), (cx - 20 * s, cy - 160 * s)], fill=corpo)
    d.polygon([(cx + 80 * s, cy - 120 * s), (cx + 70 * s, cy - 215 * s), (cx + 20 * s, cy - 160 * s)], fill=corpo)
    d.line([(cx + 100 * s, cy + 170 * s), (cx + 180 * s, cy + 120 * s), (cx + 190 * s, cy + 40 * s)], fill=corpo,
           width=int(26 * s), joint="curve")
    for e in (-1, 1):
        brilho(base, cx + e * 36 * s, cy - 95 * s, 16 * s, (190, 255, 120), olhos)


def estrada_cima(base, y0, y1, faixas, cor_div):
    d = ImageDraw.Draw(base)
    d.rectangle((0, y0, W, y1), fill=ASF)
    d.line((0, y0 + 10, W, y0 + 10), fill=(230, 230, 230), width=6)
    d.line((0, y1 - 10, W, y1 - 10), fill=(230, 230, 230), width=6)
    ym = (y0 + y1) / 2
    for x in range(0, W, 120):
        d.line((x, ym, x + 60, ym), fill=cor_div, width=8)
    return ym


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

    def estrada_viva(self, t, tl, outro=0.0):
        """Estrada à noite, carro andando: as tachas acendem conforme o farol chega."""
        base = estrada_noite().copy()
        facho(base)
        vel = 18.0
        pos = tl * vel
        for k in range(40):
            z = 2.5 + ((k * 6 - pos) % 240)
            if z > 200:
                continue
            x, y = persp(0, z)
            r = 900 * 0.12 / z
            forca = C.clamp((110 - z) / 50) if z < 110 else 0.0
            ImageDraw.Draw(base).ellipse((x - r, y - r * 0.5, x + r, y + r * 0.5), fill=(90, 90, 90))
            brilho(base, x, y, r * 0.9, LUZ, forca)
        if outro > 0:
            # carro vindo do outro lado: faróis na contramão, longe
            zo = 140 - 60 * outro
            for s in (-0.8, 0.8):
                x, y = persp(-3.5 + s, zo)
                brilho(base, x, y - 6, 9, (255, 255, 230), 1.0)
        carro_traseira(base, W / 2 + 430, H + 20, 1.2)
        return base

    # ---- cenas ----
    def c_gancho(self, t, tl):
        a1 = self.lt(1, t)
        base = self.estrada_viva(t, tl, outro=C.clamp(a1 / 3) if a1 > 0 else 0)
        if a1 < 0 and tl > 3:
            placa(base, "SEM LÂMPADA · SEM FIO · SEM PILHA", W / 2, 120, 42)
        return base

    def c_titulo(self, t, tl):
        base = Image.new("RGBA", (W, H), C.PRETO + (255,))
        k = max(0.05, C.back_out(tl / 0.6))
        C.texto_c(base, "Por que o", W / 2, 360, int(76 * k), C.BRANCO)
        C.texto_c(base, "OLHO DE GATO", W / 2, 500, int(140 * k), AMARELO)
        C.texto_c(base, "brilha sem pilha?", W / 2, 650, int(76 * k), C.BRANCO)
        return base

    def c_espelho(self, t, tl):
        a2, a3 = self.lt(2, t), self.lt(3, t)
        base = ceu_noite()
        d = ImageDraw.Draw(base)
        d.rectangle((0, 760, W, H), fill=ASF)
        if a3 < 0:
            # parede/espelho inclinado e uma bola
            d.line((900, 760, 1300, 360), fill=(180, 220, 255), width=14)
            raio(d, [(300, 560), (1100, 560), (1100, 120)], (a2 - 1.0) / 2.5, AMARELO, 10)
            C.texto_c(base, "ESPELHO COMUM", 400, 220, 56, C.BRANCO)
        else:
            # espelho no chão, carro à esquerda
            d.rectangle((900, 750, 1200, 764), fill=(180, 220, 255))
            d.rounded_rectangle((120, 600, 520, 740), 40, fill=(40, 70, 120))
            d.ellipse((150, 700, 250, 800), fill=(20, 20, 20))
            d.ellipse((390, 700, 490, 800), fill=(20, 20, 20))
            brilho(base, 512, 650, 14, LUZ, 1.0)
            raio(d, [(520, 650), (1050, 756), (1650, 400)], (a3 - 0.5) / 2.5, LUZ, 10)
            if a3 > 3:
                C.texto_c(base, "?", 330, 450, 150, VERM)
                C.texto_c(base, "a luz não volta", 330, 560, 40, C.BRANCO, extra=False)
        return base

    def c_retro(self, t, tl):
        a4, a5, a6, a7 = (self.lt(k, t) for k in (4, 5, 6, 7))
        base = ceu_noite()
        d = ImageDraw.Draw(base)
        if a6 < 0:
            # canto de cubo em 2D: dois espelhos a 90° formando um V; a luz desce e volta subindo
            cx, cy = W / 2, 820
            L = 420
            p1 = (cx - L * 0.707, cy - L * 0.707)
            p2 = (cx + L * 0.707, cy - L * 0.707)
            d.line([p1, (cx, cy), p2], fill=(180, 220, 255), width=16, joint="curve")
            C.texto_c(base, "90°", cx, cy - 60, 40, C.BRANCO, extra=False)
            for j, off in enumerate((200, 110)):
                k = (a4 - 0.8) / 3.0 if a5 < 0 else (a5 - 0.5 - j * 1.2) / 3.0
                if a5 < 0 and j == 1:
                    continue
                e = (cx - off, 160)
                q1 = (cx - off, cy - off)
                q2 = (cx + off, cy - off)
                s_ = (cx + off, 160)
                raio(d, [e, q1, q2, s_], k, AMARELO if j == 0 else LUZ, 9)
            if a5 > 0.5:
                C.texto_c(base, "VOLTA PRA ONDE VEIO", W / 2, 120, 56, AMARELO)
            else:
                C.texto_c(base, "OLHO DE GATO", W / 2, 120, 56, C.BRANCO)
        else:
            # o carro, o olho perto do farol e a tacha
            d.rectangle((0, 760, W, H), fill=ASF)
            d.rounded_rectangle((100, 560, 560, 740), 40, fill=(40, 70, 120))
            d.rounded_rectangle((200, 470, 460, 580), 30, fill=(36, 62, 108))
            d.ellipse((140, 700, 240, 800), fill=(20, 20, 20))
            d.ellipse((420, 700, 520, 800), fill=(20, 20, 20))
            olho = (420, 520)
            d.ellipse((olho[0] - 22, olho[1] - 14, olho[0] + 22, olho[1] + 14), fill=(255, 255, 255))
            d.ellipse((olho[0] - 8, olho[1] - 8, olho[0] + 8, olho[1] + 8), fill=(20, 20, 20))
            farol = (552, 620)
            brilho(base, *farol, 14, LUZ, 1.0)
            tacha = (1500, 748)
            d.rounded_rectangle((tacha[0] - 50, tacha[1] - 22, tacha[0] + 50, tacha[1] + 8), 8, fill=(230, 230, 230))
            k = (a6 - 0.3) / 2.0
            raio(d, [farol, tacha], k, LUZ, 9)
            if k > 1:
                brilho(base, tacha[0] - 40, tacha[1] - 10, 12, LUZ, 1.0)
                raio(d, [(tacha[0] - 40, tacha[1] - 14), olho], (a6 - 2.4) / 1.5, AMARELO, 7)
            if a7 > 0:
                # carro do outro lado, longe do nosso farol
                d.rounded_rectangle((W - 420, 560, W - 40, 740), 40, fill=(120, 60, 60))
                d.ellipse((W - 380, 700, W - 280, 800), fill=(20, 20, 20))
                d.ellipse((W - 180, 700, W - 80, 800), fill=(20, 20, 20))
                C.texto_c(base, "quase nada volta pra cá", W - 230, 470, 36, C.BRANCO, extra=False)
            C.texto_c(base, "RETRORREFLEXÃO", W / 2, 120, 60, AMARELO)
        return base

    def c_gato(self, t, tl):
        base = ceu_noite()
        d = ImageDraw.Draw(base)
        d.rectangle((0, 820, W, H), fill=(26, 30, 24))
        for x in range(0, W, 140):
            d.rectangle((x, 640, x + 26, 820), fill=(70, 55, 40))
        d.rectangle((0, 660, W, 690), fill=(80, 62, 44))
        pisca = 0.0 if (tl % 3.0) < 0.12 else 1.0
        gato(base, W / 2, 470, 1.3, olhos=pisca * C.clamp(tl / 0.8))
        if tl > 2.5:
            placa(base, "CAMADA REFLETORA NO FUNDO DO OLHO", W / 2, 90, 40)
        return base

    def c_inventor(self, t, tl):
        a9, a10, a11 = self.lt(9, t), self.lt(10, t), self.lt(11, t)
        if a10 < 0:
            base = Image.new("RGBA", (W, H), (34, 38, 48, 255))
            d = ImageDraw.Draw(base)
            # cartão do inventor (silhueta genérica, sem foto)
            d.rounded_rectangle((260, 220, 760, 820), 30, fill=(230, 220, 200))
            d.ellipse((410, 300, 610, 500), fill=(80, 80, 90))
            d.rounded_rectangle((350, 500, 670, 760), 90, fill=(80, 80, 90))
            C.texto_c(base, "PERCY SHAW", 1250, 380, 90, AMARELO)
            C.texto_c(base, "Halifax, Inglaterra", 1250, 480, 46, C.BRANCO, extra=False)
            C.texto_c(base, "1890 – 1976", 1250, 550, 46, C.BRANCO, extra=False)
            if a9 > 3:
                placa(base, "CONSERTAVA RUAS", 1250, 650, 48)
            return base
        base = estrada_noite().copy()
        d = ImageDraw.Draw(base)
        # neblina
        lay = Image.new("RGBA", (W, H), (200, 200, 210, 70))
        base.alpha_composite(lay)
        if a11 < 0:
            # trilhos do bonde brilhando + gato na cerca
            for xt in (-0.8, 0.8):
                d.line([persp(xt, 3), persp(xt, 200)], fill=(230, 230, 200), width=5)
            for x in range(1300, W, 90):
                d.rectangle((x, 470, x + 16, 600), fill=(70, 55, 40))
            d.rectangle((1300, 490, W, 506), fill=(80, 62, 44))
            gato(base, 1560, 420, 0.55, olhos=C.clamp((a10 - 1.0) / 0.6))
            facho(base, 50)
        else:
            ano(base, "1934" if a11 < 3.5 else "1935")
            placa(base, "PATENTE" if a11 < 3.5 else "FÁBRICA", W / 2, 140, 64)
            for k in range(16):
                z = 3 + k * 6
                x, y = persp(0, z)
                r = 900 * 0.12 / z
                brilho(base, x, y, r * 0.9, LUZ, C.clamp((a11 - 0.4 - k * 0.12) / 0.3))
        return base

    def c_limpeza(self, t, tl):
        a12, a13, a14 = self.lt(12, t), self.lt(13, t), self.lt(14, t)
        base = Image.new("RGBA", (W, H), (34, 38, 48, 255))
        d = ImageDraw.Draw(base)
        cx, cy = W / 2, 640
        # asfalto em corte e caixa de ferro
        d.rectangle((0, cy, W, H), fill=(60, 60, 66))
        d.rectangle((cx - 320, cy - 10, cx + 320, cy + 220), fill=(80, 84, 92), outline=(40, 40, 46), width=6)
        d.rectangle((cx - 280, cy + 20, cx + 280, cy + 200), fill=(40, 42, 48))
        # pneu passando (só nas falas 13)
        aperta = 0.0
        if a13 > 0.8:
            ph = ((a13 - 0.8) / 2.4) % 1.0
            px = -400 + (W + 800) * ph
            aperta = C.clamp(1 - abs(px - cx) / 300)
            d.ellipse((px - 260, cy - 520 + aperta * 60, px + 260, cy + aperta * 60), fill=(22, 22, 24),
                      outline=(60, 60, 60), width=10)
            d.ellipse((px - 110, cy - 370 + aperta * 60, px + 110, cy - 150 + aperta * 60), fill=(140, 140, 150))
        dy = aperta * 110
        # cúpula de borracha com lentes
        d.chord((cx - 220, cy - 140 + dy, cx + 220, cy + 140 + dy), 180, 360, fill=(235, 235, 235),
                outline=(150, 150, 150), width=4)
        d.rectangle((cx - 220, cy + dy, cx + 220, cy + 90 + dy), fill=(235, 235, 235))
        for s in (-1, 1):
            lx = cx + s * 120
            d.ellipse((lx - 34, cy - 60 + dy, lx + 34, cy + dy), fill=(255, 245, 190), outline=(120, 120, 120), width=3)
        # aba limpadora (fica parada no alto da caixa)
        d.rectangle((cx - 300, cy - 8, cx - 220, cy + 8), fill=(20, 20, 20))
        d.rectangle((cx + 220, cy - 8, cx + 300, cy + 8), fill=(20, 20, 20))
        if a13 > 0.5:
            placa(base, "BORRACHA AFUNDA · ABA LIMPA A LENTE", W / 2, 90, 40)
        if a14 > 0:
            # pocinho de água
            d.rectangle((cx - 160, cy + 120, cx + 160, cy + 180), fill=(70, 140, 220))
            placa(base, "ÁGUA DA CHUVA LAVA AS LENTES", W / 2, 180, 40, AZUL)
        if a13 < 0:
            placa(base, "O SEGREDO: LIMPEZA", W / 2, 90, 50)
        return base

    def c_guerra(self, t, tl):
        a16 = self.lt(16, t)
        base = estrada_noite().copy()
        d = ImageDraw.Draw(base)
        # cidade apagada
        rng = np.random.default_rng(7)
        x = 0
        while x < W:
            w = int(rng.integers(80, 180))
            h = int(rng.integers(60, 220))
            d.rectangle((x, HZ - h, x + w, HZ), fill=(16, 18, 30))
            x += w + 6
        for k in range(40):
            z = 2.5 + ((k * 6 - tl * 10) % 240)
            xx, yy = persp(0, z)
            r = 900 * 0.12 / z
            brilho(base, xx, yy, r * 0.9, LUZ, C.clamp((90 - z) / 40) if z < 90 else 0)
        facho(base, 25)
        ano(base, "1939–1945")
        if a16 > 0:
            n = int(40000 * C.ease_out(a16 / 2.5))
            placa(base, f"{n:,}".replace(",", ".") + " POR SEMANA", W / 2, 140, 60)
        return base

    def c_brasil(self, t, tl):
        a18, a19 = self.lt(18, t), self.lt(19, t)
        base = Image.new("RGBA", (W, H), (60, 110, 60, 255))
        d = ImageDraw.Draw(base)
        if a18 < 0:
            # tacha em corte, colada em cima do asfalto
            d.rectangle((0, 640, W, H), fill=ASF)
            d.polygon([(760, 640), (820, 560), (1100, 560), (1160, 640)], fill=(235, 235, 235),
                      outline=(150, 150, 150))
            d.polygon([(770, 630), (815, 572), (860, 572), (840, 630)], fill=AMARELO)
            C.texto_c(base, "TACHA", W / 2, 420, 90, AMARELO)
            C.texto_c(base, "colada em cima do asfalto", W / 2, 500, 40, C.BRANCO, extra=False)
            return base
        # duas estradas vistas de cima
        y1 = estrada_cima(base, 140, 460, 2, (240, 240, 240))
        y2 = estrada_cima(base, 600, 920, 2, AMARELO)
        for x in range(60, W, 240):
            brilho(base, x + 30, y1, 9, (255, 255, 255), 1.0)
            brilho(base, x + 30, y2, 9, AMARELO, 1.0)
        # carros
        mv = (tl * 300) % (W + 400)
        for xx in (mv - 200, mv + 500):
            xx = (xx % (W + 400)) - 200
            d.rounded_rectangle((xx, y1 - 110, xx + 180, y1 - 40), 18, fill=(40, 90, 170))
            d.rounded_rectangle((xx + 300, y1 + 40, xx + 480, y1 + 110), 18, fill=(40, 90, 170))
            d.rounded_rectangle((xx, y2 - 110, xx + 180, y2 - 40), 18, fill=(40, 90, 170))
            xr = W - xx - 200
            d.rounded_rectangle((xr, y2 + 40, xr + 180, y2 + 110), 18, fill=(160, 60, 60))
        C.texto_c(base, "BRANCO: SENTIDO ÚNICO", W / 2, 80, 44, C.BRANCO)
        if a19 > -0.5 or a18 > 2.5:
            C.texto_c(base, "AMARELO: MÃO DUPLA", W / 2, 540, 44, AMARELO)
        return base

    def c_final(self, t, tl):
        return self.estrada_viva(t, tl + 3)

    def cta(self, base, tl, texto):
        lay = Image.new("RGBA", (W, H), (0, 0, 0, int(170 * C.clamp(tl / 0.4))))
        base.alpha_composite(lay)
        C.texto_c(base, "Que objeto da rua", W / 2, 470, 80, C.BRANCO, alpha=C.clamp(tl / 0.4))
        C.texto_c(base, "você quer ver explicado?", W / 2, 580, 90, AMARELO, alpha=C.clamp(tl / 0.4))
        C.texto_c(base, "Conta nos comentários", W / 2, 700, 50, C.BRANCO, extra=False,
                  alpha=C.clamp((tl - 0.3) / 0.4))


HOLD = {"gancho": 0.4, "titulo": 2.6, "espelho": 0.5, "retro": 0.5, "gato": 0.5, "inventor": 0.5, "limpeza": 0.5,
        "guerra": 0.5, "brasil": 0.5, "final": 0.8}

EXIBE_OLHO = [("mil novecentos e trinta e quatro", "1934"), ("mil novecentos e trinta", "1930"),
              ("quarenta mil", "40 mil"), ("treze anos", "13 anos")]


def main():
    import subprocess
    import wave
    pasta, saida = Path(sys.argv[1]), sys.argv[2]
    ini = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
    fim = float(sys.argv[4]) if len(sys.argv) > 4 else None
    T.HOLD.clear()
    T.HOLD.update(HOLD)
    C.carrega(pasta)
    C.EXIBE[:0] = EXIBE_OLHO
    nome = "curiosidade_olhodegato"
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
