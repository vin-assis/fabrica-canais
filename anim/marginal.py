"""Vídeo: por que a Marginal Tietê para sem semáforo (limite da faixa, congestionamento fantasma,
entradas e saídas, encontro das rodovias, demanda induzida).

python marginal.py <pasta> <saida.mp4> [inicio] [fim]
"""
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

W, H = C.W, C.H
AMARELO = T.AMARELO
ASFALTO = (70, 72, 78)
GRAMA = (110, 160, 90)
RIO = (70, 120, 170)
CORES = [(220, 70, 60), (60, 120, 220), (240, 200, 60), (240, 240, 240), (80, 170, 90), (150, 90, 200),
         (240, 140, 50), (60, 60, 70)]
placa, ano, seta = S.placa, S.ano, J.seta


# --- modelo de velocidade ótima (Bando): carros num anel, sem obstáculo, viram engarrafamento ---
def _simula(n=22, passos=6000, dt=0.05):
    L = 2.0 * n
    x = np.arange(n) * (L / n) + np.random.default_rng(3).normal(0, 0.02, n)
    vmax = 2.0
    V = lambda h: vmax * (np.tanh(h - 2.0) + math.tanh(2.0)) / (1 + math.tanh(2.0))  # noqa: E731
    v = V(np.full(n, L / n))
    xs, vs, acs = [], [], []
    for _ in range(passos):
        h = (np.roll(x, -1) - x) % L
        a = 1.0 * (V(h) - v)
        v = np.maximum(0, v + a * dt)
        x = (x + v * dt) % L
        xs.append(x.copy())
        vs.append(v.copy())
        acs.append(a.copy())
    return L, np.array(xs), np.array(vs), np.array(acs)


SIM = None


def sim_em(s):
    """s em segundos de vídeo; 1 s de vídeo = 6 s de simulação."""
    global SIM
    if SIM is None:
        SIM = _simula()
    L, xs, vs, acs = SIM
    k = int(min(len(xs) - 1, max(0, s * 6 / 0.05)))
    return L, xs[k], vs[k], acs[k]


def carro(d, x, y, cor, ang=0.0, s=1.0, freio=False, caminhao=False):
    c, sn = math.cos(ang), math.sin(ang)
    comp, larg = (70 if caminhao else 44) * s, (26 if caminhao else 22) * s

    def P(px, py):
        return (x + px * c - py * sn, y + px * sn + py * c)
    d.polygon([P(-comp / 2, -larg / 2), P(comp / 2, -larg / 2), P(comp / 2, larg / 2), P(-comp / 2, larg / 2)], fill=cor)
    d.polygon([P(comp / 2 - 14 * s, -larg / 2 + 3 * s), P(comp / 2 - 6 * s, -larg / 2 + 3 * s),
               P(comp / 2 - 6 * s, larg / 2 - 3 * s), P(comp / 2 - 14 * s, larg / 2 - 3 * s)], fill=(40, 50, 60))
    if freio:
        for py in (-larg / 2 + 4 * s, larg / 2 - 4 * s):
            px, pyy = P(-comp / 2, py)
            d.ellipse((px - 7 * s, pyy - 7 * s, px + 7 * s, pyy + 7 * s), fill=(255, 40, 30))


def estrada(base, y0, faixas=4, larg_f=70, rio=True):
    d = ImageDraw.Draw(base)
    d.rectangle((0, 0, W, H), fill=GRAMA)
    if rio:
        d.rectangle((0, y0 - 170, W, y0 - 40), fill=RIO)
    d.rectangle((0, y0, W, y0 + faixas * larg_f), fill=ASFALTO)
    for k in range(1, faixas):
        y = y0 + k * larg_f
        for x in range(0, W, 80):
            d.line((x, y, x + 40, y), fill=(230, 230, 230), width=4)
    d.line((0, y0, W, y0), fill=(240, 240, 240), width=5)
    d.line((0, y0 + faixas * larg_f, W, y0 + faixas * larg_f), fill=(240, 240, 240), width=5)
    return d


def proibido(base, cx, cy, k, desenho):
    if k <= 0:
        return
    d = ImageDraw.Draw(base)
    r = 90 * C.back_out(min(1, k))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 255, 255), outline=(220, 40, 40), width=int(14 * r / 90))
    desenho(d, cx, cy, r)
    d.line((cx - r * 0.7, cy - r * 0.7, cx + r * 0.7, cy + r * 0.7), fill=(220, 40, 40), width=int(14 * r / 90))


def ic_semaforo(d, cx, cy, r):
    d.rounded_rectangle((cx - r * 0.25, cy - r * 0.55, cx + r * 0.25, cy + r * 0.55), int(r * 0.1), fill=(40, 40, 45))
    for j, cor in enumerate(((230, 50, 40), (240, 200, 40), (60, 190, 80))):
        yy = cy - r * 0.35 + j * r * 0.35
        d.ellipse((cx - r * 0.14, yy - r * 0.14, cx + r * 0.14, yy + r * 0.14), fill=cor)


def ic_lombada(d, cx, cy, r):
    d.pieslice((cx - r * 0.6, cy - r * 0.3, cx + r * 0.6, cy + r * 0.5), 180, 360, fill=(240, 200, 40))
    d.line((cx - r * 0.7, cy + r * 0.1, cx + r * 0.7, cy + r * 0.1), fill=(40, 40, 45), width=int(r * 0.08))


def ic_faixa(d, cx, cy, r):
    for j in range(4):
        x = cx - r * 0.5 + j * r * 0.3
        d.rectangle((x, cy - r * 0.45, x + r * 0.16, cy + r * 0.45), fill=(40, 40, 45))


class Video(J.Video):
    def c_gancho(self, t, tl):
        base = Image.new("RGBA", (W, H))
        y0 = 300
        d = estrada(base, y0, faixas=4, larg_f=100)
        for f in range(4):
            for k in range(20):
                x = (k * 112 + f * 40 + 8 * math.sin(t * 0.7 + k)) % (W + 120) - 60
                carro(d, x, y0 + 50 + f * 100, CORES[(k * 3 + f) % len(CORES)], s=1.6, freio=True,
                      caminhao=(k + f) % 9 == 0)
        C.texto_c(base, "RIO TIETÊ", 1480, y0 - 105, 46, C.BRANCO)
        proibido(base, 640, 830, (tl - 1.0) / 0.4, ic_semaforo)
        proibido(base, 960, 830, (tl - 1.8) / 0.4, ic_lombada)
        proibido(base, 1280, 830, (tl - 2.6) / 0.4, ic_faixa)
        if tl > 6:
            placa(base, "1,2 MILHÃO DE VEÍCULOS POR DIA", 700, 195, 48, C.BRANCO)
        ano(base, "MARGINAL TIETÊ")
        return base

    def c_titulo(self, t, tl):
        base = Image.new("RGBA", (W, H), C.PRETO + (255,))
        k = max(0.05, C.back_out(tl / 0.6))
        C.texto_c(base, "Por que a Marginal", W / 2, 330, int(90 * k), C.BRANCO)
        C.texto_c(base, "PARA SEM SEMÁFORO?", W / 2, 480, int(140 * k), AMARELO)
        return base

    def c_faixa(self, t, tl):
        base = Image.new("RGBA", (W, H))
        y0 = 460
        d = estrada(base, y0, faixas=1, larg_f=170, rio=False)
        dens = C.clamp(tl / 9)                       # carros por hora sobe
        gap = 420 - 290 * dens
        vel = 1.0 if dens < 0.65 else max(0.12, 1 - (dens - 0.65) * 2.6)
        off = (t * 420 * vel) % gap
        n = int(W / gap) + 3
        for k in range(n):
            x = -60 + k * gap + off
            carro(d, x, y0 + 85, CORES[k % len(CORES)], s=2.4, freio=vel < 0.6)
        carros_h = int(400 + 2200 * dens)
        C.texto_c(base, f"{carros_h:,}".replace(",", ".") + " carros/hora", 560, 300, 64, C.BRANCO,
                  stroke=8, stroke_cor=(30, 30, 40))
        kmh = int(90 * vel)
        cor = (90, 200, 90) if vel > 0.8 else ((240, 190, 40) if vel > 0.4 else (230, 60, 50))
        C.texto_c(base, f"{kmh} km/h", 1420, 300, 90, cor, stroke=10, stroke_cor=(30, 30, 40))
        placa(base, "LIMITE: PERTO DE 2.000 CARROS POR HORA POR FAIXA", W / 2, 60, 46)
        return base

    def _anel_reto(self, base, t, y0):
        L, x, v, a = sim_em(t)
        d = estrada(base, y0, faixas=1, larg_f=150, rio=False)
        for i in range(len(x)):
            px = 40 + x[i] / L * (W - 80)
            carro(d, px, y0 + 75, CORES[i % len(CORES)], s=1.55, freio=a[i] < -0.08)
        return v

    def c_fantasma(self, t, tl):
        base = Image.new("RGBA", (W, H))
        k2 = self.lt(4, t) if hasattr(self, "lt") else -1   # segunda fala da cena: o experimento no Japão
        if k2 is not None and k2 >= 0:
            return self._anel(base, t, k2)
        self._anel_reto(base, tl + 20, 400)
        placa(base, "CONGESTIONAMENTO FANTASMA", W / 2, 60, 52)
        if tl > 4:
            seta(ImageDraw.Draw(base), 1300, 680, 700, 680, (255, 80, 60), 14)
            C.texto_c(base, "a onda de freada anda pra trás", 1000, 770, 60, C.BRANCO, stroke=8,
                      stroke_cor=(30, 30, 40))
        return base

    def _anel(self, base, t, tl):
        d = ImageDraw.Draw(base)
        d.rectangle((0, 0, W, H), fill=GRAMA)
        cx, cy, R = W / 2, 500, 380
        d.ellipse((cx - R - 60, cy - R - 60, cx + R + 60, cy + R + 60), fill=ASFALTO)
        d.ellipse((cx - R + 60, cy - R + 60, cx + R - 60, cy + R - 60), fill=GRAMA)
        L, x, v, a = sim_em(tl + 4)
        for i in range(len(x)):
            ang = x[i] / L * 2 * math.pi
            carro(d, cx + R * math.cos(ang), cy + R * math.sin(ang), CORES[i % len(CORES)], ang + math.pi / 2,
                  s=1.5, freio=a[i] < -0.08)
        ano(base, "JAPÃO, 2008")
        C.texto_c(base, "22 carros", cx, cy - 30, 70, C.BRANCO, stroke=8, stroke_cor=(30, 30, 40))
        C.texto_c(base, "mesma velocidade", cx, cy + 50, 46, C.BRANCO, stroke=6, stroke_cor=(30, 30, 40))
        return base

    def c_entradas(self, t, tl):
        base = Image.new("RGBA", (W, H))
        y0 = 250
        d = estrada(base, y0, faixas=4, larg_f=95, rio=False)
        # alça de entrada e de saída
        d.polygon([(200, H), (440, H), (920, y0 + 380), (680, y0 + 380)], fill=ASFALTO)
        d.polygon([(1080, y0 + 380), (1320, y0 + 380), (1820, H), (1580, H)], fill=ASFALTO)
        for f in range(4):
            for k in range(12):
                x = (k * 175 + f * 60 + t * 160) % (W + 120) - 60
                frei = 620 < x < 1500 and (k + f) % 2 == 0
                carro(d, x, y0 + 47 + f * 95, CORES[(k + f * 2) % len(CORES)], s=1.5, freio=frei)
        for j in range(3):
            f = ((t * 0.35 + j / 3) % 1)
            sx = 310 + (800 - 310) * f
            sy = H - 40 - (H - 40 - (y0 + 330 - 140 * C.clamp((f - 0.7) / 0.3))) * f
            carro(d, sx, sy, (240, 200, 60), -0.75, s=1.5, freio=True)
            ex = 1200 + 500 * f
            ey = y0 + 330 + (H - y0 - 370) * f
            carro(d, ex, ey, (80, 170, 220), 0.8, s=1.5, freio=f < 0.3)
        C.texto_c(base, "ENTRADA", 420, H - 80, 50, C.BRANCO, stroke=6, stroke_cor=(30, 30, 40))
        C.texto_c(base, "SAÍDA", 1560, H - 80, 50, C.BRANCO, stroke=6, stroke_cor=(30, 30, 40))
        placa(base, "CADA TROCA DE FAIXA É UMA FREADA", W / 2, 60, 50)
        return base

    def c_rodovias(self, t, tl):
        base = J.ceu((230, 235, 225), (215, 225, 210))
        d = ImageDraw.Draw(base)
        y = 640
        d.rectangle((0, y - 30, W, y + 30), fill=ASFALTO)
        d.rectangle((0, y - 90, W, y - 50), fill=RIO)
        C.texto_c(base, "MARGINAL TIETÊ", W / 2, y + 80, 52, (40, 40, 50))
        rods = [("Castello", 260, 1), ("Anhanguera", 420, -1), ("Bandeirantes", 820, -1), ("Fernão Dias", 1180, -1),
                ("Dutra", 1560, -1), ("Ayrton Senna", 1620, 1)]
        for i, (nome, x, lado) in enumerate(rods):
            k = C.clamp((tl - 0.8 - i * 0.6) / 0.5)
            if k <= 0:
                continue
            ye = y + (40 if lado > 0 else -90)
            yf = ye + lado * (190 if lado > 0 else 300) * k
            xf = x + (120 if lado > 0 else -100) * k
            d.line((x, ye, xf, yf), fill=ASFALTO, width=36)
            C.texto_c(base, nome, xf, yf + (40 if lado > 0 else -40), 42, (30, 30, 40), stroke=6,
                      stroke_cor=(255, 255, 255))
        for k in range(10):
            x = (k * 210 + t * 180) % (W + 140) - 70
            carro(d, x, y - 14 if k % 2 else y + 14, (230, 120, 40) if k % 3 == 0 else (200, 200, 205),
                  math.pi if k % 2 else 0, s=1.2, caminhao=k % 3 == 0)
        placa(base, "O PONTO DE ENCONTRO DAS RODOVIAS", W / 2, 60, 52)
        return base

    def c_induzida(self, t, tl):
        base = Image.new("RGBA", (W, H))
        y0 = 360
        d = estrada(base, y0, faixas=4, larg_f=95, rio=False)
        sai = C.clamp((tl - 2) / 2.5)
        entra = C.clamp((tl - 5) / 3)
        for f in range(4):
            for k in range(16):
                x = (k * 130 + f * 40 + t * 60) % (W + 120) - 60
                caminhao = (k + f) % 3 == 0
                if caminhao:
                    if sai > 0.99:
                        if entra > ((k * 7 + f) % 10) / 10:
                            carro(d, x, y0 + 47 + f * 95, CORES[(k + f) % len(CORES)], s=1.5, freio=True)
                        continue
                    yy = y0 + 47 + f * 95 - sai * 600
                    carro(d, x, yy, (230, 120, 40), s=1.5, caminhao=True)
                else:
                    carro(d, x, y0 + 47 + f * 95, CORES[(k + f) % len(CORES)], s=1.5, freio=True)
        if tl > 2:
            C.texto_c(base, "caminhões vão pro Rodoanel", W / 2, 220, 56, C.BRANCO, stroke=8, stroke_cor=(30, 30, 40))
        if tl > 6:
            placa(base, "DEMANDA INDUZIDA", W / 2, 830, 60, C.BRANCO)
        placa(base, "POR QUE NÃO BASTA ALARGAR?", W / 2, 60, 52)
        return base

    def c_final(self, t, tl):
        base = Image.new("RGBA", (W, H))
        y0 = 260
        d = estrada(base, y0, faixas=6, larg_f=95)
        for f in range(6):
            for k in range(18):
                x = (k * 112 + f * 35 + 6 * math.sin(t + k)) % (W + 120) - 60
                carro(d, x, y0 + 47 + f * 95, CORES[(k * 5 + f) % len(CORES)], s=1.5, freio=True)
        return base

    def cta(self, base, tl, texto):
        lay = Image.new("RGBA", (W, H), (0, 0, 0, int(170 * C.clamp(tl / 0.4))))
        base.alpha_composite(lay)
        C.texto_c(base, "Qual via da sua cidade", W / 2, 470, 80, C.BRANCO, alpha=C.clamp(tl / 0.4))
        C.texto_c(base, "é a pior?", W / 2, 580, 100, AMARELO, alpha=C.clamp(tl / 0.4))
        C.texto_c(base, "Conta nos comentários e se inscreve", W / 2, 700, 50, C.BRANCO, extra=False,
                  alpha=C.clamp((tl - 0.3) / 0.4))


HOLD = {"gancho": 0.4, "titulo": 2.6, "faixa": 0.5, "fantasma": 0.5, "entradas": 0.5, "rodovias": 0.5,
        "induzida": 0.5, "final": 0.8}
NOME = "curiosidade_marginal"
EXIBE = [("um milhão e duzentos mil", "1,2 milhão"), ("dois mil carros", "2.000 carros"),
         ("dois mil e oito", "2008"), ("vinte e dois", "22")]


def main():
    J.main_generico(sys.modules[__name__])


if __name__ == "__main__":
    main()
