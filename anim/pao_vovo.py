"""Clipe "Pão da Vovó" (Turma do Dico), no formato que funciona em canal infantil:
corte a cada 2-3 s, close nos ingredientes, pausa de dança com fundo xadrez, onomatopeia gigante no refrão.

python pao_vovo.py <pasta_assets> <saida.mp4> [inicio] [fim]
pasta: pao_vovo.mp3, pao_vovo_palavras.json, *_rig_rgba.png, prop_*_rgba.png, cozinha_vazia.png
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
from rosto import rosto  # noqa: E402
import rig  # noqa: E402

W, H, FPS = D.W, D.H, D.FPS
AMARELO, AZUL, ROSA, VERDE = D.AMARELO, D.AZUL, D.ROSA, D.VERDE
VERM = (230, 70, 60)
LARANJA = (255, 150, 50)

LETRA = """Plof! Plof! A vovó tá na cozinha!
Água, leite, farinha e fermento,
vai sair um pão pra alegrar o momento!
A vovó chamou, o Dico já veio,
de avental no peito e a mão no meio!
Amassa, amassa, plof, plof, plof!
Sova a massa, plof, plof, plof!
Bate na mesa, tum, tum, tum,
pão da vovó pra cada um!
Cobre com o pano, deixa descansar,
a massa cresce, cresce sem parar!
A Lili espia: "Vovó, tá maior!"
O forno quentinho, que cheiro melhor!
Amassa, amassa, plof, plof, plof!
Sova a massa, plof, plof, plof!
Bate na mesa, tum, tum, tum,
pão da vovó pra cada um!
Quanto tempo falta? Um, dois, três...
Abre o forno... ainda não é a vez!
Mais um pouquinho... mais um pouquinho...
Tá pronto!
Amassa, amassa, plof, plof, plof!
Sova a massa, plof, plof, plof!
Bate na mesa, tum, tum, tum,
pão da vovó pra cada um!
Tá na mesa, vem que tem,
pão da vovó pra você também!"""


def xadrez(c1, c2, t, lado=170):
    im = Image.new("RGBA", (W, H), c1 + (255,))
    d = ImageDraw.Draw(im)
    off = (t * 60) % (lado * 2)
    for i in range(-2, W // lado + 3):
        for j in range(-2, H // lado + 3):
            if (i + j) % 2 == 0:
                x = i * lado + off - lado
                y = j * lado - off * 0.5
                d.polygon([(x, y), (x + lado, y), (x + lado, y + lado), (x, y + lado)], fill=c2)
    return im


def raios(c1, c2, t, cx=W / 2, cy=H / 2 - 60, n=18):
    im = Image.new("RGBA", (W, H), c1 + (255,))
    d = ImageDraw.Draw(im)
    r = 2000
    a0 = t * 12
    for k in range(n):
        if k % 2:
            continue
        a1 = math.radians(a0 + k * 360 / n)
        a2 = math.radians(a0 + (k + 1) * 360 / n)
        d.polygon([(cx, cy), (cx + r * math.cos(a1), cy + r * math.sin(a1)), (cx + r * math.cos(a2), cy + r * math.sin(a2))],
                  fill=c2)
    return im


def onomato(base, txt, x, y, k, cor, tam=200, rot=0):
    if k <= 0.02:
        return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    C.texto_c(lay, txt, x, y, int(tam * k) + 1, cor, stroke=12, stroke_cor=(50, 30, 80))
    if rot:
        lay = lay.rotate(rot, center=(x, y), resample=Image.BICUBIC)
    base.alpha_composite(lay)


def forno(base, x, y, brilho=0.0, aberto=0.0):
    d = ImageDraw.Draw(base)
    d.rounded_rectangle((x - 260, y - 420, x + 260, y), 30, fill=(225, 225, 230), outline=(120, 120, 130), width=8)
    for k in range(4):
        d.ellipse((x - 200 + k * 120, y - 390, x - 150 + k * 120, y - 340), fill=(60, 60, 70))
    g = int(120 + 120 * brilho)
    porta = (x - 210, y - 300, x + 210, y - 40)
    if aberto > 0:
        d.rectangle(porta, fill=(255, 170, 60))
        d.polygon([(porta[0], porta[3]), (porta[2], porta[3]), (porta[2] + 60 * aberto, porta[3] + 120 * aberto),
                   (porta[0] - 60 * aberto, porta[3] + 120 * aberto)], fill=(200, 200, 205))
    else:
        d.rounded_rectangle(porta, 20, fill=(40, 30, 30), outline=(120, 120, 130), width=6)
        d.rounded_rectangle((porta[0] + 30, porta[1] + 30, porta[2] - 30, porta[3] - 30), 16, fill=(g, int(g * 0.55), 30))


def tigela_massa(base, cx, by, cresce=0.0, pano=False, apertada=0.0, esc=1.0):
    e = esc
    tg = D.prop("tigela", int(300 * e))
    d = ImageDraw.Draw(base)
    w = 260 * e * (1 + 0.25 * cresce)
    h = 110 * e * (1 + 1.3 * cresce) * (1 - 0.35 * apertada)
    yc = by - 250 * e
    d.ellipse((cx - w / 2, yc - h / 2 - 60 * e * cresce, cx + w / 2, yc + h / 2), fill=(245, 225, 180),
              outline=(200, 170, 120), width=int(5 * e))
    D.cola(base, tg, cx, by, 1.0)
    if pano:
        d.chord((cx - 200 * e, by - (330 + 70 * cresce) * e, cx + 200 * e, by - 160 * e), 180, 360, fill=(220, 80, 80))
        for k in range(5):
            x = cx + (-160 + k * 80) * e
            d.line((x, by - (300 + 60 * cresce) * e, x, by - 250 * e), fill=(255, 255, 255), width=int(6 * e))


def vapor(base, cx, cy, t):
    d = ImageDraw.Draw(base)
    for k in range(3):
        pts = [(cx - 80 + k * 80 + 20 * math.sin(t * 4 + y / 30 + k), cy - y) for y in range(0, 260, 12)]
        d.line(pts, fill=(255, 255, 255), width=10, joint="curve")


def ingrediente(base, nome, k):
    """Close no ingrediente com fundo de raios (estilo canal infantil)."""
    if nome == "agua":
        d = ImageDraw.Draw(base)
        s = 1.6 * k
        d.rounded_rectangle((W / 2 - 110 * s, 520 - 160 * s, W / 2 + 110 * s, 520 + 200 * s), 30 * s,
                            fill=(200, 230, 255), outline=(90, 150, 210), width=int(8 * s) + 1)
        d.rectangle((W / 2 - 100 * s, 520 - 40 * s, W / 2 + 100 * s, 520 + 190 * s), fill=(110, 180, 245))
        return
    if nome == "fermento":
        d = ImageDraw.Draw(base)
        s = 1.5 * k
        d.rounded_rectangle((W / 2 - 120 * s, 520 - 150 * s, W / 2 + 120 * s, 520 + 150 * s), 24 * s,
                            fill=(250, 200, 60), outline=(160, 110, 30), width=int(8 * s) + 1)
        if k > 0.5:
            C.texto_c(base, "FERMENTO", W / 2, 520, int(44 * s), (120, 60, 20), extra=False)
        return
    im = D.prop(nome, 560)
    D.cola(base, im, W / 2, 840, k)


class Clipe:
    def __init__(self, palavras):
        self.ouvidas = palavras
        self.linhas, self.pal = D.alinha(palavras, LETRA)
        tp = self.t_pal
        m = {}
        m["agua"] = tp("água")
        m["leite"] = tp("leite", m["agua"])
        m["farinha"] = tp("farinha", m["agua"])
        m["fermento"] = tp("fermento", m["agua"])
        m["vai"] = tp("vai", m["fermento"])
        m["chamou"] = tp("vovó", m["vai"])
        m["dico"] = tp("dico", m["chamou"])
        m["avental"] = tp("avental", m["dico"])
        m["refrao1"] = tp("amassa", m["avental"]) - 0.4
        m["cobre"] = tp("cobre", m["refrao1"]) - 0.4
        m["cresce"] = tp("massa", m["cobre"])
        m["lili"] = tp("lili", m["cresce"])
        m["forno"] = tp("forno", m["lili"])
        m["cheiro"] = tp("cheiro", m["forno"])
        m["refrao2"] = max(tp("amassa", m["cheiro"]) - 0.4, m["cheiro"] + 1.9)
        m["ponte"] = tp("quanto", m["refrao2"]) - 0.4
        m["um"] = tp("um,", m["ponte"])
        m["abre"] = tp("abre", m["ponte"])
        m["ainda"] = tp("ainda", m["ponte"])
        m["mais"] = tp("mais", m["ainda"])
        m["pronto"] = tp("pronto", m["mais"])
        m["refrao3"] = max(tp("amassa", m["pronto"]) - 0.4, m["pronto"] + 0.6)
        m["mesa_fim"] = tp("tá", m["refrao3"] + 8)
        m["fim"] = self.pal[-1]["b"] + 0.4
        self.marcas = m
        self.plofs = [w["a"] for w in self.pal if w["w"].lower().startswith("plof")]
        self.tums = [w["a"] for w in self.pal if w["w"].lower().startswith("tum")]
        self.batem = [w["a"] for w in self.pal if w["w"].lower().startswith("bate")]
        print("marcas", m, flush=True)

    def t_pal(self, texto, depois=0.0):
        for w in self.pal:
            if w["a"] >= depois and w["w"].lower().strip('",.!?:').startswith(texto.lower().strip(",")):
                return w["a"]
        return depois

    def no_refrao(self, t):
        m = self.marcas
        return any(r <= t < f for r, f in ((m["refrao1"], m["cobre"]), (m["refrao2"], m["ponte"]),
                                           (m["refrao3"], m["fim"])))

    def gesto(self, t):
        f = ((t - D.FASE) / D.BEAT) % 2.0
        sw = math.sin(math.pi * f)
        for tb in self.batem:
            if tb <= t < tb + 2.6:
                pal = abs(math.sin(math.pi * ((t - D.FASE) / D.BEAT)))
                return dict(braco_e=-40 - 50 * pal, braco_d=40 + 50 * pal, cabeca=6 * pal)
        if self.no_refrao(t):
            # amassa: braços na frente, sobe e desce na batida
            return dict(braco_e=-120 - 35 * sw, braco_d=120 - 35 * sw, perna_e=-10 * sw, perna_d=-10 * sw,
                        cabeca=8 * sw)
        return dict(braco_e=-30 - 25 * sw, braco_d=30 - 25 * sw, perna_e=-5 * sw, perna_d=-5 * sw, cabeca=5 * sw)

    def dico(self, base, t, cx, by, alt=640, esp=False, extra_pulo=0.0, rot=0):
        boca = D.cantando(self.ouvidas, t)
        pisca = (t % 3.7) < 0.12
        q = int(round(boca * 4))
        im, _ = rig.pose("juca", str(D.P / "juca_rig_rgba.png"), alt,
                         rosto_fn=lambda cab, esc: rosto(cab, "dico", q / 4, pisca, esc), **self.gesto(t))
        if esp:
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
        D.cola(base, im, cx, by - D.pulo(t, 34) - extra_pulo, D.squash(t), rot=rot)

    def pessoa(self, base, t, nome, alt, x, by=1010, fase=0.0, chega=None):
        g = 1.0 if chega is None else C.back_out((t - chega) / 0.5)
        if g <= 0:
            return
        im = D.boneco(nome, alt)
        D.cola(base, im, x, by - D.pulo(t + fase * D.BEAT, 22) + (1 - g) * 600, 1.0,
               rot=4 * math.sin((t + fase) * math.pi / D.BEAT / 2))

    def familia(self, base, t, chega):
        for k, (nome, alt, x) in enumerate([("avo", 520, 230), ("vovo", 500, 480), ("lili", 430, 1440),
                                            ("mae", 600, 1640), ("pai", 640, 1840)]):
            self.pessoa(base, t, nome, alt, x, fase=0.25 * (k % 2), chega=chega + 0.2 * k)

    def onomatopeias(self, base, t):
        for k, tp in enumerate(self.plofs):
            if tp - 0.02 <= t < tp + 0.6:
                kk = C.back_out((t - tp) / 0.18)
                x = [420, 960, 1500][k % 3]
                onomato(base, "PLOF!", x, 300 + 60 * (k % 2), kk, [ROSA, AMARELO, AZUL][k % 3], 190, rot=(-8, 6, -4)[k % 3])
        for k, tp in enumerate(self.tums):
            if tp - 0.02 <= t < tp + 0.5:
                kk = C.back_out((t - tp) / 0.15)
                onomato(base, "TUM!", [480, 960, 1440][k % 3], 300, kk, VERM, 210)

    # ---------- cenas ----------
    def frame(self, t):
        m = self.marcas
        b = Image.new("RGBA", (W, H))
        if t < m["agua"] - 0.2:
            self.intro(b, t)
        elif t < m["vai"] - 0.15:
            self.ingredientes(b, t)
        elif t < m["chamou"] - 0.15:
            self.pao_sonho(b, t)
        elif t < m["refrao1"]:
            self.chamou(b, t)
        elif t < m["cobre"]:
            self.refrao(b, t, m["refrao1"], 0)
        elif t < m["ponte"] and t < m["refrao2"]:
            self.verso2(b, t)
        elif t < m["ponte"]:
            self.refrao(b, t, m["refrao2"], 1)
        elif t < m["refrao3"]:
            self.ponte(b, t)
        elif t < m["mesa_fim"] - 0.15:
            self.refrao(b, t, m["refrao3"], 2)
        elif t < m["fim"]:
            self.mesa(b, t)
        else:
            self.fim(b, t)
        if t < m["fim"]:
            D.karaoke(b, self.linhas, t)
        return b.convert("RGB")

    def intro(self, b, t):
        b.paste(D.fundo("cozinha_vazia"))
        D.estrelas(b, t, 8, 2)
        self.pessoa(b, t, "vovo", 560, W / 2 + 120, chega=0.0)
        for k, tp in enumerate(self.plofs[:2]):
            if tp - 0.02 <= t < 3.0:
                onomato(b, "PLOF!", [520, 1460][k], 320, C.back_out((t - tp) / 0.2), [ROSA, AMARELO][k], 170)
        if t > 3.0:
            k = C.back_out((t - 3.0) / 0.5)
            C.texto_c(b, "Turma do Dico", W / 2, 150, int(110 * max(0.05, k)), AMARELO, stroke=10,
                      stroke_cor=(60, 40, 90))
            C.texto_c(b, "O Pão da Vovó", W / 2, 280, int(90 * max(0.05, k)), (255, 255, 255), stroke=10,
                      stroke_cor=(150, 60, 40))

    def ingredientes(self, b, t):
        m = self.marcas
        seq = [("agua", m["agua"], (110, 180, 245), (150, 205, 255)),
               ("leite", m["leite"], (255, 205, 40), (255, 225, 120)),
               ("farinha", m["farinha"], (240, 110, 160), (250, 160, 195)),
               ("fermento", m["fermento"], (90, 190, 110), (140, 215, 150))]
        atual = seq[0]
        for s in seq:
            if t >= s[1] - 0.15:
                atual = s
        nome, t0, c1, c2 = atual
        b.alpha_composite(D.raios if False else raios(c1, c2, t))
        k = C.back_out((t - t0 + 0.15) / 0.3)
        ingrediente(b, nome, max(0.05, k))
        rotulo = {"agua": "ÁGUA", "leite": "LEITE", "farinha": "FARINHA", "fermento": "FERMENTO"}[nome]
        C.texto_c(b, rotulo, W / 2, 140, int(110 * max(0.05, k)), (255, 255, 255), stroke=10, stroke_cor=(60, 40, 90))

    def pao_sonho(self, b, t):
        t0 = self.marcas["vai"]
        b.alpha_composite(raios((255, 190, 90), (255, 220, 150), t))
        k = C.back_out((t - t0) / 0.6)
        D.cola(b, D.prop("pao", 520), W / 2, 820, max(0.05, k) * (1 + 0.04 * math.sin(t * 8)))
        D.estrelas(b, t, 16, 5)

    def chamou(self, b, t):
        m = self.marcas
        b.paste(D.fundo("cozinha_vazia"))
        if t < m["avental"] - 0.15:
            # plano aberto: vovó chama, Dico entra pulando
            self.pessoa(b, t, "vovo", 560, 560)
            if t >= m["dico"] - 0.4:
                g = C.ease_out((t - m["dico"] + 0.4) / 0.6)
                self.dico(b, t, 2200 - 900 * g, 1010, 640, extra_pulo=120 * math.sin(math.pi * min(1, g)))
            if t < m["dico"]:
                D.balao(b, "Dico!", 760, 300, 100, VERM, C.back_out((t - m["chamou"]) / 0.3))
        else:
            # close: Dico com a mão na massa
            self.dico(b, t, W / 2 - 120, 1350, 1100)
            tigela_massa(b, W / 2 + 380, 1080, apertada=abs(math.sin(t * 6)))

    def refrao(self, b, t, t0, n):
        cores = [((255, 205, 40), (255, 160, 60)), ((120, 200, 255), (70, 140, 235)), ((240, 110, 160), (255, 160, 200))]
        tb = self.t_pal("bate", t0)
        tpao = self.t_pal("pão", tb)
        if t < t0 + (tb - t0) * 0.55:
            # pausa de dança: Dico grande no xadrez
            b.alpha_composite(xadrez(*cores[n], t))
            self.dico(b, t, W / 2, 1040, 720)
            if n >= 1:
                self.pessoa(b, t, "lili", 430, W / 2 + 470, fase=0.5)
                self.pessoa(b, t, "vovo", 500, W / 2 - 470, fase=0.25)
        elif t < tb - 0.1:
            # close na tigela: a massa sendo apertada no PLOF
            b.alpha_composite(raios((250, 230, 190), (255, 245, 220), t))
            ap = 0.0
            for tp in self.plofs:
                if tp <= t < tp + 0.3:
                    ap = 1 - (t - tp) / 0.3
            tigela_massa(b, W / 2, 1060, apertada=ap, esc=2.2)
        elif t < tpao - 0.1:
            # bate na mesa: cozinha, Dico batendo
            b.paste(D.fundo("cozinha_vazia"))
            d = ImageDraw.Draw(b)
            self.dico(b, t, W / 2, 1010, 640)
            d.rounded_rectangle((W / 2 - 520, 820, W / 2 + 520, 880), 14, fill=(170, 110, 60))
        else:
            b.paste(D.fundo("cozinha_vazia"))
            D.estrelas(b, t, 14, 9)
            self.familia(b, t, tpao - 0.3)
            self.dico(b, t, W / 2, 1010, 640)
            D.cola(b, D.prop("pao", 260), W / 2, 560, C.back_out((t - tpao) / 0.4) if t > tpao else 0.05)
        self.onomatopeias(b, t)

    def verso2(self, b, t):
        m = self.marcas
        b.paste(D.fundo("cozinha_vazia"))
        if t < m["cresce"] - 0.1:
            tigela_massa(b, W / 2, 1000, pano=True)
            D.balao(b, "Shhh...", W / 2, 260, 100, AZUL, C.back_out((t - m["cobre"]) / 0.4))
        elif t < m["lili"] - 0.1:
            c = C.ease_out((t - m["cresce"]) / 2.5)
            b.alpha_composite(raios((250, 230, 190), (255, 245, 220), t))
            tigela_massa(b, W / 2, 1060, cresce=c, pano=True, esc=2.0)
            onomato(b, "CRESCE!", W / 2, 200, C.back_out((t - m["cresce"] - 0.8) / 0.3), VERDE, 150)
        elif t < m["forno"] - 0.1:
            self.pessoa(b, t, "lili", 480, W / 2 - 300)
            tigela_massa(b, W / 2 + 350, 1000, cresce=1.0, pano=True)
            D.balao(b, "Vovó, tá maior!", W / 2 - 200, 260, 90, ROSA, C.back_out((t - m["lili"] - 0.5) / 0.3))
        else:
            forno(b, W / 2 + 330, 1000, brilho=0.5 + 0.5 * abs(math.sin(t * 3)))
            self.dico(b, t, W / 2 - 380, 1010, 640, rot=6 if t > m["cheiro"] else 0)
            if t > m["cheiro"] - 0.3:
                vapor(b, W / 2 + 330, 560, t)
                onomato(b, "HUMMM!", W / 2 - 380, 240, C.back_out((t - m["cheiro"]) / 0.3), LARANJA, 130)

    def ponte(self, b, t):
        m = self.marcas
        b.paste(D.fundo("cozinha_vazia"))
        escuro = Image.new("RGBA", (W, H), (20, 20, 60, 140))
        b.alpha_composite(escuro)
        aberto = 0.0
        if m["abre"] <= t < m["ainda"] + 1.0:
            aberto = C.ease_out((t - m["abre"]) / 0.5)
        if t >= m["pronto"] - 0.1:
            aberto = 1.0
        forno(b, W / 2 + 330, 1000, brilho=0.6, aberto=aberto)
        self.dico(b, t, W / 2 - 400, 1010, 620)
        tum = self.t_pal("um", m["ponte"])
        for k, (txt, tt) in enumerate([("1", tum), ("2", self.t_pal("dois", tum)), ("3", self.t_pal("três", tum))]):
            if tt <= t < m["abre"] + 0.3:
                onomato(b, txt, 520 + k * 300, 260, C.back_out((t - tt) / 0.25), [AMARELO, AZUL, ROSA][k], 170)
        if m["ainda"] <= t < m["mais"]:
            D.balao(b, "Ainda não!", W / 2 + 330, 260, 100, VERM, C.back_out((t - m["ainda"]) / 0.3))
        if m["mais"] <= t < m["pronto"] - 0.1:
            # relógio
            d = ImageDraw.Draw(b)
            cx, cy, r = W / 2 + 330, 260, 110
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255), outline=(60, 40, 90), width=10)
            a = math.radians(-90 + (t - m["mais"]) * 220)
            d.line((cx, cy, cx + 0.8 * r * math.cos(a), cy + 0.8 * r * math.sin(a)), fill=VERM, width=10)
        if t >= m["pronto"] - 0.1:
            k = C.back_out((t - m["pronto"] + 0.1) / 0.4)
            lay = raios((255, 205, 40), (255, 235, 140), t)
            b.alpha_composite(lay)
            D.cola(b, D.prop("pao", 520), W / 2, 820, max(0.05, k))
            onomato(b, "TÁ PRONTO!", W / 2, 200, k, VERM, 150)

    def mesa(self, b, t):
        b.paste(D.fundo("cozinha_vazia"))
        D.estrelas(b, t, 24, 11)
        self.familia(b, t, self.marcas["mesa_fim"] - 0.6)
        self.dico(b, t, W / 2, 1010, 640)
        d = ImageDraw.Draw(b)
        d.rounded_rectangle((W / 2 - 700, 860, W / 2 + 700, 930), 14, fill=(170, 110, 60))
        D.cola(b, D.prop("pao", 260), W / 2 - 360, 880, 1.0)
        self.onomatopeias(b, t)

    def fim(self, b, t):
        b.paste(D.fundo("cozinha_vazia"))
        D.estrelas(b, t, 30, 13)
        self.familia(b, t, self.marcas["mesa_fim"] - 0.6)
        self.dico(b, t, W / 2, 1010, 640)
        k = C.back_out((t - self.marcas["fim"]) / 0.6)
        C.texto_c(b, "Turma do Dico", W / 2, 300, int(140 * max(0.05, k)), AMARELO, stroke=12, stroke_cor=(60, 40, 90))


def main():
    pasta, saida = Path(sys.argv[1]), sys.argv[2]
    ini = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
    fim = float(sys.argv[4]) if len(sys.argv) > 4 else None
    D.carrega(pasta)
    mp3 = pasta / "pao_vovo.mp3"
    print("fase da batida", D.acha_batida(mp3), flush=True)
    pal = json.loads((pasta / "pao_vovo_palavras.json").read_text())
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp3)],
                               capture_output=True, text=True).stdout)
    fim = min(dur, fim or dur)
    clipe = Clipe(pal)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-ss", str(ini), "-t", str(fim - ini), "-i", str(mp3),
                           "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", saida],
                          stdin=subprocess.PIPE)
    for k in range(int((fim - ini) * FPS)):
        ff.stdin.write(clipe.frame(ini + k / FPS).tobytes())
        if k % (FPS * 10) == 0:
            print(f"  {ini + k / FPS:.0f} s", flush=True)
    ff.stdin.close()
    ff.wait()


if __name__ == "__main__":
    main()
