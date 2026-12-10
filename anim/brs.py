"""Vídeo 3: por que a BR-101 se chama 101 (o número da estrada federal é um endereço).

Mapa do Brasil com os estados (contornos do arquivo brazil-states.geojson, projeto click_that_hood, licença aberta)
e traçados SIMPLIFICADOS das rodovias, ligando cidades por onde elas passam.

python brs.py <pasta> <saida.mp4> [inicio] [fim]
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
FUNDO = (30, 36, 46)
TERRA = (96, 158, 92)
TERRA2 = (84, 142, 82)
DIV = (150, 200, 140)
COR = {0: (255, 150, 60), 1: (90, 170, 255), 2: (255, 214, 0), 3: (240, 90, 170), 4: (235, 235, 235)}
NOME_TIPO = {0: "RADIAL", 1: "LONGITUDINAL", 2: "TRANSVERSAL", 3: "DIAGONAL", 4: "LIGAÇÃO"}

GEO = Path(__file__).parent.parent / "assets" / "mapas" / "brazil-states.geojson"

# cidades (lon, lat)
CID = {
    "Brasília": (-47.88, -15.79), "Belém": (-48.49, -1.46), "Imperatriz": (-47.49, -5.52),
    "Fortaleza": (-38.54, -3.72), "Barreiras": (-45.0, -12.15), "Ilhéus": (-39.05, -14.79),
    "Belo Horizonte": (-43.94, -19.92), "Rio de Janeiro": (-43.17, -22.91), "Uberlândia": (-48.28, -18.92),
    "Santos": (-46.33, -23.96), "Goiânia": (-49.25, -16.68), "Campo Grande": (-54.62, -20.47),
    "Cuiabá": (-56.1, -15.6), "Cáceres": (-57.68, -16.07), "Natal": (-35.21, -5.79), "Touros": (-35.46, -5.2),
    "João Pessoa": (-34.86, -7.12), "Recife": (-34.88, -8.05), "Maceió": (-35.73, -9.66), "Aracaju": (-37.07, -10.91),
    "Vitória": (-40.31, -20.32), "Ubatuba": (-45.07, -23.43), "Joinville": (-48.85, -26.3),
    "Florianópolis": (-48.55, -27.6), "Osório": (-50.27, -29.89), "São José do Norte": (-52.04, -32.01),
    "Feira de Santana": (-38.97, -12.27), "Gov. Valadares": (-41.95, -18.85), "São Paulo": (-46.63, -23.55),
    "Curitiba": (-49.27, -25.43), "Porto Alegre": (-51.23, -30.03), "Jaguarão": (-53.38, -32.56),
    "Marabá": (-49.12, -5.37), "Araguaína": (-48.2, -7.19), "Gurupi": (-49.07, -11.73),
    "S. J. do Rio Preto": (-49.38, -20.81), "Ourinhos": (-49.87, -22.98), "União da Vitória": (-51.09, -26.23),
    "Erechim": (-52.27, -27.63), "Aceguá": (-54.16, -31.87), "Cabedelo": (-34.83, -6.98),
    "Campina Grande": (-35.88, -7.23), "Picos": (-41.47, -7.08), "Floriano": (-43.02, -6.77), "Balsas": (-46.04, -7.53),
    "Altamira": (-52.21, -3.2), "Itaituba": (-55.98, -4.27), "Humaitá": (-63.02, -7.51), "Lábrea": (-64.8, -7.26),
    "Paranaguá": (-48.51, -25.52), "Ponta Grossa": (-50.16, -25.09), "Guarapuava": (-51.46, -25.39),
    "Cascavel": (-53.46, -24.96), "Foz do Iguaçu": (-54.59, -25.52), "Rio Branco": (-67.81, -9.97),
    "Porto Velho": (-63.9, -8.76), "Vilhena": (-60.15, -12.74), "Rondonópolis": (-54.64, -16.47),
    "Jataí": (-51.71, -17.88), "Limeira": (-47.4, -22.56), "São Mateus": (-39.86, -18.72), "Ipatinga": (-42.54, -19.47),
    "Pouso Alegre": (-45.94, -22.23), "Navegantes": (-48.65, -26.9), "Blumenau": (-49.07, -26.92),
    "Rio do Sul": (-49.64, -27.21), "Campos Novos": (-51.22, -27.4), "Palmas": (-48.33, -10.18),
    "Porto Nacional": (-48.42, -10.7), "Porto Seguro": (-39.06, -16.45), "Ponte Alta": (-47.5, -10.75),
    "Uruaçu": (-49.14, -14.52), "São Miguel do Araguaia": (-50.16, -13.27), "Bela Vista": (-56.52, -22.1),
}
ROD = {
    "010": ["Brasília", "Ponte Alta", "Imperatriz", "Belém"],
    "020": ["Brasília", "Barreiras", "Picos", "Fortaleza"],
    "030": ["Brasília", "Ilhéus"],
    "040": ["Brasília", "Belo Horizonte", "Rio de Janeiro"],
    "050": ["Brasília", "Uberlândia", "Santos"],
    "060": ["Brasília", "Goiânia", "Campo Grande", "Bela Vista"],
    "070": ["Brasília", "Cuiabá", "Cáceres"],
    "080": ["Brasília", "Uruaçu", "São Miguel do Araguaia"],
    "101": ["Touros", "Natal", "João Pessoa", "Recife", "Maceió", "Aracaju", "Feira de Santana", "Porto Seguro",
            "Vitória", "Rio de Janeiro", "Ubatuba", "Santos", "Joinville", "Florianópolis", "Osório",
            "São José do Norte"],
    "116": ["Fortaleza", "Feira de Santana", "Gov. Valadares", "Rio de Janeiro", "São Paulo", "Curitiba",
            "Porto Alegre", "Jaguarão"],
    "153": ["Marabá", "Araguaína", "Gurupi", "Goiânia", "S. J. do Rio Preto", "Ourinhos", "União da Vitória",
            "Erechim", "Aceguá"],
    "230": ["Cabedelo", "Campina Grande", "Picos", "Floriano", "Balsas", "Marabá", "Altamira", "Itaituba",
            "Humaitá", "Lábrea"],
    "277": ["Paranaguá", "Curitiba", "Ponta Grossa", "Guarapuava", "Cascavel", "Foz do Iguaçu"],
    "364": ["Rio Branco", "Porto Velho", "Vilhena", "Cuiabá", "Rondonópolis", "Jataí", "Limeira"],
    "381": ["São Mateus", "Gov. Valadares", "Ipatinga", "Belo Horizonte", "Pouso Alegre", "São Paulo"],
    "470": ["Navegantes", "Blumenau", "Rio do Sul", "Campos Novos"],
}
# a 101 passa no litoral do Sudeste sem ir a Santos; ajuste simples do traçado
ROD["101"] = [c for c in ROD["101"] if c not in ("Santos", "Feira de Santana")]
ROD["101"].insert(ROD["101"].index("Joinville"), "Paranaguá")


def _carrega_estados():
    g = json.loads(GEO.read_text())
    est = {}
    for f in g["features"]:
        sig = f["properties"].get("sigla") or f["properties"].get("name")
        geom = f["geometry"]
        polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
        est[sig] = [p[0] for p in polys]
    return est


ESTADOS = None
LAT0 = math.cos(math.radians(14))


class Cam:
    """lon/lat -> tela. esc = pixels por grau; (lon, lat) do centro."""
    def __init__(self, esc=26.0, lon=-52.0, lat=-14.6):
        self.esc, self.lon, self.lat = esc, lon, lat

    def tela(self, p):
        return (W / 2 + (p[0] - self.lon) * self.esc * LAT0, H / 2 - (p[1] - self.lat) * self.esc)


CAM_BR = (26.0, -48.5, -14.6)   # Brasil inteiro, deixando espaço do lado direito para o painel


@lru_cache(64)
def base_mapa(esc, lon, lat, destaque=""):
    global ESTADOS
    if ESTADOS is None:
        ESTADOS = _carrega_estados()
    cam = Cam(esc, lon, lat)
    s = 2
    im = Image.new("RGB", (W * s, H * s), FUNDO)
    d = ImageDraw.Draw(im)
    for sig, polys in ESTADOS.items():
        cor = (150, 200, 110) if sig == destaque else TERRA
        for p in polys:
            pts = [tuple(v * s for v in cam.tela(q)) for q in p[::2]]
            if len(pts) > 2:
                d.polygon(pts, fill=cor, outline=DIV, width=3)
    return im.resize((W, H), Image.LANCZOS)


def tracado(nome, n=160):
    """Polilinha suavizada (Catmull-Rom) pelas cidades, com n pontos igualmente espaçados."""
    p = [CID[c] for c in ROD[nome]]
    if len(p) == 2:
        pts = [(p[0][0] + (p[1][0] - p[0][0]) * k / 40, p[0][1] + (p[1][1] - p[0][1]) * k / 40) for k in range(41)]
    else:
        ext = [p[0]] + p + [p[-1]]
        pts = []
        for i in range(1, len(ext) - 2):
            p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
            for k in range(20):
                t = k / 20
                pts.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t
                                      + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in (0, 1)))
        pts.append(p[-1])
    seg = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(pts), axis=0).T))]
    alvo = np.linspace(0, seg[-1], n)
    arr = np.array(pts)
    return list(zip(np.interp(alvo, seg, arr[:, 0]), np.interp(alvo, seg, arr[:, 1])))


TRAC = {k: tracado(k) for k in ROD}


def estrada(base, cam, nome, frac=1.0, larg=9, alpha=1.0, rotulo=True, lado=1, no_fim=False):
    frac = C.clamp(frac)
    if frac <= 0:
        return
    pts = TRAC[nome]
    m = max(2, int(len(pts) * frac))
    tp = [cam.tela(q) for q in pts[:m]]
    cor = COR[int(nome[0])]
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    a = int(255 * alpha)
    d.line(tp, fill=(20, 20, 20, a), width=larg + 6, joint="curve")
    d.line(tp, fill=cor + (a,), width=larg, joint="curve")
    for q in (tp[0], tp[-1]):
        d.ellipse((q[0] - larg * 0.5 - 3, q[1] - larg * 0.5 - 3, q[0] + larg * 0.5 + 3, q[1] + larg * 0.5 + 3),
                  fill=(20, 20, 20, a))
    base.alpha_composite(lay)
    if rotulo and frac > 0.25 and alpha > 0.3:
        q = tp[-1] if (frac < 1 or no_fim) else tp[len(tp) // 2]
        escudo(base, "BR-" + nome, q[0] + 14 * lado, q[1] - 26, cor, 30, alpha, direita=lado < 0)


def escudo(base, txt, x, y, cor, tam=30, alpha=1.0, centro=False, direita=False):
    f = C.fonte(tam, True)
    d0 = ImageDraw.Draw(base)
    lw = d0.textlength(txt, font=f)
    if centro:
        x -= lw / 2 + 12
    elif direita:
        x -= lw + 24
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    a = int(255 * alpha)
    d.rounded_rectangle((x, y, x + lw + 24, y + tam * 1.45), 10, fill=(255, 255, 255, a), outline=cor + (a,), width=5)
    d.text((x + 12, y + tam * 0.08), txt, font=f, fill=(30, 30, 30, a))
    base.alpha_composite(lay)


def ponto(base, cam, nome, txt=True, cor=(255, 255, 255), r=9):
    x, y = cam.tela(CID[nome])
    d = ImageDraw.Draw(base)
    d.ellipse((x - r - 3, y - r - 3, x + r + 3, y + r + 3), fill=(20, 20, 20))
    d.ellipse((x - r, y - r, x + r, y + r), fill=cor)
    if txt:
        f = C.fonte(26, True)
        d.text((x + r + 8, y - 18), nome, font=f, fill=(255, 255, 255), stroke_width=4, stroke_fill=(20, 20, 20))


def numero_grande(base, nome, cx, cy, tam, k_tipo=0.0, k_onde=0.0, alpha=1.0):
    """BR-101 grande, com o 1º algarismo e os 2 últimos podendo acender."""
    f = C.fonte(tam, True)
    d = ImageDraw.Draw(base)
    partes = [("BR-", (255, 255, 255)), (nome[0], COR[int(nome[0])] if k_tipo > 0 else (255, 255, 255)),
              (nome[1:], AMARELO if k_onde > 0 else (255, 255, 255))]
    larg = sum(d.textlength(p, font=f) for p, _ in partes)
    x = cx - larg / 2
    pos = []
    for txt, cor in partes:
        lw = d.textlength(txt, font=f)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(lay).text((x, cy - tam * 0.62), txt, font=f, fill=cor + (int(255 * alpha),),
                                 stroke_width=8, stroke_fill=(20, 20, 20, int(255 * alpha)))
        base.alpha_composite(lay)
        pos.append((x, lw))
        x += lw
    return pos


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
        """tempo desde o começo da fala k"""
        return t - self.fala(k)

    def mapa(self, cam_t=CAM_BR, destaque=""):
        esc, lon, lat = cam_t
        cam = Cam(round(esc, 1), round(lon, 2), round(lat, 2))
        return base_mapa(cam.esc, cam.lon, cam.lat, destaque).convert("RGBA"), cam

    def painel(self, base, x0=1340):
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(lay).rounded_rectangle((x0, 40, W - 40, H - 200), 30, fill=(20, 24, 32, 215))
        base.alpha_composite(lay)
        return (x0 + W - 40) / 2

    # ---- cenas ----
    def c_gancho(self, t, tl):
        base, cam = self.mapa()
        for i, (nome, k0) in enumerate((("101", 0.2), ("153", 2.6), ("230", 5.0))):
            estrada(base, cam, nome, (tl - k0) / 1.8)
        if tl > 8.5:
            cx = self.painel(base)
            C.texto_c(base, "?", cx, 380, int(260 * C.back_out((tl - 8.5) / 0.5)) + 1, AMARELO)
        return base

    def c_titulo(self, t, tl):
        base = Image.new("RGBA", (W, H), C.PRETO + (255,))
        k = max(0.05, C.back_out(tl / 0.6))
        C.texto_c(base, "Por que a", W / 2, 360, int(76 * k), C.BRANCO)
        C.texto_c(base, "BR-101", W / 2, 500, int(150 * k), AMARELO)
        C.texto_c(base, "se chama 101?", W / 2, 650, int(76 * k), C.BRANCO)
        return base

    def c_regra(self, t, tl):
        base = Image.new("RGBA", (W, H), FUNDO + (255,))
        a2 = self.lt(3, t)   # "O primeiro algarismo diz..."
        a3 = self.lt(4, t)   # "São cinco tipos"
        if a3 < 0:
            pos = numero_grande(base, "101", W / 2, 400, 230, k_tipo=a2 - 0.3, k_onde=a2 - 2.6)
            if a2 > 0.3:
                x, lw = pos[1]
                C.texto_c(base, "TIPO", x + lw / 2, 600, 62, COR[1], alpha=C.clamp((a2 - 0.3) / 0.4))
            if a2 > 2.6:
                x, lw = pos[2]
                C.texto_c(base, "ONDE", x + lw / 2, 600, 62, AMARELO, alpha=C.clamp((a2 - 2.6) / 0.4))
            if a2 < 0:
                C.texto_c(base, "DECRETO-LEI · 1967", W / 2, 700, 46, C.BRANCO, extra=False,
                          alpha=C.clamp(self.lt(2, t) / 0.5))
        else:
            numero_grande(base, "101", W / 2, 230, 120)
            for i in range(5):
                k = C.back_out((a3 - 0.6 - 0.45 * i) / 0.5)
                if k <= 0:
                    continue
                cx = 260 + i * 350
                lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                ImageDraw.Draw(lay).rounded_rectangle((cx - 150, 420, cx + 150, 720), 28, fill=COR[i] + (255,))
                base.alpha_composite(lay)
                C.texto_c(base, str(i), cx, 530, int(150 * k) + 1, C.PRETO)
                C.texto_c(base, NOME_TIPO[i], cx, 660, 34 if i != 1 else 28, C.PRETO, extra=True)
        return base

    def c_radiais(self, t, tl):
        z = C.ease_out(tl / 2)
        base, cam = self.mapa(CAM_BR)
        a6 = self.lt(6, t)   # relógio
        a7 = self.lt(7, t)   # 010 e 040
        nomes = ["010", "020", "030", "040", "050", "060", "070", "080"]
        for i, n in enumerate(nomes):
            if a6 < 0:
                fr = (tl - 1.0 - 0.35 * i) / 1.2
                estrada(base, cam, n, fr, rotulo=False)
            else:
                foco = (n in ("010", "040")) and a7 > 0
                apagada = a7 > 0 and not foco
                estrada(base, cam, n, 1.0, alpha=0.35 if apagada else 1.0,
                        rotulo=(a6 > 0.5 + 0.4 * i) and (not apagada), no_fim=True,
                        lado=-1 if n in ("050", "060", "070", "080") else 1)
        ponto(base, cam, "Brasília", cor=AMARELO, r=12)
        if a7 > 0:
            ponto(base, cam, "Belém")
            if a7 > 3.5:
                ponto(base, cam, "Rio de Janeiro")
        if 0 < a6 and a7 < 0:
            # mostrador de relógio em volta de Brasília
            bx, by = cam.tela(CID["Brasília"])
            d = ImageDraw.Draw(base)
            r = 120
            d.ellipse((bx - r, by - r, bx + r, by + r), outline=(255, 255, 255), width=4)
            ang = -90 + 360 * C.clamp(a6 / 4.5)
            d.line((bx, by, bx + 0.9 * r * math.cos(math.radians(ang)), by + 0.9 * r * math.sin(math.radians(ang))),
                   fill=AMARELO, width=8)
            d.arc((bx - r - 22, by - r - 22, bx + r + 22, by + r + 22), -90, ang, fill=AMARELO, width=6)
        cx = self.painel(base)
        C.texto_c(base, "0", cx, 200, 150, COR[0])
        C.texto_c(base, "RADIAIS", cx, 330, 52, C.BRANCO)
        C.texto_c(base, "saem de Brasília", cx, 400, 34, C.BRANCO, extra=False)
        if a7 > 0:
            escudo(base, "BR-010", cx, 500, COR[0], 44, centro=True)
            C.texto_c(base, "1ª no relógio: norte", cx, 600, 30, C.BRANCO, extra=False)
        if a7 > 3.5:
            escudo(base, "BR-040", cx, 680, COR[0], 44, centro=True)
        return base

    def c_longitudinais(self, t, tl):
        base, cam = self.mapa(CAM_BR)
        a9, a10, a11 = self.lt(9, t), self.lt(10, t), self.lt(11, t)
        # régua do 0 (leste) ao 99 (oeste) em cima do mapa
        d = ImageDraw.Draw(base)
        xl, xo = cam.tela((-34.8, 0))[0], cam.tela((-73.9, 0))[0]
        y = 90
        if a9 > -0.5:
            k = C.ease_out((a9 + 0.5) / 1.0)
            d.line((xl, y, xl + (xo - xl) * k, y), fill=(255, 255, 255), width=6)
            f = C.fonte(32, True)
            for v in (0, 50, 99):
                if v == 50:
                    xv = cam.tela(CID["Brasília"])[0]
                else:
                    xv = xl + (xo - xl) * v / 99
                if (xv - xl) / (xo - xl) <= k + 0.01:
                    d.line((xv, y - 16, xv, y + 16), fill=(255, 255, 255), width=5)
                    d.text((xv, y - 30), str(v).zfill(2), font=f, fill=AMARELO, anchor="mb",
                           stroke_width=4, stroke_fill=(20, 20, 20))
            d.text((xl, y + 26), "LESTE", font=C.fonte(24, False), fill=(255, 255, 255), anchor="mt")
            d.text((xo, y + 26), "OESTE", font=C.fonte(24, False), fill=(255, 255, 255), anchor="mt")
        estrada(base, cam, "101", (tl - 0.8) / 2.0, alpha=1.0 if a11 < 0 else 0.4)
        if a11 > 0:
            estrada(base, cam, "153", a11 / 2.0, lado=-1)
            bx, _ = cam.tela(CID["Brasília"])
            d.line((bx, y + 10, bx, H - 200), fill=(255, 255, 255), width=3)
        ponto(base, cam, "Brasília", txt=a11 > 0, cor=AMARELO, r=10)
        cx = self.painel(base)
        C.texto_c(base, "1", cx, 200, 150, COR[1])
        C.texto_c(base, "LONGITUDINAIS", cx, 330, 44, C.BRANCO)
        C.texto_c(base, "de norte a sul", cx, 400, 34, C.BRANCO, extra=False)
        if a10 > 0:
            numero_grande(base, "101", cx, 560, 90, 1, 1)
            C.texto_c(base, "01 = colada no mar", cx, 650, 30, C.BRANCO, extra=False)
        if a11 > 0:
            numero_grande(base, "153", cx, 760, 90, 1, 1)
        return base

    def c_transversais(self, t, tl):
        base, cam = self.mapa(CAM_BR)
        a13, a14, a15 = self.lt(13, t), self.lt(14, t), self.lt(15, t)
        d = ImageDraw.Draw(base)
        yn, ys = cam.tela((0, 5.2))[1], cam.tela((0, -33.7))[1]
        x = 70
        if a13 > -0.5:
            k = C.ease_out((a13 + 0.5) / 1.0)
            d.line((x, yn, x, yn + (ys - yn) * k), fill=(255, 255, 255), width=6)
            f = C.fonte(30, True)
            for v, lab in ((0, "00"), (1, "99")):
                yv = yn + (ys - yn) * v
                if v <= k + 0.01:
                    d.line((x - 14, yv, x + 14, yv), fill=(255, 255, 255), width=5)
                    d.text((x + 24, yv), lab, font=f, fill=AMARELO, anchor="lm", stroke_width=4,
                           stroke_fill=(20, 20, 20))
            d.text((x, yn - 20), "NORTE", font=C.fonte(24, False), fill=(255, 255, 255), anchor="mb")
            d.text((x, ys + 20), "SUL", font=C.fonte(24, False), fill=(255, 255, 255), anchor="mt")
        if a14 > 0:
            estrada(base, cam, "230", a14 / 2.5)
            if a14 > 2.5:
                ponto(base, cam, "Cabedelo", r=7)
                ponto(base, cam, "Lábrea", r=7)
        if a15 > 0:
            estrada(base, cam, "277", a15 / 1.5)
        cx = self.painel(base)
        C.texto_c(base, "2", cx, 200, 150, COR[2])
        C.texto_c(base, "TRANSVERSAIS", cx, 330, 46, C.BRANCO)
        C.texto_c(base, "de leste a oeste", cx, 400, 34, C.BRANCO, extra=False)
        if a14 > 0:
            numero_grande(base, "230", cx, 560, 90, 1, 1)
            C.texto_c(base, "30 = lá em cima", cx, 650, 30, C.BRANCO, extra=False)
        if a15 > 0:
            numero_grande(base, "277", cx, 760, 90, 1, 1)
            C.texto_c(base, "77 = lá embaixo", cx, 850, 30, C.BRANCO, extra=False)
        return base

    def c_diagonais(self, t, tl):
        base, cam = self.mapa(CAM_BR)
        a17, a18 = self.lt(17, t), self.lt(18, t)
        if a18 > 0:
            estrada(base, cam, "364", a18 / 2.0)
            estrada(base, cam, "381", (a18 - 2.4) / 1.5, lado=1)
        cx = self.painel(base)
        C.texto_c(base, "3", cx, 200, 150, COR[3])
        C.texto_c(base, "DIAGONAIS", cx, 330, 52, C.BRANCO)
        if a17 > 0:
            d = ImageDraw.Draw(base)
            al = C.clamp(a17 / 0.4)
            C.texto_c(base, "PAR", cx - 130, 470, 48, AMARELO, alpha=al)
            C.texto_c(base, "ÍMPAR", cx + 130, 470, 48, AMARELO, alpha=C.clamp((a17 - 2.0) / 0.4))
            d.line((cx - 200, 540, cx - 60, 680), fill=COR[3], width=14)
            d.polygon([(cx - 60, 680), (cx - 100, 670), (cx - 70, 640)], fill=COR[3])
            C.texto_c(base, "NO para SE", cx - 130, 730, 30, C.BRANCO, extra=False)
            if a17 > 2.0:
                d.line((cx + 200, 540, cx + 60, 680), fill=COR[3], width=14)
                d.polygon([(cx + 60, 680), (cx + 100, 670), (cx + 70, 640)], fill=COR[3])
                C.texto_c(base, "NE para SO", cx + 130, 730, 30, C.BRANCO, extra=False)
        return base

    def c_ligacao(self, t, tl):
        z = C.ease_out(tl / 2.5)
        esc = 26 + (95 - 26) * z
        lon = -48.5 + (-49.8 + 48.5) * z
        lat = -14.6 + (-27.0 + 14.6) * z
        base, cam = self.mapa((esc, lon, lat), destaque="SC" if z > 0.9 else "")
        estrada(base, cam, "101", 1, larg=12, rotulo=z > 0.95)
        estrada(base, cam, "116", 1, larg=12, rotulo=z > 0.95, alpha=0.9)
        estrada(base, cam, "470", (tl - 2.6) / 1.5, larg=14)
        cx = self.painel(base)
        C.texto_c(base, "4", cx, 200, 150, COR[4])
        C.texto_c(base, "LIGAÇÃO", cx, 330, 52, C.BRANCO)
        C.texto_c(base, "liga uma BR", cx, 400, 34, C.BRANCO, extra=False)
        C.texto_c(base, "a outra", cx, 445, 34, C.BRANCO, extra=False)
        return base

    def c_teste(self, t, tl):
        a21, a22 = self.lt(21, t), self.lt(22, t)
        if a21 < 0:
            base = Image.new("RGBA", (W, H), FUNDO + (255,))
            k = max(0.05, C.back_out(tl / 0.5))
            numero_grande(base, "116", W / 2, 470, int(240 * k))
            C.texto_c(base, "?", W / 2 + 520 * k, 470, int(200 * k), AMARELO)
            return base
        base, cam = self.mapa(CAM_BR)
        cx = self.painel(base)
        numero_grande(base, "116", cx, 220, 110, k_tipo=a21 - 0.2, k_onde=a21 - 3.5)
        if a21 > 0.2:
            C.texto_c(base, "1 = norte a sul", cx, 380, 36, COR[1], alpha=C.clamp((a21 - 0.2) / 0.4))
        if a21 > 3.5:
            C.texto_c(base, "16 = perto do mar", cx, 450, 36, AMARELO, alpha=C.clamp((a21 - 3.5) / 0.4))
        estrada(base, cam, "101", 1, alpha=0.5, rotulo=a21 > 5)
        if a22 > -0.3:
            estrada(base, cam, "116", (a22 + 0.3) / 1.5, lado=-1)
        if a22 > 1.2:
            k = C.ease_out((a22 - 1.2) / 0.4)
            d = ImageDraw.Draw(base)
            p1, p2, p3 = (cx - 70, 640), (cx - 15, 700), (cx + 85, 570)
            d.line([p1, p2], fill=(120, 230, 120), width=26)
            if k > 0.4:
                d.line([p2, (p2[0] + (p3[0] - p2[0]) * k, p2[1] + (p3[1] - p2[1]) * k)], fill=(120, 230, 120), width=26)
        return base

    def c_estados(self, t, tl):
        z = C.ease_out(tl / 1.5)
        esc = 26 + (60 - 26) * z
        lon = -48.5 + (-46.5 + 48.5) * z
        lat = -14.6 + (-18.6 + 14.6) * z
        base, cam = self.mapa((esc, lon, lat), destaque="MG")
        if tl > 1.5:
            cx, cy = cam.tela((-44.6, -18.3))
            C.etiqueta(base, "MG", cx - 50, cy - 30, AMARELO, 52)
            C.etiqueta(base, "MESMA LÓGICA NAS ESTRADAS ESTADUAIS", 60, 60, C.BRANCO, 40)
        return base

    def c_final(self, t, tl):
        z = 1 - 0.08 * C.ease_out(tl / 10)
        base, cam = self.mapa((26 * z, -50.5, -14.6))
        for i, n in enumerate(["010", "020", "030", "040", "050", "060", "070", "080", "101", "116", "153",
                               "230", "277", "364", "381", "470"]):
            estrada(base, cam, n, (tl - 0.15 * i) / 1.2, rotulo=False, larg=7)
        ponto(base, cam, "Brasília", txt=False, cor=AMARELO, r=10)
        return base

    def cta(self, base, tl, texto):
        lay = Image.new("RGBA", (W, H), (0, 0, 0, int(170 * C.clamp(tl / 0.4))))
        base.alpha_composite(lay)
        C.texto_c(base, "Qual BR passa", W / 2, 470, 80, C.BRANCO, alpha=C.clamp(tl / 0.4))
        C.texto_c(base, "na sua cidade?", W / 2, 580, 100, AMARELO, alpha=C.clamp(tl / 0.4))
        C.texto_c(base, "Comenta que eu te digo o tipo", W / 2, 700, 50, C.BRANCO, extra=False,
                  alpha=C.clamp((tl - 0.3) / 0.4))

    def frame(self, t):
        b = super().frame(t)
        d = ImageDraw.Draw(b)
        if self.cena_em(t)[1] not in ("titulo", "regra", "teste"):
            d.text((24, H - 30), "traçados simplificados", font=C.fonte(20, False), fill=(220, 220, 220))
        return b


HOLD = {"gancho": 0.4, "titulo": 2.6, "regra": 0.5, "radiais": 1.2, "longitudinais": 1.0, "transversais": 1.0,
        "diagonais": 0.8, "ligacao": 2.5, "teste": 0.8, "estados": 1.2, "final": 1.0}

EXIBE_BRS = [("mil novecentos e sessenta e sete", "1967"), ("Zero, um, dois, três e quatro.", "0, 1, 2, 3 e 4."),
             ("noventa e nove", "99"), ("cinquenta e três", "53"), ("setenta e sete.", "77."),
             ("cinquenta", "50"), ("dezesseis,", "16,"), ("trinta:", "30:")]


def main():
    import subprocess
    import wave
    pasta, saida = Path(sys.argv[1]), sys.argv[2]
    ini = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
    fim = float(sys.argv[4]) if len(sys.argv) > 4 else None
    T.HOLD.clear()
    T.HOLD.update(HOLD)
    C.carrega(pasta)
    C.EXIBE[:0] = EXIBE_BRS
    nome = "curiosidade_brs"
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
