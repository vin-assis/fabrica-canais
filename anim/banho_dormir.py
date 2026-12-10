"""Clipes "Hora do Banho" e "Hora de Dormir" (Turma do Dico). Reaproveita o motor do clipe Pão da Vovó.

python banho_dormir.py banho|dormir <pasta_assets> <saida.mp4> [inicio] [fim]
"""
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
import cresci_ep as C  # noqa: E402
import dico_tema as D  # noqa: E402
import pao_vovo as PV  # noqa: E402

W, H = D.W, D.H
AMARELO, AZUL, ROSA, VERDE = D.AMARELO, D.AZUL, D.ROSA, D.VERDE
VERM = PV.VERM
NOITE = (25, 30, 70)

LETRA_BANHO = """Splash! Splash! É hora do banho!
Abre o chuveiro, a água chegou,
o Dico tira a roupa e já pulou!
Sabonete na mão, escorrega pra lá,
a espuma sobe, vamos esfregar!
Esfrega, esfrega, chuá, chuá, chuá!
Bolha de sabão, plim, plim, plá!
Atrás da orelha, no pé e no nariz,
banho tomado, o Dico é feliz!
O papai chamou: "Lava o cabelo!"
Xampu na cabeça, parece um novelo!
O patinho amarelo nadou, nadou,
e a Lili na porta: "Agora eu vou!"
Esfrega, esfrega, chuá, chuá, chuá!
Bolha de sabão, plim, plim, plá!
Atrás da orelha, no pé e no nariz,
banho tomado, o Dico é feliz!
Fecha a torneira... pinga, pinga, pinga...
A toalha vem... enrola, enrola...
Um, dois, três...
Cheirosinho!
Esfrega, esfrega, chuá, chuá, chuá!
Bolha de sabão, plim, plim, plá!
Atrás da orelha, no pé e no nariz,
banho tomado, o Dico é feliz!
Cabelo penteado, roupinha trocada,
o Dico tá limpinho pra brincadeira!"""

LETRA_DORMIR = """Uaaaah! O Dico bocejou!
A lua subiu, o céu escureceu,
o Dico escovou os dentes e correu!
Pijama de estrela, travesseiro no lugar,
a mamãe vem contar história pra sonhar!
Nana, nana, zzz, zzz, zzz,
fecha o olhinho, a noite é assim!
Conta carneirinho, um, dois, três,
dorme, Dico, chegou a sua vez!
O vovô contou do tempo de criança,
a vovó cantou uma música mansa,
a Lili já dorme abraçada no ursinho,
e o Dico boceja bem devagarzinho.
Nana, nana, zzz, zzz, zzz,
fecha o olhinho, a noite é assim!
Conta carneirinho, um, dois, três,
dorme, Dico, chegou a sua vez!
Shhh... a casa dormiu...
Só o grilo cantou: cri, cri, cri...
Uma estrela piscou: plim!
Nana, nana, zzz, zzz, zzz,
fecha o olhinho, a noite é assim!"""


# ---------- desenhos ----------
def bolhas(base, t, n=26, semente=3, area=(0, 0, W, H)):
    rng = np.random.default_rng(semente)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    x0, y0, x1, y1 = area
    for k in range(n):
        x = rng.uniform(x0, x1) + 30 * math.sin(t * 1.5 + k)
        vel = rng.uniform(70, 160)
        y = y1 - ((rng.uniform(0, y1 - y0) + t * vel) % (y1 - y0 + 100))
        r = rng.uniform(18, 46)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(200, 235, 255, 90), outline=(255, 255, 255, 230), width=4)
        d.ellipse((x - r * 0.5, y - r * 0.6, x - r * 0.15, y - r * 0.25), fill=(255, 255, 255, 220))
    base.alpha_composite(lay)


def chuveiro(base, x, t, forte=1.0):
    d = ImageDraw.Draw(base)
    d.rectangle((x - 12, 0, x + 12, 140), fill=(180, 185, 195))
    d.chord((x - 90, 110, x + 90, 210), 180, 360, fill=(200, 205, 215))
    for k in range(16):
        ph = (t * 2.2 + k / 16) % 1
        xx = x - 80 + k * 10 + 40 * ph * (k - 8) / 8
        y = 160 + 700 * ph
        d.line((xx, y, xx, y + 40), fill=(140, 200, 255), width=5)


def banheira(base, cx, by):
    d = ImageDraw.Draw(base)
    d.rounded_rectangle((cx - 460, by - 300, cx + 460, by), 80, fill=(250, 250, 252), outline=(170, 180, 195), width=8)
    d.rectangle((cx - 440, by - 300, cx + 440, by - 270), fill=(140, 200, 255))


def patinho(base, x, y, esc=1.0):
    d = ImageDraw.Draw(base)
    s = esc
    d.ellipse((x - 70 * s, y - 40 * s, x + 70 * s, y + 40 * s), fill=(255, 210, 40))
    d.ellipse((x + 10 * s, y - 100 * s, x + 80 * s, y - 30 * s), fill=(255, 210, 40))
    d.polygon([(x + 76 * s, y - 70 * s), (x + 116 * s, y - 60 * s), (x + 76 * s, y - 50 * s)], fill=(255, 130, 30))
    d.ellipse((x + 48 * s, y - 80 * s, x + 60 * s, y - 68 * s), fill=(30, 30, 30))


def espuma_cabeca(base, cx, cy, k=1.0):
    d = ImageDraw.Draw(base)
    for dx, dy, r in ((-90, 10, 60), (-30, -30, 70), (40, -20, 66), (95, 20, 55), (0, 30, 60)):
        rr = r * k
        d.ellipse((cx + dx * k - rr, cy + dy * k - rr, cx + dx * k + rr, cy + dy * k + rr), fill=(255, 255, 255),
                  outline=(210, 225, 240), width=3)


def toalha(base, cx, by, k):
    if k <= 0:
        return
    d = ImageDraw.Draw(base)
    h = 300 * k
    d.rounded_rectangle((cx - 210, by - 120 - h, cx + 210, by - 120), 40, fill=(120, 200, 190))
    for j in range(0, int(h), 50):
        d.line((cx - 200, by - 130 - j, cx + 200, by - 130 - j), fill=(100, 175, 165), width=6)


def gotas(base, x, y, t):
    d = ImageDraw.Draw(base)
    for k in range(3):
        ph = (t * 1.2 + k / 3) % 1
        yy = y + 260 * ph
        d.ellipse((x - 14, yy - 22, x + 14, yy + 14), fill=(120, 190, 255))


def ceu_noite(t, lua=1.0):
    im = Image.new("RGBA", (W, H), NOITE + (255,))
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(11)
    for k in range(90):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        r = 2 + 3 * abs(math.sin(t * 2 + k))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 250, 210))
    if lua > 0:
        y = 900 - 640 * C.ease_out(lua)
        d.ellipse((1500 - 120, y - 120, 1500 + 120, y + 120), fill=(255, 245, 200))
        d.ellipse((1500 - 60, y - 130, 1500 + 170, y + 100), fill=NOITE)
    return im


def carneiro(base, x, y, esc=1.0):
    d = ImageDraw.Draw(base)
    s = esc
    for dx, dy in ((-50, 0), (0, -25), (50, 0), (-25, 25), (25, 25), (0, 10)):
        d.ellipse((x + dx * s - 50 * s, y + dy * s - 45 * s, x + dx * s + 50 * s, y + dy * s + 45 * s), fill=(250, 250, 250))
    d.ellipse((x + 70 * s, y - 40 * s, x + 130 * s, y + 20 * s), fill=(60, 60, 70))
    for dx in (-40, 30):
        d.rectangle((x + dx * s, y + 50 * s, x + dx * s + 14 * s, y + 100 * s), fill=(60, 60, 70))


def ursinho(base, x, y, esc=1.0):
    d = ImageDraw.Draw(base)
    s = esc
    cor = (170, 110, 60)
    for dx in (-45, 45):
        d.ellipse((x + dx * s - 22 * s, y - 95 * s, x + dx * s + 22 * s, y - 51 * s), fill=cor)
    d.ellipse((x - 60 * s, y - 90 * s, x + 60 * s, y + 10 * s), fill=cor)
    d.ellipse((x - 70 * s, y, x + 70 * s, y + 130 * s), fill=cor)
    d.ellipse((x - 22 * s, y - 40 * s, x + 22 * s, y - 10 * s), fill=(230, 190, 150))


def cobertor(base, cx, by, k=1.0):
    """Coberta azul de estrelas puxada até o peito: faixa da largura toda com a borda de cima ondulada."""
    d = ImageDraw.Draw(base)
    topo = by - 330 * k
    pts = [(x, topo + 18 * math.sin(x / 70)) for x in range(-20, W + 40, 20)]
    d.polygon(pts + [(W + 40, H), (-20, H)], fill=(90, 120, 210))
    d.line(pts, fill=(140, 165, 235), width=14)
    rng = np.random.default_rng(2)
    for _ in range(22):
        x = rng.uniform(40, W - 40)
        y = rng.uniform(topo + 60, H - 30)
        r = 14
        d.polygon([(x, y - r), (x + r * 0.35, y - r * 0.3), (x + r, y), (x + r * 0.35, y + r * 0.3), (x, y + r),
                   (x - r * 0.35, y + r * 0.3), (x - r, y), (x - r * 0.35, y - r * 0.3)], fill=(255, 220, 90))


def escova(base, x, y, t):
    d = ImageDraw.Draw(base)
    a = math.sin(t * 14) * 25
    d.rounded_rectangle((x - 20 + a, y - 140, x + 20 + a, y + 60), 14, fill=(80, 170, 240))
    d.rectangle((x - 26 + a, y - 200, x + 26 + a, y - 140), fill=(255, 255, 255))


# ---------- clipes ----------
class Banho(PV.Clipe):
    def __init__(self, palavras):
        self.ouvidas = palavras
        self.linhas, self.pal = D.alinha(palavras, LETRA_BANHO)
        tp = self.t_pal
        m = {}
        m["abre"] = tp("abre")
        m["pulou"] = tp("dico", m["abre"])
        m["sabonete"] = tp("sabonete", m["abre"])
        m["espuma"] = tp("espuma", m["sabonete"])
        m["refrao1"] = tp("esfrega", m["espuma"]) - 0.4
        m["papai"] = tp("papai", m["refrao1"]) - 0.4
        m["xampu"] = tp("xampu", m["papai"])
        m["patinho"] = tp("patinho", m["xampu"])
        m["lili"] = tp("lili", m["patinho"])
        m["refrao2"] = max(tp("esfrega", m["lili"]) - 0.4, m["lili"] + 2.0)
        m["ponte"] = tp("fecha", m["refrao2"]) - 0.4
        m["toalha"] = tp("toalha", m["ponte"])
        m["um"] = tp("um,", m["toalha"])
        m["cheiroso"] = tp("cheirosinho", m["um"])
        m["refrao3"] = max(tp("esfrega", m["cheiroso"]) - 0.4, m["cheiroso"] + 0.7)
        m["final"] = tp("cabelo", m["refrao3"] + 6)
        m["fim"] = self.pal[-1]["b"] + 0.4
        self.marcas = m
        self.plofs = [w["a"] for w in self.pal if w["w"].lower().startswith(("chuá", "splash"))]
        self.tums = [w["a"] for w in self.pal if w["w"].lower().startswith("plim")]
        self.batem = [w["a"] for w in self.pal if w["w"].lower().startswith("esfrega")][::2]
        print("marcas", m, flush=True)

    def no_refrao(self, t):
        m = self.marcas
        return any(r <= t < f for r, f in ((m["refrao1"], m["papai"]), (m["refrao2"], m["ponte"]),
                                           (m["refrao3"], m["fim"])))

    def onomatopeias(self, base, t):
        for k, tp in enumerate(self.plofs):
            if tp - 0.02 <= t < tp + 0.6:
                kk = C.back_out((t - tp) / 0.18)
                txt = "SPLASH!" if t < self.marcas["abre"] else "CHUÁ!"
                PV.onomato(base, txt, [420, 960, 1500][k % 3], 300 + 60 * (k % 2), kk, [AZUL, (60, 200, 220), ROSA][k % 3],
                           180, rot=(-8, 6, -4)[k % 3])
        for k, tp in enumerate(self.tums):
            if tp - 0.02 <= t < tp + 0.5:
                PV.onomato(base, "PLIM!", [480, 960, 1440][k % 3], 300, C.back_out((t - tp) / 0.15), AMARELO, 190)

    def frame(self, t):
        m = self.marcas
        b = Image.new("RGBA", (W, H))
        if t < m["abre"] - 0.2:
            b.paste(D.fundo("banheiro"))
            bolhas(b, t, 18)
            self.dico(b, t, W / 2, 1010, 640)
            self.onomatopeias(b, t)
            if t > m["abre"] - 3.2:
                k = C.back_out((t - m["abre"] + 3.2) / 0.5)
                C.texto_c(b, "Turma do Dico", W / 2, 150, int(110 * max(0.05, k)), AMARELO, stroke=10,
                          stroke_cor=(60, 40, 90))
                C.texto_c(b, "Hora do Banho", W / 2, 290, int(90 * max(0.05, k)), (255, 255, 255), stroke=10,
                          stroke_cor=(40, 90, 160))
        elif t < m["refrao1"]:
            b.paste(D.fundo("banheiro"))
            if t < m["sabonete"] - 0.1:
                chuveiro(b, W / 2 + 60, t)
                if t >= m["pulou"] - 0.2:
                    g = C.ease_out((t - m["pulou"] + 0.2) / 0.5)
                    self.dico(b, t, W / 2, 1010, 640, extra_pulo=140 * math.sin(math.pi * g))
                    PV.onomato(b, "TCHIBUM!", W / 2, 240, C.back_out((t - m["pulou"]) / 0.25), AZUL, 140)
                else:
                    self.dico(b, t, W / 2 - 600 + 600 * C.ease_out((t - m["abre"]) / 1.0), 1010, 640)
            elif t < m["espuma"] - 0.1:
                b.alpha_composite(PV.raios((140, 200, 255), (190, 230, 255), t))
                d = ImageDraw.Draw(b)
                x = W / 2 + 300 * math.sin((t - m["sabonete"]) * 4)
                d.rounded_rectangle((x - 170, 420, x + 170, 640), 60, fill=(255, 170, 200), outline=(220, 120, 160), width=8)
                C.texto_c(b, "SABONETE", W / 2, 160, 100, (255, 255, 255), stroke=10, stroke_cor=(40, 90, 160))
            else:
                self.dico(b, t, W / 2, 1010, 640)
                banheira(b, W / 2, 1060)
                bolhas(b, t, 40, 5, (W / 2 - 500, 300, W / 2 + 500, 900))
        elif t < m["papai"]:
            self.refrao_banho(b, t, m["refrao1"], 0)
        elif t < m["refrao2"]:
            b.paste(D.fundo("banheiro"))
            if t < m["xampu"] - 0.1:
                self.pessoa(b, t, "pai", 660, 400)
                self.dico(b, t, W / 2 + 300, 1010, 640)
                D.balao(b, "Lava o cabelo!", 560, 220, 90, AZUL, C.back_out((t - m["papai"] - 0.4) / 0.3))
            elif t < m["patinho"] - 0.1:
                self.dico(b, t, W / 2, 1300, 1050)
                espuma_cabeca(b, W / 2, 330 - D.pulo(t, 34), C.ease_out((t - m["xampu"]) / 0.8) * 1.8)
            elif t < m["lili"] - 0.1:
                b.alpha_composite(PV.raios((140, 200, 255), (190, 230, 255), t))
                banheira(b, W / 2, 1060)
                patinho(b, W / 2 + 320 * math.sin((t - m["patinho"]) * 1.6), 770 + 10 * math.sin(t * 5), 1.6)
                bolhas(b, t, 20, 7)
            else:
                self.pessoa(b, t, "lili", 500, 380)
                self.dico(b, t, W / 2 + 350, 1010, 640)
                D.balao(b, "Agora eu vou!", 520, 260, 90, ROSA, C.back_out((t - m["lili"] - 0.6) / 0.3))
        elif t < m["ponte"]:
            self.refrao_banho(b, t, m["refrao2"], 1)
        elif t < m["refrao3"]:
            b.paste(D.fundo("banheiro"))
            if t < m["toalha"] - 0.1:
                d = ImageDraw.Draw(b)
                d.rectangle((W / 2 - 30, 0, W / 2 + 30, 260), fill=(180, 185, 195))
                d.rounded_rectangle((W / 2 - 80, 240, W / 2 + 80, 300), 20, fill=(200, 205, 215))
                gotas(b, W / 2, 320, t)
                for k, w in enumerate([w for w in self.pal if w["w"].lower().startswith("pinga")]):
                    if w["a"] <= t:
                        PV.onomato(b, "PINGA", 420 + k * 540, 600, C.back_out((t - w["a"]) / 0.2), AZUL, 110)
            elif t < m["cheiroso"] - 0.1:
                self.dico(b, t, W / 2, 1010, 640)
                toalha(b, W / 2, 1010, C.ease_out((t - m["toalha"]) / 1.5))
                tum = m["um"]
                for k, (txt, tt) in enumerate([("1", tum), ("2", self.t_pal("dois", tum)), ("3", self.t_pal("três", tum))]):
                    if tt <= t:
                        PV.onomato(b, txt, 520 + k * 440, 260, C.back_out((t - tt) / 0.25), [AMARELO, AZUL, ROSA][k], 160)
            else:
                b.alpha_composite(PV.raios((255, 205, 40), (255, 235, 140), t))
                self.dico(b, t, W / 2, 1010, 640)
                D.estrelas(b, t, 20, 4)
                PV.onomato(b, "CHEIROSINHO!", W / 2, 200, C.back_out((t - m["cheiroso"]) / 0.3), ROSA, 130)
        elif t < m["fim"]:
            if t < m["final"] - 0.15:
                self.refrao_banho(b, t, m["refrao3"], 2)
            else:
                b.paste(D.fundo("sala"))
                D.estrelas(b, t, 24, 11)
                self.familia(b, t, m["final"] - 0.5)
                self.dico(b, t, W / 2, 1010, 640)
        else:
            b.paste(D.fundo("sala"))
            D.estrelas(b, t, 30, 13)
            self.familia(b, t, m["final"] - 0.5)
            self.dico(b, t, W / 2, 1010, 640)
            k = C.back_out((t - m["fim"]) / 0.6)
            C.texto_c(b, "Turma do Dico", W / 2, 300, int(140 * max(0.05, k)), AMARELO, stroke=12,
                      stroke_cor=(60, 40, 90))
        if t < m["fim"]:
            D.karaoke(b, self.linhas, t)
        return b.convert("RGB")

    def refrao_banho(self, b, t, t0, n):
        cores = [((120, 200, 255), (70, 140, 235)), ((120, 220, 210), (60, 180, 170)), ((240, 110, 160), (255, 160, 200))]
        ta = self.t_pal("atrás", t0)
        tb = self.t_pal("banho", ta)
        if t < ta - 0.1:
            b.alpha_composite(PV.xadrez(*cores[n], t))
            bolhas(b, t, 22, 9 + n)
            self.dico(b, t, W / 2, 1040, 720)
            if n >= 1:
                self.pessoa(b, t, "lili", 430, W / 2 + 470, fase=0.5)
                self.pessoa(b, t, "pai", 600, W / 2 - 480, fase=0.25)
        elif t < tb - 0.1:
            # close no rosto: orelha, pé, nariz
            b.alpha_composite(PV.raios((190, 230, 255), (230, 245, 255), t))
            self.dico(b, t, W / 2, 1650, 1500)
            bolhas(b, t, 14, 2)
        else:
            b.paste(D.fundo("banheiro"))
            D.estrelas(b, t, 14, 9)
            self.dico(b, t, W / 2, 1010, 640)
            PV.onomato(b, "FELIZ!", W / 2, 220, C.back_out((t - tb - 0.6) / 0.3), AMARELO, 130)
        self.onomatopeias(b, t)


class Dormir(PV.Clipe):
    def __init__(self, palavras):
        self.ouvidas = palavras
        self.linhas, self.pal = D.alinha(palavras, LETRA_DORMIR)
        tp = self.t_pal
        m = {}
        m["lua"] = tp("lua")
        m["escova"] = tp("escovou", m["lua"])
        m["pijama"] = tp("pijama", m["escova"])
        m["mamae"] = tp("mamãe", m["pijama"])
        m["refrao1"] = tp("nana", m["mamae"]) - 0.4
        m["vovo"] = tp("vovô", m["refrao1"]) - 0.4
        m["vovoh"] = tp("vovó", m["vovo"] + 1)
        m["lili"] = tp("lili", m["vovoh"])
        m["boceja"] = tp("boceja", m["lili"])
        m["refrao2"] = max(tp("nana", m["boceja"]) - 0.4, m["boceja"] + 2.0)
        m["ponte"] = tp("shhh", m["refrao2"]) - 0.4
        m["grilo"] = tp("grilo", m["ponte"])
        m["estrela"] = tp("estrela", m["grilo"])
        m["refrao3"] = max(tp("nana", m["estrela"]) - 0.4, m["estrela"] + 1.5)
        m["boanoite"] = tp("fecha", m["refrao3"] + 2)
        m["fim"] = self.pal[-1]["b"] + 0.6
        self.marcas = m
        self.plofs = [w["a"] for w in self.pal if w["w"].lower().startswith("zzz")]
        self.tums = []
        self.batem = []
        print("marcas", m, flush=True)

    def gesto(self, t):
        f = ((t - D.FASE) / D.BEAT) % 4.0
        sw = math.sin(math.pi * f / 2)
        return dict(braco_e=-25 - 12 * sw, braco_d=25 - 12 * sw, perna_e=0, perna_d=0, cabeca=6 * sw)

    def dico(self, base, t, cx, by, alt=640, esp=False, extra_pulo=0.0, rot=0):
        # pulo bem mais leve na música de ninar
        import rig
        from rosto import rosto
        boca = D.cantando(self.ouvidas, t)
        pisca = (t % 3.7) < 0.12
        q = int(round(boca * 4))
        im, _ = rig.pose("juca", str(D.P / "juca_rig_rgba.png"), alt,
                         rosto_fn=lambda cab, esc: rosto(cab, "dico", q / 4, pisca, esc), **self.gesto(t))
        D.cola(base, im, cx, by - 6 * abs(math.sin(t * 2)) - extra_pulo, 1.0, rot=rot)

    def no_refrao(self, t):
        return False

    def zzz(self, b, t):
        for k, tp in enumerate(self.plofs):
            if tp - 0.02 <= t < tp + 1.4:
                kk = C.ease_out((t - tp) / 0.4)
                PV.onomato(b, "Z", 1250 + k % 3 * 110, 420 - (k % 3) * 90 - 60 * (t - tp), kk, (200, 210, 255),
                           110 + 20 * (k % 3))

    def quarto(self, b, escuro=120):
        b.paste(D.fundo("quarto_dico"))
        b.alpha_composite(Image.new("RGBA", (W, H), (20, 20, 60, escuro)))

    def frame(self, t):
        m = self.marcas
        b = Image.new("RGBA", (W, H))
        if t < m["lua"] - 0.2:
            self.quarto(b, 60)
            self.dico(b, t, W / 2, 1010, 640)
            if t > 0.3:
                D.balao(b, "Uaaaah!", W / 2 + 360, 300, 110, (120, 90, 200), C.back_out((t - 0.3) / 0.4))
            if t > m["lua"] - 3.5:
                k = C.back_out((t - m["lua"] + 3.5) / 0.5)
                C.texto_c(b, "Turma do Dico", W / 2, 150, int(110 * max(0.05, k)), AMARELO, stroke=10,
                          stroke_cor=(60, 40, 90))
        elif t < m["refrao1"]:
            if t < m["escova"] - 0.1:
                b.alpha_composite(ceu_noite(t, C.clamp((t - m["lua"]) / 3)))
            elif t < m["pijama"] - 0.1:
                b.paste(D.fundo("banheiro"))
                self.dico(b, t, W / 2 - 150, 1010, 640)
                escova(b, W / 2 + 40, 470, t)
            elif t < m["mamae"] - 0.1:
                self.quarto(b, 100)
                self.dico(b, t, W / 2, 1010, 640)
                D.estrelas(b, t, 18, 6)
                PV.onomato(b, "PIJAMA DE ESTRELA", W / 2, 200, C.back_out((t - m["pijama"]) / 0.3), AMARELO, 90)
            else:
                self.quarto(b, 110)
                self.pessoa(b, t, "mae", 640, 480)
                self.dico(b, t, W / 2 + 330, 1010, 600)
                d = ImageDraw.Draw(b)
                d.rounded_rectangle((500, 640, 760, 820), 12, fill=(220, 80, 80))
                d.line((630, 645, 630, 815), fill=(250, 240, 220), width=8)
        elif t < m["vovo"]:
            self.refrao(b, t, m["refrao1"], 0)
        elif t < m["refrao2"]:
            self.quarto(b, 110)
            if t < m["vovoh"] - 0.1:
                self.pessoa(b, t, "avo", 600, 500)
                self.dico(b, t, W / 2 + 330, 1010, 600)
                D.balao(b, "No meu tempo...", 620, 220, 80, (150, 100, 60), C.back_out((t - m["vovo"] - 0.8) / 0.3))
            elif t < m["lili"] - 0.1:
                self.pessoa(b, t, "vovo", 560, 500)
                self.dico(b, t, W / 2 + 330, 1010, 600)
                for k in range(3):
                    PV.onomato(b, "♪" if False else "la", 700 + k * 120, 260 - 30 * k, C.ease_out((t - m["vovoh"] - k * 0.5) / 0.4),
                               ROSA, 70)
            elif t < m["boceja"] - 0.1:
                cobertor(b, W / 2, 1060, 0.7)
                self.pessoa(b, t, "lili", 500, W / 2 - 60, by=860)
                ursinho(b, W / 2 + 120, 700, 1.3)
                cobertor(b, W / 2, 1080, 0.45)
            else:
                self.dico(b, t, W / 2, 1300, 1050)
                D.balao(b, "Uaaaah...", W / 2 + 380, 260, 90, (120, 90, 200), C.back_out((t - m["boceja"]) / 0.4))
        elif t < m["ponte"]:
            self.refrao(b, t, m["refrao2"], 1)
        elif t < m["refrao3"]:
            self.quarto(b, 170)
            if t < m["grilo"] - 0.1:
                cobertor(b, W / 2, 1060)
                C.texto_c(b, "shhh...", W / 2, 300, 110, (200, 210, 255), stroke=8, stroke_cor=(30, 30, 60))
            elif t < m["estrela"] - 0.1:
                d = ImageDraw.Draw(b)
                d.ellipse((W / 2 - 90, 720, W / 2 + 90, 800), fill=(60, 140, 60))
                d.ellipse((W / 2 + 60, 690, W / 2 + 130, 750), fill=(60, 140, 60))
                for k, w in enumerate([w for w in self.pal if w["w"].lower().startswith("cri")]):
                    if w["a"] <= t:
                        PV.onomato(b, "CRI", 600 + k * 360, 420, C.back_out((t - w["a"]) / 0.2), VERDE, 110)
            else:
                b.alpha_composite(ceu_noite(t, 1.0))
                k = C.back_out((t - m["estrela"] - 0.6) / 0.3)
                D.estrelas(b, t, 4, 2)
                PV.onomato(b, "PLIM!", W / 2, 420, k, AMARELO, 180)
        elif t < m["fim"]:
            if t < m["boanoite"] - 0.15:
                self.refrao(b, t, m["refrao3"], 2)
            else:
                self.quarto(b, 170)
                self.dico(b, t, W / 2, 1010, 640)
                cobertor(b, W / 2, 1060)
                C.texto_c(b, "Boa noite, Dico", W / 2, 260, 100, (220, 225, 255), stroke=8, stroke_cor=(30, 30, 60))
        else:
            self.quarto(b, 180)
            self.dico(b, t, W / 2, 1010, 640)
            cobertor(b, W / 2, 1060)
            k = C.back_out((t - m["fim"]) / 0.6)
            C.texto_c(b, "Turma do Dico", W / 2, 300, int(130 * max(0.05, k)), AMARELO, stroke=12,
                      stroke_cor=(60, 40, 90))
        if t < m["fim"]:
            D.karaoke(b, self.linhas, t)
        return b.convert("RGB")

    def refrao(self, b, t, t0, n):
        tc = self.t_pal("conta", t0)
        td = self.t_pal("dorme", tc)
        if t < tc - 0.1:
            b.alpha_composite(ceu_noite(t, 1.0))
            self.dico(b, t, W / 2 - 200, 1040, 700)
            if n >= 1:
                self.pessoa(b, t, "lili", 430, W / 2 + 420, fase=0.5)
            self.zzz(b, t)
        elif t < td - 0.1:
            b.alpha_composite(ceu_noite(t, 1.0))
            d = ImageDraw.Draw(b)
            d.rectangle((W / 2 - 40, 760, W / 2 + 40, 900), fill=(150, 110, 70))
            d.rectangle((0, 900, W, H), fill=(40, 70, 50))
            tu = self.t_pal("um", tc)
            for k, (txt, tt) in enumerate([("1", tu), ("2", self.t_pal("dois", tu)), ("3", self.t_pal("três", tu))]):
                if tt <= t < tt + 1.2:
                    u = (t - tt) / 1.0
                    x = 300 + 1300 * u
                    y = 830 - 260 * math.sin(math.pi * min(1, u))
                    carneiro(b, x, y, 1.2)
                if tt <= t:
                    PV.onomato(b, txt, 600 + k * 360, 220, C.back_out((t - tt) / 0.25), (255, 255, 255), 130)
        else:
            self.quarto(b, 140)
            self.dico(b, t, W / 2, 1010, 640)
            cobertor(b, W / 2, 1060, 0.55)


def main():
    qual = sys.argv[1]
    pasta, saida = Path(sys.argv[2]), sys.argv[3]
    ini = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
    fim = float(sys.argv[5]) if len(sys.argv) > 5 else None
    D.carrega(pasta)
    nome = {"banho": "hora_banho", "dormir": "hora_dormir"}[qual]
    mp3 = pasta / f"{nome}.mp3"
    if qual == "dormir":
        D.BEAT = 60 / 90
    print("fase da batida", D.acha_batida(mp3), flush=True)
    pal = json.loads((pasta / f"{nome}_palavras.json").read_text())
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp3)],
                               capture_output=True, text=True).stdout)
    fim = min(dur, fim or dur)
    clipe = (Banho if qual == "banho" else Dormir)(pal)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(D.FPS), "-i", "-", "-ss", str(ini), "-t", str(fim - ini), "-i", str(mp3),
                           "-af", ("afade=t=out:st=96.8:d=3.2," if qual == "dormir" else "") + "loudnorm=I=-14:TP=-1.5:LRA=11",
                           "-ar", "48000",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", saida],
                          stdin=subprocess.PIPE)
    for k in range(int((fim - ini) * D.FPS)):
        ff.stdin.write(clipe.frame(ini + k / D.FPS).tobytes())
        if k % (D.FPS * 10) == 0:
            print(f"  {ini + k / D.FPS:.0f} s", flush=True)
    ff.stdin.close()
    ff.wait()


if __name__ == "__main__":
    main()
