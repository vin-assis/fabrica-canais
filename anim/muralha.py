"""Vídeo 6: como fizeram a Muralha da China (e por que ela não é uma muralha só).

python muralha.py <pasta> <saida.mp4> [inicio] [fim]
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
VERM = (226, 76, 60)
CEU1, CEU2 = (130, 185, 235), (215, 235, 250)
MONTE1, MONTE2, MONTE3 = (110, 150, 105), (90, 130, 90), (70, 110, 75)
TIJOLO, TIJOLO2 = (176, 150, 118), (140, 118, 92)
TERRA, TERRA2 = (190, 150, 100), (160, 122, 80)
CORES_REINO = [(230, 120, 80), (120, 170, 230), (200, 160, 60), (170, 110, 200), (90, 190, 140)]


def gradiente(c1, c2):
    g = np.linspace(0, 1, H)[:, None, None]
    arr = (np.array(c1)[None, None] * (1 - g) + np.array(c2)[None, None] * g).repeat(W, 1)
    return Image.fromarray(arr.astype(np.uint8)).convert("RGBA")


def crista(x, base=620, amp=1.0, fase=0.0):
    return base - amp * (90 * math.sin(x / 260 + fase) + 55 * math.sin(x / 113 + 1.7 + fase)
                         + 25 * math.sin(x / 57 + 0.4 + fase))


@lru_cache(8)
def paisagem(off_q, por_do_sol=False):
    off = off_q * 4
    im = gradiente((240, 160, 110), (255, 215, 160)) if por_do_sol else gradiente(CEU1, CEU2)
    d = ImageDraw.Draw(im)
    for cor, base, amp, fase, par in ((MONTE1, 520, 0.8, 2.0, 0.3), (MONTE2, 600, 0.9, 0.9, 0.6),
                                      (MONTE3, 700, 1.0, 0.0, 1.0)):
        if por_do_sol:
            cor = tuple(int(c * 0.55) for c in cor)
        pts = [(x, crista(x + off * par, base, amp, fase)) for x in range(-10, W + 20, 10)]
        d.polygon(pts + [(W + 20, H), (-10, H)], fill=cor)
    return im


def muro(base, off, x0=-10, x1=W + 20, frac=1.0, cor=TIJOLO, cor2=TIJOLO2, torres=True, alt=46, larg_base=700,
         tipo="tijolo", alpha=255):
    """Muro seguindo a crista do monte da frente. frac: quanto já foi construído (da esquerda para a direita)."""
    xf = x0 + (x1 - x0) * C.clamp(frac)
    if xf <= x0:
        return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    topo = [(x, crista(x + off, larg_base) - alt) for x in range(int(x0), int(xf) + 1, 6)]
    pe = [(x, crista(x + off, larg_base) + 6) for x in range(int(xf), int(x0) - 1, -6)]
    if len(topo) < 2:
        return
    d.polygon(topo + pe, fill=cor + (alpha,))
    if tipo == "tijolo":
        # ameias
        for x in range(int(x0) - int(x0) % 22, int(xf), 22):
            y = crista(x + off, larg_base) - alt
            d.rectangle((x, y - 14, x + 11, y + 1), fill=cor + (alpha,))
        # linhas de tijolo
        for k in range(1, 4):
            d.line([(x, y + k * alt / 4) for x, y in topo], fill=cor2 + (alpha,), width=2)
        if torres:
            for x in range(int(x0) - int(x0 + off) % 300 + 150, int(xf) - 20, 300):
                y = crista(x + off, larg_base)
                d.rectangle((x - 34, y - alt - 70, x + 34, y + 4), fill=cor + (alpha,), outline=cor2 + (alpha,),
                            width=3)
                for j in range(3):
                    d.rectangle((x - 34 + j * 26, y - alt - 84, x - 34 + j * 26 + 14, y - alt - 70),
                                fill=cor + (alpha,))
                d.rectangle((x - 9, y - alt - 50, x + 9, y - alt - 26), fill=(50, 40, 34, alpha))
    else:
        for k in range(1, 6):
            d.line([(x, y + k * alt / 6) for x, y in topo], fill=cor2 + (alpha,), width=2)
    base.alpha_composite(lay)


def torre_em(off, x, larg_base=700, alt=46):
    y = crista(x + off, larg_base)
    return x, y - alt - 84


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


def fumaca(base, x, y, t, fogo=False):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    if fogo:
        for k in range(3):
            r = 18 + 8 * math.sin(t * 9 + k)
            d.ellipse((x - r, y - r * 1.6 - k * 10, x + r, y + 4), fill=(255, 150 + 40 * k, 40, 230))
    else:
        for k in range(7):
            ph = (t * 0.5 + k / 7) % 1
            r = 14 + 40 * ph
            d.ellipse((x - r + 30 * ph, y - 260 * ph - r, x + r + 30 * ph, y - 260 * ph + r),
                      fill=(235, 235, 235, int(200 * (1 - ph))))
    base.alpha_composite(lay.filter(ImageFilter.GaussianBlur(3)))


def cavaleiro(d, x, y, cor=(40, 34, 30), esc=1.0):
    s = esc
    d.ellipse((x - 40 * s, y - 30 * s, x + 40 * s, y + 4 * s), fill=cor)
    d.polygon([(x + 30 * s, y - 20 * s), (x + 62 * s, y - 46 * s), (x + 70 * s, y - 30 * s), (x + 40 * s, y - 6 * s)],
              fill=cor)
    for dx in (-30, -12, 14, 30):
        d.line((x + dx * s, y, x + dx * s, y + 34 * s), fill=cor, width=int(7 * s))
    d.ellipse((x - 14 * s, y - 70 * s, x + 6 * s, y - 50 * s), fill=cor)
    d.rectangle((x - 12 * s, y - 52 * s, x + 4 * s, y - 24 * s), fill=cor)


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

    def cenario(self, t, vel=60, por_do_sol=False):
        off = t * vel
        base = paisagem(int(off / 4) % 100000, por_do_sol).copy()
        return base, int(off / 4) * 4 * 1.0

    # ---- cenas ----
    def c_gancho(self, t, tl):
        a1 = self.lt(1, t)
        base = Image.new("RGBA", (W, H), (30, 34, 44, 255))
        d = ImageDraw.Draw(base)
        if a1 < 0:
            k1 = C.ease_out((tl - 0.5) / 2.0)
            k2 = C.ease_out((tl - 2.8) / 2.5)
            d.rounded_rectangle((160, 380, 160 + 1300 * k1 + 1, 470), 20, fill=(120, 170, 230))
            d.text((170, 320), "São Paulo até Tóquio", font=C.fonte(44, True), fill=(255, 255, 255))
            d.rounded_rectangle((160, 620, 160 + 1520 * k2 + 1, 710), 20, fill=TIJOLO)
            if k2 > 0:
                d.text((170, 560), "Muralha da China", font=C.fonte(44, True), fill=AMARELO)
            if k2 > 0.9:
                C.texto_c(base, "21.196 km", 1450, 780, 70, AMARELO)
        else:
            # a barra quebra em pedaços de cores diferentes
            k = C.ease_out(a1 / 1.5)
            x = 160
            rng = np.random.default_rng(2)
            for i in range(12):
                w = 1520 / 12
                dy = (rng.random() - 0.5) * 300 * k
                cor = CORES_REINO[i % 5]
                d.rounded_rectangle((x + 6 * k, 620 + dy, x + w - 6 * k, 710 + dy), 14, fill=cor)
                x += w
            if a1 > 2:
                C.texto_c(base, "NÃO É UMA SÓ", W / 2, 300, 100, AMARELO)
        return base

    def c_titulo(self, t, tl):
        base = Image.new("RGBA", (W, H), C.PRETO + (255,))
        k = max(0.05, C.back_out(tl / 0.6))
        C.texto_c(base, "Como fizeram a", W / 2, 380, int(80 * k), C.BRANCO)
        C.texto_c(base, "MURALHA DA CHINA", W / 2, 520, int(120 * k), AMARELO)
        return base

    def c_reinos(self, t, tl):
        a4, a5, a6 = self.lt(2, t), self.lt(3, t), self.lt(4, t)
        base, off = self.cenario(t, 30)
        if a5 < 0:
            # pedaços de muro de reinos diferentes
            for i in range(5):
                x0 = 60 + i * 380
                muro(base, off, x0, x0 + 260, (tl - 0.6 - i * 0.4) / 0.8, CORES_REINO[i],
                     tuple(int(c * 0.7) for c in CORES_REINO[i]), torres=False, alt=30, tipo="terra")
            ano(base, "séc. VII a.C.")
        else:
            k = C.ease_out(a5 / 3.0)
            for i in range(5):
                x0 = 60 + i * 380
                muro(base, off, x0, x0 + 260 + 120 * k, 1, CORES_REINO[i] if k < 0.6 else TERRA,
                     TERRA2, torres=False, alt=30 + 10 * k, tipo="terra")
            ano(base, "~221 a.C.")
            placa(base, "QIN SHI HUANG", W / 2, 120, 54)
            if a6 > 0:
                n = int(300 * C.ease_out(a6 / 2))
                placa(base, f"~{n} MIL TRABALHADORES", W / 2, 230, 48, (255, 255, 255))
        return base

    def c_taipa(self, t, tl):
        a8, a9, a10, a11 = (self.lt(k, t) for k in (5, 6, 7, 8))
        base = Image.new("RGBA", (W, H), (234, 222, 200, 255))
        d = ImageDraw.Draw(base)
        if a10 < 0:
            d.rectangle((0, 900, W, H), fill=(150, 120, 80))
            # fôrma de madeira + camadas socadas
            x0, x1 = 660, 1260
            n = 1 + int(max(0, a9) / 1.4) if a9 > 0 else 1
            n = min(n, 9)
            for k in range(n):
                y = 900 - (k + 1) * 60
                cor = TERRA if k % 2 == 0 else TERRA2
                d.rectangle((x0, y, x1, y + 60), fill=cor)
            yt = 900 - n * 60
            d.rectangle((x0 - 40, yt - 120, x0, 900), fill=(120, 80, 45))
            d.rectangle((x1, yt - 120, x1 + 40, 900), fill=(120, 80, 45))
            # pilão
            if a9 > 0:
                bat = abs(math.sin(t * 7)) * 120
                px = x0 + 150 + 300 * ((t * 0.3) % 1)
                d.rectangle((px - 10, yt - 340 - bat, px + 10, yt - 60 - bat), fill=(110, 75, 40))
                d.rectangle((px - 40, yt - 60 - bat, px + 40, yt - bat), fill=(90, 60, 35))
            C.texto_c(base, "TERRA SOCADA", W / 2, 140, 90, (90, 60, 35))
        elif a11 < 0:
            # casa de taipa no Brasil
            d.rectangle((0, 860, W, H), fill=(120, 150, 90))
            d.rectangle((560, 520, 1360, 860), fill=(240, 232, 214), outline=(150, 130, 100), width=6)
            d.polygon([(520, 530), (960, 330), (1400, 530)], fill=(170, 80, 50))
            for x in (650, 1150):
                d.rectangle((x, 620, x + 120, 740), fill=(60, 110, 160), outline=(110, 80, 50), width=6)
            d.rectangle((900, 660, 1020, 860), fill=(110, 70, 40))
            C.texto_c(base, "TAIPA DE PILÃO", W / 2, 140, 90, (90, 60, 35))
            C.texto_c(base, "a mesma técnica no Brasil", W / 2, 240, 46, (90, 60, 35), extra=False)
        else:
            # erosão
            d.rectangle((0, 900, W, H), fill=(150, 120, 80))
            k = C.ease_out(a11 / 4)
            alt = 540 * (1 - 0.6 * k)
            pts = [(660, 900), (660, 900 - alt * 0.9)]
            for x in range(660, 1261, 30):
                pts.append((x, 900 - alt + 40 * math.sin(x / 37) * k + 30 * k))
            pts += [(1260, 900 - alt * 0.8), (1260, 900)]
            d.polygon(pts, fill=TERRA)
            rng = np.random.default_rng(int(t * 30))
            for _ in range(80):
                x, y = rng.integers(0, W), rng.integers(0, 880)
                d.line((x, y, x - 10, y + 40), fill=(100, 140, 200), width=3)
            C.texto_c(base, "CHUVA E VENTO", W / 2, 140, 80, (90, 60, 35))
        return base

    def c_ming(self, t, tl):
        a13, a14, a15 = self.lt(9, t), self.lt(10, t), self.lt(11, t)
        base, off = self.cenario(t, 55)
        muro(base, off, frac=C.ease_out(tl / 2.5) if a13 < 0 else 1)
        if a13 < 0:
            ano(base, "1368–1644")
            placa(base, "DINASTIA MING", W / 2, 120, 60)
        d = ImageDraw.Draw(base)
        if a14 > 0 and a15 < 0:
            for k in range(4):
                x = (120 + k * 150 + tl * 40) % 700
                cavaleiro(d, x, 330 + 30 * (k % 2), esc=0.8)
            placa(base, "MONGÓIS", 300, 140, 46, VERM)
        if a15 > 0:
            # sinais passando de torre em torre
            xs = [x for x in range(-10 - int(-10 + off) % 300 + 150, W, 300) if 60 < x < W - 60]
            noite = a15 > 3.5
            if noite:
                lay = Image.new("RGBA", (W, H), (10, 12, 40, 150))
                base.alpha_composite(lay)
            for j, x in enumerate(xs):
                if a15 - (0 if not noite else 3.5) > 0.6 * j:
                    tx, ty = torre_em(off, x)
                    fumaca(base, tx, ty, t, fogo=noite)
            placa(base, "FOGO À NOITE" if noite else "FUMAÇA DE DIA", W / 2, 120, 54)
        return base

    def c_arroz(self, t, tl):
        a17 = self.lt(13, t)
        base = Image.new("RGBA", (W, H), (40, 44, 54, 255))
        d = ImageDraw.Draw(base)
        if a17 < 0:
            # tigela de arroz
            d.chord((760, 380, 1160, 780), 0, 180, fill=(200, 60, 50))
            d.ellipse((770, 520, 1150, 640), fill=(250, 250, 245))
            rng = np.random.default_rng(1)
            for _ in range(120):
                x = rng.integers(800, 1120)
                y = rng.integers(500, 600)
                d.ellipse((x - 9, y - 4, x + 9, y + 4), fill=(255, 255, 255), outline=(220, 220, 210))
            C.texto_c(base, "ARROZ?", W / 2, 240, 110, AMARELO)
        else:
            # tijolos e argamassa
            for r in range(6):
                for c in range(-1, 9):
                    x = 80 + c * 230 + (115 if r % 2 else 0)
                    y = 300 + r * 100
                    d.rectangle((x, y, x + 210, y + 82), fill=TIJOLO, outline=TIJOLO2, width=3)
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            dl = ImageDraw.Draw(lay)
            for r in range(7):
                y = 300 + r * 100 - 14
                dl.rectangle((0, y, W, y + 14), fill=(245, 242, 230, 255))
            base.alpha_composite(lay)
            placa(base, "ARROZ GRUDENTO + CAL", W / 2, 110, 60)
            if a17 > 3:
                placa(base, "MAIS FIRME · AGUENTA ÁGUA", W / 2, 920, 48, (255, 255, 255))
        return base

    def c_medida(self, t, tl):
        a19, a20 = self.lt(14, t), self.lt(15, t)
        base = Image.new("RGBA", (W, H), (30, 34, 44, 255))
        d = ImageDraw.Draw(base)
        ano(base, "2012")
        if a20 < 0:
            C.texto_c(base, "MEDIÇÃO DE 5 ANOS", W / 2, 300, 80, C.BRANCO)
            C.texto_c(base, "todas as muralhas, todas as épocas", W / 2, 400, 46, C.BRANCO, extra=False)
            n = int(21196 * C.ease_out((a19 - 2) / 3))
        else:
            n = 21196
        C.texto_c(base, f"{max(0, n):,}".replace(",", ".") + " km", W / 2, 600, 150, AMARELO)
        if a20 > 2:
            k = C.ease_out((a20 - 2) / 1.0)
            d.rounded_rectangle((200, 800, 1720, 880), 20, fill=(90, 90, 100))
            d.rounded_rectangle((200, 800, 200 + 1520 * 0.417 * k + 1, 880), 20, fill=TIJOLO)
            if k > 0.9:
                d.text((210, 890), "MING: ~8.800 km", font=C.fonte(44, True), fill=TIJOLO)
        return base

    def c_espaco(self, t, tl):
        a22, a23 = self.lt(16, t), self.lt(17, t)
        base = Image.new("RGBA", (W, H), (4, 6, 16, 255))
        d = ImageDraw.Draw(base)
        rng = np.random.default_rng(9)
        for _ in range(200):
            x, y = rng.integers(0, W), rng.integers(0, H)
            d.point((x, y), fill=(230, 230, 255))
        d.ellipse((-900, 520, W + 900, 3200), fill=(70, 110, 80))
        d.ellipse((-900, 520, W + 900, 3200), outline=(120, 170, 255), width=18)
        # muralha: uma linha finíssima, quase da cor do chão
        pts = [(x, 760 + 40 * math.sin(x / 300)) for x in range(300, 1600, 20)]
        d.line(pts, fill=(78, 116, 84), width=2)
        if a22 > 1:
            C.texto_c(base, "COMPRIDA, MAS ESTREITA", W / 2, 180, 70, C.BRANCO)
            C.texto_c(base, "e da cor do chão", W / 2, 270, 46, C.BRANCO, extra=False)
        if a23 > 0:
            placa(base, "YANG LIWEI: NÃO VIU", W / 2, 380, 56)
        return base

    def c_hoje(self, t, tl):
        base, off = self.cenario(t, 25)
        muro(base, off)
        d = ImageDraw.Draw(base)
        # trechos desmoronados
        for x in (300, 760, 1240, 1640):
            y = crista(x + off, 700)
            d.polygon([(x - 90, y - 50), (x - 40, y - 10), (x + 30, y - 30), (x + 90, y - 50), (x + 90, y + 8),
                       (x - 90, y + 8)], fill=MONTE3)
        k = C.ease_out(tl / 2)
        cx, cy, r = W / 2, 260, 130
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(80, 80, 90))
        d.pieslice((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * 0.082 * k, fill=AMARELO)
        C.texto_c(base, "~8% INTEIRA", cx, cy + r + 60, 60, C.BRANCO)
        return base

    def c_final(self, t, tl):
        base, off = self.cenario(t, 70, por_do_sol=True)
        muro(base, off, cor=(150, 110, 80), cor2=(110, 80, 60))
        return base

    def cta(self, base, tl, texto):
        lay = Image.new("RGBA", (W, H), (0, 0, 0, int(170 * C.clamp(tl / 0.4))))
        base.alpha_composite(lay)
        C.texto_c(base, "Qual obra gigante", W / 2, 470, 80, C.BRANCO, alpha=C.clamp(tl / 0.4))
        C.texto_c(base, "você quer ver aqui?", W / 2, 580, 96, AMARELO, alpha=C.clamp(tl / 0.4))
        C.texto_c(base, "Conta nos comentários", W / 2, 700, 50, C.BRANCO, extra=False,
                  alpha=C.clamp((tl - 0.3) / 0.4))


HOLD = {"gancho": 0.4, "titulo": 2.6, "reinos": 0.5, "taipa": 0.5, "ming": 0.5, "arroz": 0.5, "medida": 0.5,
        "espaco": 0.5, "hoje": 0.5, "final": 0.8}

EXIBE_MURALHA = [("vinte e um mil cento e noventa e seis", "21.196"), ("mil trezentos e sessenta e oito", "1368"),
                 ("mil seiscentos e quarenta e quatro", "1644"), ("duzentos e vinte e um", "221"),
                 ("trezentos mil", "300 mil"), ("dois mil e doze", "2012"), ("oito mil e oitocentos", "8.800"),
                 ("oito por cento", "8%"), ("dois mil anos", "2 mil anos")]


def main():
    import subprocess
    import wave
    pasta, saida = Path(sys.argv[1]), sys.argv[2]
    ini = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
    fim = float(sys.argv[4]) if len(sys.argv) > 4 else None
    T.HOLD.clear()
    T.HOLD.update(HOLD)
    C.carrega(pasta)
    C.EXIBE[:0] = EXIBE_MURALHA
    nome = "curiosidade_muralha"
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
