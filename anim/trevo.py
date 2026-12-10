"""Piloto de curiosidades: o trevo de rodovia, visto de cima.

python trevo.py <pasta_assets> <saida.mp4> [inicio] [fim]
pasta_assets: curiosidade_trevo.json (roteiro), curiosidade_trevo_rel.json, curiosidade_trevo.mp3, curiosidade_trevo_palavras.json
"""
import json
import math
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).parent))
import cresci_ep as C  # noqa: E402

W, H, FPS, SR = C.W, C.H, C.FPS, C.SR
GRAMA = (122, 168, 92)
GRAMA2 = (112, 158, 84)
ASFALTO = (72, 76, 84)
BORDA = (232, 232, 225)
AMARELO = (255, 205, 40)
CORES = [(220, 70, 60), (60, 120, 210), (240, 240, 240), (40, 40, 45), (90, 170, 110), (250, 150, 50),
         (150, 150, 160), (120, 80, 170)]

# ---------- geometria (unidades do mapa; y para baixo = sul) ----------
LW, RR = 18, 95          # folga e raio da volta
CC = 40 + LW + RR        # centro das voltas


def _lin(a, b, n=40):
    return [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n + 1)]


def _bez(p0, p1, p2, p3, n=60):
    out = []
    for k in range(n + 1):
        t = k / n
        u = 1 - t
        out.append((u ** 3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t ** 3 * p3[0],
                    u ** 3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t ** 3 * p3[1]))
    return out


def _arc(c, r, a0, a1, n=120):
    return [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)),
             c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def _rot(pts, k):
    for _ in range(k % 4):
        pts = [(y, -x) for x, y in pts]
    return pts


def _junta(*partes):
    out = []
    for p in partes:
        out += p if not out else p[1:]
    return out


L = 2400
S0 = L + CC - 150  # distância até o começo da saída para a volta
RETO = _lin((-L, 40), (L, 40), 200)
VOLTA_ENTRA = _bez((CC - 150, 40), (CC - 100, 40), (CC - 60, 40 + LW), (CC, 40 + LW))
VOLTA_ARCO = _arc((CC, CC), RR, -90, 180)
VOLTA_SAI = _bez((40 + LW, CC), (40 + LW, CC - 60), (40, CC - 100), (40, CC - 150))
VOLTA = _junta(_lin((-L, 40), (CC - 150, 40), 120), VOLTA_ENTRA, VOLTA_ARCO, VOLTA_SAI, _lin((40, CC - 150), (40, -L), 120))
RAMPA_CURVA = _bez((-640, 40), (-420, 40), (-40, 420), (-40, 640))
DIREITA = _junta(_lin((-L, 40), (-640, 40), 80), RAMPA_CURVA, _lin((-40, 640), (-40, L), 80))


class Caminho:
    def __init__(self, pts):
        self.p = np.array(pts, dtype=float)
        d = np.sqrt(((self.p[1:] - self.p[:-1]) ** 2).sum(1))
        self.s = np.concatenate([[0], np.cumsum(d)])
        self.L = self.s[-1]

    def em(self, s):
        s = min(max(s, 0), self.L - 0.01)
        k = int(np.searchsorted(self.s, s) - 1)
        k = max(0, min(k, len(self.p) - 2))
        f = (s - self.s[k]) / max(1e-6, self.s[k + 1] - self.s[k])
        a, b = self.p[k], self.p[k + 1]
        pos = a + (b - a) * f
        ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        return pos, ang


def caminhos():
    c = {}
    for k, nome in enumerate(["L", "N", "O", "S"]):  # sentido de quem entra: Leste(EB) Norte(NB) Oeste(WB) Sul(SB)
        c[f"reto_{nome}"] = Caminho(_rot(RETO, k))
        c[f"volta_{nome}"] = Caminho(_rot(VOLTA, k))
        c[f"dir_{nome}"] = Caminho(_rot(DIREITA, k))
    return c


CAM = caminhos()

# ---------- câmera ----------


class Cam:
    def __init__(self, esc=0.62, cx=0.0, cy=0.0):
        self.esc, self.cx, self.cy = esc, cx, cy

    def tela(self, p):
        return (W / 2 + (p[0] - self.cx) * self.esc, H / 2 + 20 + (p[1] - self.cy) * self.esc)


def _poli(d, cam, pts, larg, cor):
    tp = [cam.tela(p) for p in pts]
    d.line(tp, fill=cor, width=max(1, int(larg * cam.esc)), joint="curve")
    r = larg * cam.esc / 2
    for q in (tp[0], tp[-1]):
        d.ellipse((q[0] - r, q[1] - r, q[0] + r, q[1] + r), fill=cor)


def _pista(d, cam, pts, larg=34):
    _poli(d, cam, pts, larg + 8, BORDA)
    _poli(d, cam, pts, larg, ASFALTO)


@lru_cache(64)
def mapa(cfg, esc, cx, cy):
    """cfg: string com letras: P=pistas retas, V=viaduto, D=rampas à direita, E=voltas (todas), e=uma volta (L),
    X=semáforo (sem viaduto), C=pistas coletoras, M=meio trevo (2 voltas)."""
    cam = Cam(esc, cx, cy)
    im = Image.new("RGB", (W, H), GRAMA)
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(7)
    for _ in range(260):
        x, y = rng.integers(0, W), rng.integers(0, H)
        rr = rng.integers(20, 70)
        d.ellipse((x - rr, y - rr // 2, x + rr, y + rr // 2), fill=GRAMA2)
    # rampas e voltas (nível do chão)
    if "D" in cfg:
        for k in range(4):
            _pista(d, cam, _rot(RAMPA_CURVA, k), 30)
    voltas = []
    if "E" in cfg:
        voltas = range(4)
    elif "M" in cfg:
        voltas = [0, 2]
    elif "e" in cfg:
        voltas = [0]
    for k in voltas:
        _pista(d, cam, _rot(_junta(VOLTA_ENTRA, VOLTA_ARCO, VOLTA_SAI), k), 30)
    # rodovia leste-oeste (embaixo)
    for y in (40, -40):
        pass
    _poli(d, cam, [(-L, 0), (L, 0)], 150, BORDA)
    _poli(d, cam, [(-L, 0), (L, 0)], 140, ASFALTO)
    if "C" in cfg:
        for k in (0, 2):
            _pista(d, cam, _rot([(-420, 105), (420, 105)], k), 30)
    _tracejado(d, cam, [(-L, 0), (L, 0)], (245, 200, 60), cheio=True)
    for y in (40, -40):
        _tracejado(d, cam, [(-L, y - 20), (L, y - 20)] if y > 0 else [(-L, y + 20), (L, y + 20)], (240, 240, 240))
    # rodovia norte-sul
    if "X" in cfg:
        _poli(d, cam, [(0, -L), (0, L)], 150, BORDA)
        _poli(d, cam, [(0, -L), (0, L)], 140, ASFALTO)
        # faixas de parada
        for k in range(4):
            q = _rot([(-80, 10), (-80, 70)], k)
            d.line([cam.tela(p) for p in q], fill=(250, 250, 250), width=int(8 * esc))
    elif "V" in cfg or "P" in cfg:
        sombra = Image.new("L", (W, H), 0)
        sd = ImageDraw.Draw(sombra)
        q = [cam.tela(p) for p in [(14, -L), (14, L)]]
        sd.line(q, fill=150, width=int(170 * esc))
        sombra = sombra.filter(ImageFilter.GaussianBlur(14 * esc))
        im.paste((20, 25, 20), (0, 0), sombra)
        d = ImageDraw.Draw(im)
        _poli(d, cam, [(0, -L), (0, L)], 160, (200, 200, 195))
        _poli(d, cam, [(0, -L), (0, L)], 140, (82, 86, 94))
        _tracejado(d, cam, [(0, -L), (0, L)], (245, 200, 60), cheio=True)
        _tracejado(d, cam, [(-20, -L), (-20, L)], (240, 240, 240))
        _tracejado(d, cam, [(20, -L), (20, L)], (240, 240, 240))
    return im


def _tracejado(d, cam, seg, cor, cheio=False):
    a, b = cam.tela(seg[0]), cam.tela(seg[1])
    if cheio:
        d.line([a, b], fill=cor, width=max(1, int(4 * cam.esc)))
        return
    n = int(math.hypot(b[0] - a[0], b[1] - a[1]) / 40)
    for k in range(0, n, 2):
        p0 = (a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n)
        p1 = (a[0] + (b[0] - a[0]) * (k + 1) / n, a[1] + (b[1] - a[1]) * (k + 1) / n)
        d.line([p0, p1], fill=cor, width=max(1, int(3 * cam.esc)))


# ---------- carros ----------
def carro(d, cam, pos, ang, cor, tam=1.0, caminhao=False):
    comp, larg = (64, 22) if caminhao else (40, 19)
    comp *= tam
    larg *= tam
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    for dx, dy in [(comp / 2, larg / 2), (comp / 2, -larg / 2), (-comp / 2, -larg / 2), (-comp / 2, larg / 2)]:
        pts.append(cam.tela((pos[0] + dx * ca - dy * sa, pos[1] + dx * sa + dy * ca)))
    d.polygon(pts, fill=cor, outline=(25, 25, 25))
    # para-brisa
    f = 0.18 * comp
    wp = []
    for dx, dy in [(f + 4, larg / 2 - 3), (f + 4, -larg / 2 + 3), (f - 3, -larg / 2 + 3), (f - 3, larg / 2 - 3)]:
        wp.append(cam.tela((pos[0] + dx * ca - dy * sa, pos[1] + dx * sa + dy * ca)))
    d.polygon(wp, fill=(40, 60, 80))


class Transito:
    """Carros em caminhos fixos, com velocidade e espaçamento simples (seguem o da frente)."""

    def __init__(self, nomes, intervalo=1.6, vel=230, seed=1, fase=0.0):
        self.rng = np.random.default_rng(seed)
        self.carros = []
        for nome in nomes:
            t = -self.rng.uniform(0, 30) - fase
            while t < 600:
                self.carros.append({"cam": nome, "t0": t, "cor": CORES[self.rng.integers(len(CORES))],
                                    "v": vel * self.rng.uniform(0.9, 1.1)})
                t += intervalo * self.rng.uniform(0.6, 1.5)

    def desenha(self, d, cam, t, lento=None):
        for c in self.carros:
            s = (t - c["t0"]) * c["v"]
            if lento:
                s = lento(c, s, t)
            path = CAM[c["cam"]]
            if 0 < s < path.L:
                pos, ang = path.em(s)
                carro(d, cam, pos, ang, c["cor"])


def destaque(base, d, cam, nome, s, cor=AMARELO, rastro=True):
    path = CAM[nome]
    pos, ang = path.em(s)
    if rastro:
        pts = [cam.tela(path.em(x)[0]) for x in np.linspace(max(0, s - 700), s, 50)]
        d.line(pts, fill=(255, 230, 120), width=max(2, int(10 * cam.esc)), joint="curve")
    q = cam.tela(pos)
    r = 34 * cam.esc
    d.ellipse((q[0] - r, q[1] - r, q[0] + r, q[1] + r), outline=(255, 255, 255), width=4)
    carro(d, cam, pos, ang, cor, 1.15)
    return pos, ang


# ---------- cenas ----------
class Video:
    def __init__(self, segs):
        self.segs = segs
        self.cenas = []
        for s in segs:
            if s["p"] == "CENA":
                self.cenas.append((s["t0"], s["texto"]))
        self.falas = {}
        k = 0
        for s in segs:
            if s["p"] == "NARRADOR":
                self.falas[k] = s
                k += 1
        self.tr_todos = Transito([f"reto_{n}" for n in "LNOS"], 0.9, 240, 3)
        self.tr_trevo = Transito([f"{t}_{n}" for t in ("reto", "volta", "dir") for n in "LNOS"], 3.2, 200, 5)

    def fala(self, k):
        return self.falas[k]["t0"]

    def cena_em(self, t):
        cur = self.cenas[0]
        for c in self.cenas:
            if c[0] <= t:
                cur = c
        return cur

    def frame(self, t):
        t0, nome = self.cena_em(t)
        tl = t - t0
        base = getattr(self, "c_" + nome)(t, tl)
        seg = None
        for s in self.segs:
            if s["t0"] <= t:
                seg = s
        if seg and seg["p"] == "NARRADOR":
            C.desenha_legenda(base, dict(seg, p="TATI"), t - seg["t0"])
        elif seg and seg["p"] == "TELA":
            self.cta(base, t - seg["t0"], seg["texto"])
        return base.convert("RGB")

    def _mapa(self, cfg, cam):
        return mapa(cfg, round(cam.esc, 3), round(cam.cx, 1), round(cam.cy, 1)).convert("RGBA")

    # --- cenas ---
    def c_gancho(self, t, tl):
        cam = Cam(0.95, 110, 110)
        base = self._mapa("PVDE", cam)
        d = ImageDraw.Draw(base)
        self.tr_trevo.desenha(d, cam, t)
        s = 105 * max(0, tl - 0.5) + S0 - 600
        destaque(base, d, cam, "volta_L", s)
        if tl < 5:
            C.etiqueta(base, "QUERO IR PARA A ESQUERDA", 80, 80, C.BRANCO, 42)
        elif s < S0 + 900:
            C.etiqueta(base, "VIRA, VIRA, VIRA...", 80, 80, AMARELO, 42)
        return base

    def c_titulo(self, t, tl):
        base = Image.new("RGBA", (W, H), C.PRETO + (255,))
        k = C.back_out(tl / 0.6)
        C.texto_c(base, "Por que o trevo te faz virar", W / 2, 420, int(78 * max(0.05, k)), C.BRANCO)
        C.texto_c(base, "à DIREITA", W / 2, 540, int(110 * max(0.05, k)), AMARELO)
        C.texto_c(base, "para ir à esquerda?", W / 2, 660, int(78 * max(0.05, k)), C.BRANCO)
        return base

    def c_cruzamento(self, t, tl):
        cam = Cam(0.9)
        base = self._mapa("X", cam)
        d = ImageDraw.Draw(base)
        verde_lo = (int(tl / 4) % 2 == 0)
        for nome, eixo in (("reto_L", "lo"), ("reto_O", "lo"), ("reto_N", "ns"), ("reto_S", "ns")):
            verde = verde_lo if eixo == "lo" else not verde_lo
            self._fila(d, cam, nome, t, verde)
        # semáforos
        for k, eixo in enumerate(["lo", "ns", "lo", "ns"]):
            verde = verde_lo if eixo == "lo" else not verde_lo
            p = cam.tela(_rot([(-110, 95)], k)[0])
            d.rounded_rectangle((p[0] - 16, p[1] - 34, p[0] + 16, p[1] + 34), 8, fill=(30, 30, 30))
            d.ellipse((p[0] - 10, p[1] - 28, p[0] + 10, p[1] - 8), fill=(230, 50, 40) if not verde else (70, 30, 30))
            d.ellipse((p[0] - 10, p[1] + 8, p[0] + 10, p[1] + 28), fill=(60, 210, 90) if verde else (30, 60, 35))
        return base

    def _fila(self, d, cam, nome, t, verde):
        path = CAM[nome]
        parada = L - 110
        esp = 42
        k = 0
        for j in range(60):
            s = (t - self.cena_em(t)[0] + 14 - j * 1.1) * 220
            if s > path.L or s < 0:
                continue
            if not verde and s > parada - 300:
                fila_pos = parada - k * esp
                if s >= fila_pos:
                    s = fila_pos
                    k += 1
            pos, ang = path.em(s)
            carro(d, cam, pos, ang, CORES[j % len(CORES)])

    def c_viaduto(self, t, tl):
        cam = Cam(0.9)
        base = self._mapa("PV", cam)  # viaduto
        d = ImageDraw.Draw(base)
        self.tr_todos.desenha(d, cam, t)
        if tl > 1:
            C.etiqueta(base, "VIADUTO", 1080, 120, C.BRANCO, 44)
        return base

    def c_direita(self, t, tl):
        cam = Cam(0.72)
        base = self._mapa("PVD", cam)
        d = ImageDraw.Draw(base)
        self.tr_todos.desenha(d, cam, t)
        s = 280 * max(0, tl - 0.3) + L - 900
        destaque(base, d, cam, "dir_L", s, (120, 220, 255))
        C.etiqueta(base, "VIRAR À DIREITA: FÁCIL", 70, 70, (120, 220, 255), 42)
        return base

    def c_esquerda(self, t, tl):
        cam = Cam(0.9, 60, 60)
        tvolta = self.fala(9) - self.cena_em(t)[0]
        cfg = "PVDe" if tl > tvolta - 0.5 else "PVD"
        base = self._mapa(cfg, cam)
        d = ImageDraw.Draw(base)
        self.tr_todos.desenha(d, cam, t)
        if tl < tvolta - 0.5:
            # o jeito proibido: cortar a pista contrária
            a = cam.tela((-300, 40))
            b = cam.tela((-40, 40))
            c = cam.tela((-40, -300))
            d.line([a, b, c], fill=(230, 50, 40), width=10, joint="curve")
            mx, my = cam.tela((-40, -10))
            d.line((mx - 40, my - 40, mx + 40, my + 40), fill=(230, 50, 40), width=14)
            d.line((mx - 40, my + 40, mx + 40, my - 40), fill=(230, 50, 40), width=14)
            C.etiqueta(base, "CORTAR A PISTA CONTRÁRIA = BATIDA", 70, 70, C.BRANCO, 40)
        else:
            tv = tl - (tvolta - 0.5)
            s = S0 - 420 + 120 * tv
            pos, ang = destaque(base, d, cam, "volta_L", s)
            # contador de graus: quanto já virou dentro do arco
            ini = CAM["volta_L"].L - 0  # placeholder para manter a assinatura
            graus = self._graus(s)
            C.etiqueta(base, f"{graus}°", 80, 70, AMARELO, 72)
        return base

    def _graus(self, s):
        path = CAM["volta_L"]
        a0 = path.em(S0 - 10)[1]
        _, a = path.em(s)
        tot = 0.0
        prev = a0
        for x in np.linspace(S0 - 10, s, 120):
            _, ang = path.em(x)
            dd = (ang - prev + 540) % 360 - 180
            tot += dd
            prev = ang
        return int(max(0, min(270, round(tot / 10) * 10)))

    def c_trevo_completo(self, t, tl):
        z = 0.95 - 0.27 * C.ease_out(tl / 4)
        cam = Cam(round(z, 3))
        base = self._mapa("PVDE", cam)
        d = ImageDraw.Draw(base)
        self.tr_trevo.desenha(d, cam, t)
        if tl > 6:
            C.etiqueta(base, "TREVO DE QUATRO FOLHAS", 70, 70, AMARELO, 46)
        return base

    def c_historia(self, t, tl):
        base = Image.new("RGBA", (W, H), (240, 232, 210, 255))
        d = ImageDraw.Draw(base)
        for y in range(0, H, 46):
            d.line((0, y, W, y), fill=(225, 215, 190), width=2)
        t1 = self.fala(14) - self.cena_em(t)[0]
        t2 = self.fala(15) - self.cena_em(t)[0]
        if tl < t2:
            k = C.back_out(tl / 0.6)
            C.painel(base, (330, 150 + (1 - k) * 600, 1590, 880 + (1 - k) * 600), (252, 248, 236), 12)
            C.texto_c(base, "PATENTE DOS EUA Nº 1.173.505", W / 2, 260 + (1 - k) * 600, 52, (60, 50, 40))
            C.texto_c(base, "\"Street crossing\" (cruzamento de ruas)", W / 2, 350 + (1 - k) * 600, 38, (90, 80, 70), extra=False)
            # desenho do trevo em traço, estilo patente
            mini = mapa("PVDE", 0.16, 0.0, 0.0).convert("L").point(lambda v: 255 if v > 110 else 60)
            mini = mini.crop((W / 2 - 230, H / 2 - 210, W / 2 + 230, H / 2 + 250)).convert("RGBA")
            base.alpha_composite(mini, (int(W / 2 - 230), int(420 + (1 - k) * 600)))
            if tl > t1:
                C.etiqueta(base, "Arthur Hale · pedido em 24/05/1915", 380, 790, C.MOSTARDA, 38)
        else:
            tt = tl - t2
            C.painel(base, (330, 200, 1590, 820), C.BRANCO, 24)
            C.texto_c(base, "1929", W / 2, 360, 160, C.VERMELHO, alpha=C.clamp(tt / 0.5))
            C.texto_c(base, "Woodbridge, Nova Jersey", W / 2, 520, 64, C.PRETO, alpha=C.clamp((tt - 0.3) / 0.5))
            C.texto_c(base, "primeiro trevo dos Estados Unidos", W / 2, 620, 44, (100, 100, 100), extra=False,
                      alpha=C.clamp((tt - 0.6) / 0.5))
            if tt > 8:
                C.texto_c(base, "Fonte: Transportation History / HMDB", W / 2, 760, 28, (130, 130, 130), extra=False)
        return base

    def c_entrelacamento(self, t, tl):
        cam = Cam(1.6, 0, 40)
        base = self._mapa("PVDE", cam)
        d = ImageDraw.Draw(base)
        tc = self.cena_em(t)[0]
        trava = C.clamp((t - self.fala(20) - 1.5) / 3.0)

        def lento(c, s, tt):
            if trava <= 0:
                return s
            return s * (1 - 0.85 * trava) + 0.85 * trava * (tt - tc) * 40 + 600 * trava

        self.tr_trevo.desenha(d, cam, t, lento if trava > 0 else None)
        if trava <= 0.2:
            ciclo = (tl % 6)
            s1 = 1500 + 140 * ciclo  # sai da volta e entra na rodovia (volta_S termina na pista leste)
            s2 = 1000 + 140 * ciclo
            destaque(base, d, cam, "volta_S", CAM["volta_S"].L - S0 - 420 + 140 * ciclo, (255, 120, 120), rastro=False)
            destaque(base, d, cam, "volta_L", S0 - 520 + 140 * ciclo, AMARELO, rastro=False)
        # zona de conflito
        if tl > 1.0:
            a = cam.tela((-150, 18))
            b = cam.tela((150, 62))
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(lay).rectangle((a[0], a[1], b[0], b[1]), fill=(230, 50, 40, 70), outline=(230, 50, 40, 255),
                                          width=5)
            base.alpha_composite(lay)
            C.etiqueta(base, "ENTRELAÇAMENTO" if trava < 0.5 else "TRAVOU", 70, 70,
                       C.BRANCO if trava < 0.5 else C.VERMELHO, 46)
        return base

    def c_dados(self, t, tl):
        tq = self.fala(22) - self.cena_em(t)[0]
        if tl < tq:
            base = Image.new("RGBA", (W, H), C.CREME + (255,))
            C.fundo_creme(base, tl)
            C.painel(base, (240, 170, 1680, 860), C.BRANCO, 28)
            C.texto_c(base, "Trevo completo: onde acontecem as batidas", W / 2, 260, 48, C.PRETO)
            k = C.ease_out((tl - 1.0) / 1.2)
            C.texto_c(base, f"{38.9 * k:.1f}%".replace(".", ","), W / 2, 470, 180, C.VERMELHO, alpha=C.clamp(k * 3))
            C.texto_c(base, "das batidas na área de entrelaçamento,", W / 2, 620, 44, C.PRETO, extra=False)
            C.texto_c(base, "o local mais comum nesse tipo de trevo", W / 2, 680, 44, C.PRETO, extra=False)
            C.texto_c(base, "Fonte: Virginia Transportation Research Council, 1999 (relatório 99-R15)", W / 2, 800, 28,
                      (120, 120, 120), extra=False)
            return base
        cam = Cam(1.25, 150, 150)
        base = self._mapa("PVDE", cam)
        d = ImageDraw.Draw(base)
        tt = tl - tq
        path = CAM["volta_L"]
        s = S0 + 60 + 230 * tt
        pos, ang = path.em(s)
        inclina = C.clamp((tt - 1.5) / 0.6)
        carro(d, cam, pos, ang, (230, 230, 235), 1.2, caminhao=True)
        if inclina > 0:
            q = cam.tela(pos)
            C.texto_c(base, "!", q[0] + 70, q[1] - 70, 110, C.VERMELHO, stroke=8, stroke_cor=C.BRANCO)
            C.etiqueta(base, "VOLTA APERTADA + CAMINHÃO RÁPIDO", 70, 70, C.BRANCO, 40)
        return base

    def c_fim_woodbridge(self, t, tl):
        base = Image.new("RGBA", (W, H), (240, 232, 210, 255))
        C.painel(base, (330, 200, 1590, 820), C.BRANCO, 24)
        C.texto_c(base, "Trevo de Woodbridge", W / 2, 330, 64, C.PRETO)
        C.texto_c(base, "1929 – 2006", W / 2, 470, 120, C.PRETO)
        k = C.back_out((tl - 3.5) / 0.4)
        if k > 0:
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            dd = ImageDraw.Draw(lay)
            dd.rounded_rectangle((W / 2 - 330, 560, W / 2 + 330, 700), 14, outline=C.VERMELHO + (255,), width=12)
            C.texto_c(lay, "DEMOLIDO", W / 2, 630, 96, C.VERMELHO)
            cola = lay.rotate(-8, center=(W / 2, 630), resample=Image.BICUBIC)
            base.alpha_composite(cola)
        return base

    def c_solucoes(self, t, tl):
        t0 = self.cena_em(t)[0]
        ts = [self.fala(25), self.fala(26), self.fala(27)]
        if t < ts[0]:
            cfg, txt = "PVDE", "TREVO SOBRECARREGADO"
        elif t < ts[1]:
            cfg, txt = "PVDEC", "1. PISTAS COLETORAS AO LADO"
        elif t < ts[2]:
            cfg, txt = "PVDM", "2. MEIO TREVO"
        else:
            return self._pilha(t, t - ts[2])
        cam = Cam(0.72)
        base = self._mapa(cfg, cam)
        d = ImageDraw.Draw(base)
        self.tr_todos.desenha(d, cam, t)
        C.etiqueta(base, txt, 70, 70, AMARELO if "." in txt else C.BRANCO, 46)
        return base

    def _pilha(self, t, tl):
        cam = Cam(0.8)
        base = self._mapa("PV", cam).convert("RGBA")
        d = ImageDraw.Draw(base)
        cores = [(240, 120, 90), (110, 170, 240), (160, 210, 120), (230, 190, 80)]
        for k in range(4):
            g = C.ease_out((tl - 0.4 - k * 0.5) / 0.6)
            if g <= 0:
                continue
            pts = _rot(_bez((-640, 40), (-120, 40), (40, -120), (40, -640)), k)
            n = max(2, int(len(pts) * g))
            tp = [cam.tela(p) for p in pts[:n]]
            d.line(tp, fill=(30, 30, 30), width=int(40 * cam.esc), joint="curve")
            d.line(tp, fill=cores[k], width=int(30 * cam.esc), joint="curve")
        C.etiqueta(base, "3. VIADUTOS EM VÁRIOS ANDARES", 70, 70, AMARELO, 46)
        return base

    def c_final(self, t, tl):
        z = 0.9 - 0.25 * C.ease_out(tl / 10)
        cam = Cam(round(z, 3))
        base = self._mapa("PVDE", cam)
        d = ImageDraw.Draw(base)
        self.tr_trevo.desenha(d, cam, t)
        return base

    def cta(self, base, tl, texto):
        lay = Image.new("RGBA", (W, H), (0, 0, 0, int(170 * C.clamp(tl / 0.4))))
        base.alpha_composite(lay)
        C.texto_c(base, "Qual trevo da sua cidade", W / 2, 470, 76, C.BRANCO, alpha=C.clamp(tl / 0.4))
        C.texto_c(base, "é o pior?", W / 2, 580, 100, AMARELO, alpha=C.clamp(tl / 0.4))
        C.texto_c(base, "Conta nos comentários", W / 2, 700, 50, C.BRANCO, extra=False, alpha=C.clamp((tl - 0.3) / 0.4))


HOLD = {"gancho": 0.4, "titulo": 2.6, "cruzamento": 0.6, "viaduto": 0.6, "direita": 0.6, "esquerda": 0.6,
        "trevo_completo": 1.0, "historia": 0.6, "entrelacamento": 0.8, "dados": 0.6, "fim_woodbridge": 0.6,
        "solucoes": 0.6, "final": 0.8}


def linha_do_tempo(falas, rel, voz, ouvidas):
    segs, t = [], 0.4
    for i, (pers, texto) in enumerate(falas):
        r = rel[i]
        if pers == "NARRADOR":
            a = int(r["inicio"] * SR)
            trecho = voz[a:a + int(r["dur"] * SR)]
            seg = {"i": i, "p": pers, "texto": texto, "t0": t, "t1": t + r["dur"], "audio": trecho}
            ini, fim = r["inicio"], r["inicio"] + r["dur"]
            minhas = [dict(o, a=o["a"] - ini, b=o["b"] - ini) for o in ouvidas if ini <= (o["a"] + o["b"]) / 2 < fim]
            seg["leg"] = C.blocos_legenda(C.exibe(C.tempos_palavras(texto, minhas)))
            segs.append(seg)
            t += r["dur"] + 0.25
        elif pers == "CENA":
            segs.append({"i": i, "p": "CENA", "texto": texto, "t0": t, "t1": t})
            t += HOLD.get(texto, 0.5)
        else:
            segs.append({"i": i, "p": "TELA", "texto": texto, "t0": t, "t1": t + 4.0})
            t += 4.0
    return segs, t + 0.5


EXIBE_TREVO = [("duzentos e setenta graus", "270°"), ("Noventa,", "90°,"), ("cento e oitenta,", "180°,"),
               ("duzentos e setenta.", "270°."), ("mil novecentos e quinze", "1915"),
               ("mil novecentos e vinte e nove", "1929"), ("dois mil e seis", "2006")]


def mixa(segs, dur, v):
    n = int(dur * SR) + SR
    voz = np.zeros(n)
    fx = np.zeros(n)

    def poe(arr, x, t, g=1.0):
        a = int(t * SR)
        b = min(len(arr), a + len(x))
        if 0 <= a < len(arr):
            arr[a:b] += g * x[:b - a]

    for s in segs:
        if "audio" in s:
            poe(voz, s["audio"], s["t0"])
    for t0, nome in v.cenas:
        poe(fx, C.sfx_whoosh(0.5), max(0, t0 - 0.2), 0.45)
    mus = C.trilha(dur)
    m = np.zeros(n)
    m[:len(mus)] = mus
    envv = np.convolve(np.abs(voz), np.ones(SR // 5) / (SR // 5), "same")
    duck = 1 - 0.75 * np.clip(envv / 0.03, 0, 1)
    duck = np.convolve(duck, np.ones(SR // 10) / (SR // 10), "same")  # sem bombear
    return voz + 0.6 * fx + 0.45 * m * duck


def main():
    pasta, saida = Path(sys.argv[1]), sys.argv[2]
    ini = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
    fim = float(sys.argv[4]) if len(sys.argv) > 4 else None
    C.carrega(pasta)
    C.EXIBE[:0] = EXIBE_TREVO
    rot = json.loads((pasta / "curiosidade_trevo.json").read_text())
    rel = {r["i"]: r for r in json.loads((pasta / "curiosidade_trevo_rel.json").read_text())}
    ouvidas = json.loads((pasta / "curiosidade_trevo_palavras.json").read_text())
    voz = C.le_audio(pasta / "curiosidade_trevo.mp3")
    segs, dur = linha_do_tempo(rot["falas"], rel, voz, ouvidas)
    v = Video(segs)
    fim = min(dur, fim or dur)
    mix = mixa(segs, dur, v)
    wav = Path(saida).with_suffix(".wav")
    import wave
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
        [{"i": s["i"], "p": s["p"], "texto": s["texto"][:40], "t0": round(s["t0"], 2)} for s in segs], ensure_ascii=False))


if __name__ == "__main__":
    main()
