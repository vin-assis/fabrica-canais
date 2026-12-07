"""Clipe da música tema da Turma do Dico: corte animado na batida, boca do Dico cantando, karaokê.

python dico_tema.py <pasta_assets> <saida.mp4> [inicio] [fim]
pasta: dico_tema.mp3, dico_tema_palavras.json, *_rig_rgba.png, prop_*_rgba.png, cenários .png
"""
import json
import math
import re
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
import cresci_ep as C  # noqa: E402
from rosto import rosto  # noqa: E402
import rig  # noqa: E402

W, H, FPS = 1920, 1080, 30
SR = 44100
AMARELO, AZUL, ROSA, VERDE = (255, 205, 40), (70, 140, 235), (240, 110, 160), (90, 190, 110)
P = None
BEAT = 0.5
FASE = 0.0


def carrega(pasta):
    global P
    P = Path(pasta)


@lru_cache(None)
def img(nome):
    return Image.open(P / nome).convert("RGBA")


@lru_cache(None)
def fundo(nome):
    return Image.open(P / f"{nome}.png").convert("RGB").resize((W, H), Image.LANCZOS)


@lru_cache(512)
def boneco(nome, alt, boca_q=0, pisca=False, espelho=False):
    im = img(f"{nome}_rig_rgba.png")
    s = alt / im.size[1]
    im = im.resize((int(im.size[0] * s), int(alt)), Image.LANCZOS)
    if nome == "juca":
        im = rosto(im, "dico", boca_q / 4, pisca, s)
    if espelho:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    return im


@lru_cache(64)
def prop(nome, alt):
    im = img(f"prop_{nome}_rgba.png")
    s = alt / im.size[1]
    return im.resize((int(im.size[0] * s), int(alt)), Image.LANCZOS)


def cola(base, im, cx, by, esc=1.0, rot=0, sx=1.0):
    if esc <= 0.02:
        return
    w, h = int(im.size[0] * esc * sx), int(im.size[1] * esc / max(0.6, sx) if sx != 1 else im.size[1] * esc)
    if w < 2 or h < 2:
        return
    im = im.resize((w, h), Image.BILINEAR)
    if rot:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    base.alpha_composite(im, (int(cx - im.size[0] / 2), int(by - im.size[1])))


def batida(t):
    """0 no tempo da batida, sobe até 1 no meio. Usado para pular."""
    f = ((t - FASE) / BEAT) % 1.0
    return f


def pulo(t, amp=40, meio=False):
    f = batida(t)
    return amp * abs(math.sin(math.pi * f))


def squash(t):
    f = batida(t)
    return 1 + 0.05 * math.cos(2 * math.pi * f)


# ---------- letra ----------
LETRA_V4 = """Di! Co! Di-di-co!
Vem dançar comigo, ô!
Dico, Dico, tum-ca-tá,
lá vem o Dico, pula pra lá!
Dico, Dico, tum-ca-tum,
pergunta tudo, um por um!
Cabelo de mola, boing, boing!
que pula e enrola, boing, boing!
Camisa amarela, macacão azul,
corre no quintal de norte a sul!
Chama a vovó pra dançar também
e canta o refrão que ele sabe bem:
Dico, Dico, tum-ca-tá,
lá vem o Dico, pula pra lá!
Dico, Dico, tum-ca-tum,
pergunta tudo, um por um!
Por que o céu é azul?
Por que a vaca faz muuu?
Por que o bolo cresceu?
Vovó explica, quem pergunta sou eu!
Pergunta daqui, pergunta de lá,
vem todo mundo junto cantar:
Quem é que pula? É o Dico!
Quem é que gira? É o Dico!
Quem quer dormir? Ainda não!
Então bate o pé e bate a mão!
Shhh... um, dois, três...
Dico, Dico, tum-ca-tá,
lá vem o Dico, pula pra lá!
Dico, Dico, tum-ca-tum,
pergunta tudo, um por um!
Tum-ca-tá!"""


def alinha(ouvidas, letra_txt=LETRA_V4):
    """Encaixa a letra oficial nos tempos medidos. Devolve (linhas, palavras_oficiais)."""
    linhas_txt = letra_txt.split("\n")
    todas = " ".join(linhas_txt)
    trios = C.tempos_palavras(todas, ouvidas)
    linhas, k = [], 0
    for ln in linhas_txt:
        n = len(ln.split())
        linhas.append([list(x) for x in trios[k:k + n]])
        k += n
    pal = [{"w": w, "a": a, "b": b} for w, a, b in trios]
    return linhas, pal
TROCA = {"tumca,": "tum-ca-", "tá?": "tá!", "tu?": "tum!", "põe,": "boing,", "põe.": "boing!", "lá.": "lá!",
         "um.": "um!", "vovó.": "vovó!", "dico.": "Dico!", "não.": "não!"}


def letra(palavras):
    linhas, cur = [], []
    for w in palavras:
        txt = TROCA.get(w["w"].lower(), w["w"])
        if txt.lower() == "dico," or txt == "Dico,":
            txt = "Dico,"
        cur.append([txt, w["a"], w["b"]])
        if re.search(r"[!?.]$", txt) or txt.endswith("azul,"):
            linhas.append(cur)
            cur = []
    if cur:
        linhas.append(cur)
    # junta "tum-ca-" com a palavra seguinte na mesma linha (já está)
    return linhas


def karaoke(base, linhas, t):
    atual = None
    for ln in linhas:
        if ln[0][1] - 0.35 <= t <= ln[-1][2] + 0.6:
            atual = ln
    if not atual:
        return
    f = C.fonte(72, True)
    d = ImageDraw.Draw(base)
    pal = [p for p, _, _ in atual]
    esp = 22
    larg = sum(d.textlength(p, font=f) + (0 if p.endswith("-") else esp) for p in pal) - esp
    x = W / 2 - larg / 2
    y = H - 150
    d.rounded_rectangle((x - 40, y - 18, x + larg + 40, y + 104), 40, fill=(255, 255, 255, 235), outline=(40, 40, 60),
                        width=6)
    for p, a, b in atual:
        cor = (230, 70, 60) if a - 0.05 <= t else (60, 60, 90)
        dy = -10 if a - 0.05 <= t < b + 0.1 else 0
        d.text((x, y + dy), p, font=f, fill=cor)
        x += d.textlength(p, font=f) + (0 if p.endswith("-") else esp)


def cantando(palavras, t):
    for w in palavras:
        if w["a"] - 0.03 <= t <= w["b"]:
            u = (t - w["a"]) / max(0.08, w["b"] - w["a"])
            return 0.4 + 0.6 * abs(math.sin(math.pi * u * 2))
    return 0.0


def estrelas(base, t, n=14, semente=1):
    rng = np.random.default_rng(semente)
    d = ImageDraw.Draw(base)
    for k in range(n):
        x = rng.uniform(80, W - 80)
        y0 = rng.uniform(-200, H)
        vel = rng.uniform(80, 180)
        y = (y0 + t * vel) % (H + 100) - 50
        cor = [AMARELO, ROSA, AZUL, VERDE][k % 4]
        r = 10 + 6 * math.sin(t * 4 + k)
        d.ellipse((x - r, y - r, x + r, y + r), fill=cor)


def balao(base, txt, cx, cy, tam=90, cor=(230, 70, 60), k=1.0):
    if k <= 0.02:
        return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    f = C.fonte(int(tam * k), True)
    lw = d.textlength(txt, font=f)
    d.rounded_rectangle((cx - lw / 2 - 40, cy - tam * k * 0.75, cx + lw / 2 + 40, cy + tam * k * 0.75), 50,
                        fill=(255, 255, 255, 245), outline=(40, 40, 60, 255), width=6)
    d.text((cx - lw / 2, cy - tam * k * 0.62), txt, font=f, fill=cor)
    base.alpha_composite(lay)


# ---------- clipe ----------
class Clipe:
    def __init__(self, palavras):
        self.ouvidas = palavras
        self.linhas, self.pal = alinha(palavras)
        tp = self.t_pal
        m = {}
        m["refrao1"] = tp("dico", 3)
        m["verso1"] = tp("cabelo", m["refrao1"])
        m["refrao2"] = tp("dico", tp("bem", m["verso1"]))
        m["verso2"] = tp("céu", m["refrao2"] + 10) - 1.0
        m["ponte"] = tp("quem", tp("cantar", m["verso2"] + 5))
        m["bate"] = tp("bate", m["ponte"])
        m["pausa"] = m["bate"] + 2.6
        m["final"] = tp("dico", m["pausa"])
        m["pula"] = [w["a"] for w in palavras if w["w"].lower().startswith("pula")]
        m["pergunta"] = [w["a"] for w in palavras if w["w"].lower().startswith("pergunta")]
        m["gira"] = tp("gira", m["ponte"])
        m["naonao"] = tp("ainda", m["ponte"])
        self.marcas = m
        print("marcas", {k: v for k, v in m.items() if not isinstance(v, list)}, flush=True)

    def t_pal(self, texto, depois=0.0):
        for w in self.pal:
            if w["a"] >= depois and texto.lower() in w["w"].lower():
                return w["a"]
        return depois

    def gesto(self, t):
        """Ângulos dos membros conforme o trecho da música."""
        f = ((t - FASE) / BEAT) % 2.0          # ciclo de 2 batidas
        ph = math.pi * f
        sw = math.sin(ph)
        g = dict(braco_e=-30 - 30 * sw, braco_d=30 - 30 * sw, perna_e=-6 * sw, perna_d=-6 * sw, cabeca=6 * sw)
        m = self.marcas
        for tt in m["pula"]:
            if tt - 0.1 <= t < tt + 1.0:
                return dict(braco_e=-150, braco_d=150, perna_e=-10, perna_d=10, cabeca=0)
        for tt in m["pergunta"]:
            if tt <= t < tt + 2.2:
                return dict(braco_e=-25, braco_d=140 + 15 * math.sin(t * 9), cabeca=-8)
        if m["gira"] <= t < m["gira"] + 1.6:
            return dict(braco_e=-95, braco_d=95, perna_e=-8, perna_d=8)
        if m["naonao"] <= t < m["naonao"] + 1.4:
            return dict(braco_e=-60 + 25 * math.sin(t * 20), braco_d=60 - 25 * math.sin(t * 20), cabeca=10 * math.sin(t * 14))
        if m["bate"] <= t < m["bate"] + 2.4:
            pal = abs(math.sin(math.pi * ((t - FASE) / BEAT)))
            return dict(braco_e=-70 - 15 * pal, braco_d=70 + 15 * pal, perna_e=-14 * pal, perna_d=0)
        if t < m["refrao1"] or m["pausa"] <= t < m["final"]:
            pal = abs(math.sin(math.pi * ((t - FASE) / BEAT)))   # palmas
            return dict(braco_e=-55 - 20 * pal, braco_d=55 + 20 * pal, cabeca=4 * sw)
        if t >= m["final"]:
            return dict(braco_e=-120 - 35 * sw, braco_d=120 - 35 * sw, perna_e=-8 * sw, perna_d=-8 * sw, cabeca=8 * sw)
        return g

    def dico(self, base, t, cx, by, alt=640, esp=False, extra_pulo=0.0, rot=0, sx=1.0):
        boca = cantando(self.ouvidas, t)
        pisca = (t % 3.7) < 0.12
        q = int(round(boca * 4))
        im, (fx, fy) = rig.pose("juca", str(P / "juca_rig_rgba.png"), alt,
                                rosto_fn=lambda cab, esc: rosto(cab, "dico", q / 4, pisca, esc), **self.gesto(t))
        if esp:
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
        cola(base, im, cx, by - pulo(t, 36) - extra_pulo, squash(t), rot=rot, sx=sx)

    def familia(self, base, t, chegada=0.0):
        ordem = [("avo", 520, 260), ("vovo", 500, 520), ("mae", 600, 1400), ("pai", 640, 1660), ("lili", 430, 1160)]
        for k, (nome, alt, x) in enumerate(ordem):
            g = C.back_out((t - chegada - k * 0.25) / 0.5)
            if g <= 0:
                continue
            im = boneco(nome, alt)
            fase = 0.25 if k % 2 else 0
            cola(base, im, x, 1000 - pulo(t + fase * BEAT, 22) + (1 - g) * 500, 1.0, rot=4 * math.sin((t + k) * math.pi / BEAT / 2))

    def frame(self, t):
        b = Image.new("RGBA", (W, H))
        m = self.marcas
        self.t_fim = m["final"] + 13.5
        if t < m["refrao1"] - 0.2:
            self.intro(b, t)
        elif t < m["verso1"] - 0.3:
            self.refrao(b, t, m["refrao1"], "quintal", familia=False)
        elif t < m["refrao2"] - 0.3:
            self.verso1(b, t)
        elif t < m["verso2"] - 0.3:
            self.refrao(b, t, m["refrao2"], "sala", familia=True)
        elif t < m["ponte"] - 0.3:
            self.verso2(b, t)
        elif t < m["pausa"]:
            self.ponte(b, t)
        elif t < m["final"] - 0.2:
            self.pausa(b, t)
        elif t < self.t_fim:
            self.final(b, t)
        else:
            self.fim(b, t)
        if t < self.t_fim:
            karaoke(b, self.linhas, t)
        return b.convert("RGB")

    def intro(self, b, t):
        b.paste(fundo("quintal"))
        estrelas(b, t, 10)
        g = C.back_out((t - 0.6) / 0.6)
        if g > 0:
            self.dico(b, t, W / 2, 1000, 680 * min(1, g))
        for k, (txt, x, y) in enumerate([("Di!", 420, 420), ("Co!", 1500, 420), ("Di-di-co!", 1450, 650)]):
            kk = C.back_out((t - 2.2 - k * 1.0) / 0.35)
            if kk > 0 and t < 7.8:
                balao(b, txt, x, y, 110, [ROSA, AZUL, (230, 70, 60)][k], kk)
        if t > 5.5:
            k = C.back_out((t - 5.5) / 0.5)
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            C.texto_c(lay, "Turma do Dico", W / 2, 150, int(130 * max(0.05, k)), AMARELO, stroke=10, stroke_cor=(60, 40, 90))
            b.alpha_composite(lay)

    def refrao(self, b, t, t0, cena, familia):
        b.paste(fundo(cena))
        estrelas(b, t, 8, 3)
        tp = self.t_pal("pula", t0)
        tp2 = self.t_pal("pula", tp + 5) if familia else 1e9
        x = W / 2
        for tpp in (tp,):
            if t >= tpp:
                x = W / 2 + 380 * C.ease_out((t - tpp) / 0.5) * (1 if int((t - tpp) / 8) % 2 == 0 else -1)
        if familia:
            self.familia(b, t, t0 - 0.2)
        self.dico(b, t, x if not familia else W / 2, 1010, 660)
        tq = self.t_pal("pergunta", t0)
        if tq <= t < tq + 3.8:
            for k, (dx, dy) in enumerate([(-300, -520), (280, -560), (-180, -700), (360, -380)]):
                kk = C.back_out((t - tq - k * 0.3) / 0.35)
                if kk > 0:
                    C.texto_c(b, "?", W / 2 + dx, 1000 + dy, int(150 * kk), [AZUL, ROSA, AMARELO, VERDE][k], stroke=8,
                              stroke_cor=(60, 40, 90))

    def verso1(self, b, t):
        b.paste(fundo("sala"))
        m = self.marcas
        tc = self.t_pal("cabelo", m["verso1"] - 1)
        tb = tc + 1.2
        tcam = self.t_pal("camisa", tc)
        tmac = self.t_pal("macacão", tc)
        tvo = self.t_pal("vovó", tc)
        if t < tcam:
            # zoom no cabelo de mola
            z = 1 + 0.35 * C.ease_out((t - tc) / 0.8)
            self.dico(b, t, W / 2, 1080 + 560 * (z - 1), int(900 * z))
            for k in range(2):
                kk = C.back_out((t - tb - k * 0.5) / 0.3)
                if kk > 0:
                    balao(b, "BOING!", [500, 1420][k], 260, 100, [ROSA, AZUL][k], kk)
        else:
            vovo_x = 2300
            if t >= tvo - 1.2:
                vovo_x = 2300 - 960 * C.ease_out((t - tvo + 1.2) / 1.0)
            self.dico(b, t, 760 if t >= tvo - 1.2 else W / 2, 1000, 680)
            cola(b, boneco("vovo", 560), vovo_x, 1000 - pulo(t, 16))
            d = ImageDraw.Draw(b)
            cx = 760 if t >= tvo - 1.2 else W / 2
            if tcam <= t < tmac:
                C.texto_c(b, "amarela!", cx + 330, 520, 80, (230, 170, 0), stroke=8, stroke_cor=(60, 40, 90))
            elif tmac <= t < tvo - 1.2:
                C.texto_c(b, "azul!", cx + 300, 760, 90, AZUL, stroke=8, stroke_cor=(60, 40, 90))
            if t >= tvo:
                for k in range(6):
                    yy = 600 - ((t - tvo) * 120 + k * 60) % 400
                    C.texto_c(b, "♥" if False else "<3", (cx + vovo_x) / 2 + 60 * math.sin(k + t * 2), yy, 60, ROSA)

    def verso2(self, b, t):
        v0 = self.marcas["verso2"] - 1
        tceu = self.t_pal("céu", v0)
        tvaca = self.t_pal("vaca", v0)
        tpao = self.t_pal("bolo", v0)
        tvovo = self.t_pal("vovó", tpao)
        if t < tvaca - 0.4:
            b.paste(fundo("quintal"))
            self.dico(b, t, W / 2, 1000, 640)
            C.texto_c(b, "?", W / 2 + 260, 360, 150, AZUL, stroke=8, stroke_cor=(60, 40, 90))
            d = ImageDraw.Draw(b)
            r = 60 + 10 * math.sin(t * 3)
            d.ellipse((1500 - r, 160 - r, 1500 + r, 160 + r), fill=(255, 220, 60))
        elif t < tpao - 0.4:
            b.paste(fundo("quintal"))
            self.dico(b, t, 700, 1000, 640)
            k = C.back_out((t - tvaca - 0.7) / 0.4)
            balao(b, "MUUU!", 1320, 420, 140, (120, 80, 50), k)
        else:
            b.paste(fundo("cozinha_vazia"))
            g = C.ease_out((t - tpao) / 1.4)
            cola(b, prop("pao", int(150 + 260 * g)), 1250, 760, 1.0)
            cola(b, prop("tigela", 220), 1600, 980, 1.0)
            self.dico(b, t, 560, 1010, 620)
            if t >= tvovo - 0.6:
                vx = 2300 - 700 * C.ease_out((t - tvovo + 0.6) / 0.8)
                cola(b, boneco("vovo", 560), vx, 1010 - pulo(t, 14))

    def ponte(self, b, t):
        p0 = self.marcas["ponte"] - 1
        tpula = self.t_pal("pula", p0)
        tgira = self.t_pal("gira", p0)
        tdorm = self.t_pal("dormir", p0)
        tnao = self.t_pal("ainda", p0)
        if t < tdorm - 0.5:
            b.paste(fundo("quintal"))
            estrelas(b, t, 10, 7)
            extra = 0
            if tpula <= t < tpula + 1.4:
                extra = 260 * math.sin(math.pi * (t - tpula) / 1.4)
            sx = 1.0
            if tgira <= t < tgira + 1.6:
                sx = max(0.05, abs(math.cos(math.pi * 2 * (t - tgira) / 0.8)))
            self.dico(b, t, W / 2, 1010, 640, extra_pulo=extra, sx=sx)
            for tt in (self.t_pal("é", tpula), self.t_pal("é", tgira)):
                if tt <= t < tt + 1.5:
                    balao(b, "É o Dico!", W / 2, 200, 100, (230, 70, 60), C.back_out((t - tt) / 0.3))
        else:
            b.paste(fundo("quarto_dico"))
            wig = 12 * math.sin((t - tnao) * 20) if tnao <= t < tnao + 1.2 else 0
            self.dico(b, t, W / 2 + wig, 1010, 640, rot=wig / 3)
            if tnao <= t < tnao + 1.6:
                balao(b, "Ainda não!", W / 2, 220, 100, AZUL, C.back_out((t - tnao) / 0.3))

    def pausa(self, b, t):
        b.paste(fundo("quarto_dico"))
        escuro = Image.new("RGBA", (W, H), (20, 20, 60, 150))
        b.alpha_composite(escuro)
        self.dico(b, t, W / 2, 1010, 640)
        p0 = self.marcas["pausa"]
        ts = (self.marcas["final"] - p0) / 4.4
        for k, (txt, tt) in enumerate([("shhh...", p0 + 0.3), ("um", p0 + ts * 1.6), ("dois", p0 + ts * 2.5), ("três!", p0 + ts * 3.4)]):
            kk = C.back_out((t - tt) / 0.3)
            if kk > 0:
                C.texto_c(b, txt, 400 + k * 380, 260, int(90 * kk), [ROSA, AMARELO, AZUL, VERDE][k], stroke=8,
                          stroke_cor=(30, 30, 60))

    def final(self, b, t):
        b.paste(fundo("quintal"))
        estrelas(b, t, 24, 11)
        self.familia(b, t, self.marcas["final"] - 0.4)
        self.dico(b, t, W / 2, 1010, 660)
        tt = self.t_fim - 2.0
        if t > tt:
            balao(b, "Tum-ca-tá!", W / 2, 220, 120, (230, 70, 60), C.back_out((t - tt) / 0.4))

    def fim(self, b, t):
        b.paste(fundo("quintal"))
        estrelas(b, t, 30, 13)
        self.familia(b, t, self.marcas["final"] - 0.4)
        self.dico(b, t, W / 2, 1010, 660)
        k = C.back_out((t - self.t_fim) / 0.6)
        C.texto_c(b, "Turma do Dico", W / 2, 330, int(140 * max(0.05, k)), AMARELO, stroke=12, stroke_cor=(60, 40, 90))


def acha_batida(mp3):
    global FASE
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(mp3), "-ac", "1", "-ar", "22050", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768
    hop = 220
    env = np.array([np.sqrt((x[i:i + hop] ** 2).mean()) for i in range(0, len(x) - hop, hop)])
    flux = np.maximum(0, np.diff(env))
    fr = 22050 / hop
    melhor, fase = -1, 0
    for f in np.arange(0, BEAT, 0.01):
        idx = (np.arange(f, len(flux) / fr, BEAT) * fr).astype(int)
        idx = idx[idx < len(flux)]
        sc = flux[idx].sum()
        if sc > melhor:
            melhor, fase = sc, f
    FASE = fase
    return fase


def main():
    pasta, saida = Path(sys.argv[1]), sys.argv[2]
    ini = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
    fim = float(sys.argv[4]) if len(sys.argv) > 4 else None
    carrega(pasta)
    mp3 = pasta / (sys.argv[5] if len(sys.argv) > 5 else "dico_tema.mp3")
    print("fase da batida", acha_batida(mp3), flush=True)
    pal = json.loads((pasta / (mp3.stem + "_palavras.json")).read_text())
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
