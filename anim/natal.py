"""Clipe "Natal na Casa da Vovó" (Turma do Dico): xote em lista. A cada "toc, toc" a porta abre
e chega alguém com um prato; no refrão as luzinhas piscam no "plim"; no fim o Dico chega sem
nada e dá um abraço na vovó.

python natal.py <pasta_assets> <saida.mp4> [inicio] [fim]
"""
import json
import math
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
import cresci_ep as C  # noqa: E402
import dico_tema as D  # noqa: E402
import pao_vovo as PV  # noqa: E402

W, H = D.W, D.H
AMARELO, AZUL, ROSA, VERDE = D.AMARELO, D.AZUL, D.ROSA, D.VERDE
VERM = PV.VERM
ROXO = (60, 40, 90)

LETRA = """Toc, toc, quem chegou?
É o vovô com o panetone!
Toc, toc, quem chegou?
É a Lili com pão de mel!
Plim, plim, plim, é Natal
na casa da vovó!
Tem calor, ventilador,
e ninguém fica só!
Toc, toc, quem chegou?
É o papai com a farofa!
Toc, toc, quem chegou?
É a mamãe com a salada!
Plim, plim, plim, é Natal
na casa da vovó!
Tem calor, ventilador,
e ninguém fica só!
E o Dico, o que trouxe?
Trouxe nada, trouxe nada...
Trouxe um abraço apertado,
que é o presente mais gostoso!
Plim, plim, plim, é Natal
na casa da vovó!
Tem calor, ventilador,
e ninguém fica só!
Plim, plim, plim, é Natal
na casa da vovó!
Tem calor, ventilador,
e ninguém fica só!
Feliz Natal!"""

# quem chega, com qual prato, e onde fica na sala
CHEGADAS = [("avo", "vovô", "panetone", 640, 360), ("lili", "lili", "pao_de_mel", 460, 1260),
            ("pai", "papai", "farofa", 660, 180), ("mae", "mamãe", "salada", 620, 1440)]
X_VOVO = 820
CORES_LUZ = [(255, 70, 70), (255, 210, 60), (80, 200, 120), (80, 160, 255), (255, 120, 200)]


# ---------- desenhos ----------
def prato(base, nome, cx, cy, s=1.0):
    d = ImageDraw.Draw(base)
    d.ellipse((cx - 120 * s, cy - 18 * s, cx + 120 * s, cy + 30 * s), fill=(245, 245, 250), outline=(170, 170, 190),
              width=max(2, int(5 * s)))
    if nome == "panetone":
        d.rounded_rectangle((cx - 80 * s, cy - 130 * s, cx + 80 * s, cy), 18 * s, fill=(200, 140, 60))
        d.chord((cx - 88 * s, cy - 190 * s, cx + 88 * s, cy - 70 * s), 180, 360, fill=(150, 85, 35))
        for k in range(-2, 3):
            d.ellipse((cx + k * 30 * s - 7 * s, cy - 90 * s, cx + k * 30 * s + 7 * s, cy - 76 * s), fill=(120, 60, 30))
        d.rectangle((cx - 80 * s, cy - 40 * s, cx + 80 * s, cy - 20 * s), fill=(220, 60, 60))
    elif nome == "pao_de_mel":
        for i, (dx, dy) in enumerate([(-60, 0), (60, 0), (0, -50)]):
            x, y = cx + dx * s, cy - 30 * s + dy * s
            d.ellipse((x - 50 * s, y - 32 * s, x + 50 * s, y + 32 * s), fill=(110, 60, 35))
            d.arc((x - 40 * s, y - 26 * s, x + 40 * s, y + 10 * s), 200, 340, fill=(250, 240, 230),
                  width=max(2, int(6 * s)))
    elif nome == "farofa":
        d.chord((cx - 110 * s, cy - 110 * s, cx + 110 * s, cy + 20 * s), 0, 180, fill=(240, 200, 120))
        d.chord((cx - 100 * s, cy - 120 * s, cx + 100 * s, cy - 30 * s), 180, 360, fill=(225, 175, 90))
        for k in range(14):
            x = cx + ((k * 37) % 180 - 90) * s
            y = cy - 75 * s + ((k * 23) % 40 - 20) * s
            d.ellipse((x - 7 * s, y - 7 * s, x + 7 * s, y + 7 * s), fill=(190, 120, 60) if k % 2 else (240, 120, 60))
    elif nome == "salada":
        d.chord((cx - 110 * s, cy - 110 * s, cx + 110 * s, cy + 20 * s), 0, 180, fill=(150, 210, 240))
        for k in range(7):
            x = cx + (k - 3) * 28 * s
            d.ellipse((x - 34 * s, cy - 130 * s + (k % 2) * 18 * s, x + 34 * s, cy - 60 * s), fill=(90, 190, 90))
        for x in (-50, 10, 60):
            d.ellipse((cx + x * s - 16 * s, cy - 110 * s, cx + x * s + 16 * s, cy - 78 * s), fill=(230, 60, 60))


def arvore(base, cx, by, t, plim=0.0):
    d = ImageDraw.Draw(base)
    d.rectangle((cx - 30, by - 90, cx + 30, by), fill=(120, 75, 40))
    for k, (w, y0) in enumerate([(300, by - 90), (240, by - 250), (170, by - 400)]):
        d.polygon([(cx - w, y0), (cx + w, y0), (cx, y0 - 260)], fill=(40, 140 + 15 * k, 70))
    for k in range(18):
        a = k * 2.4
        y = by - 130 - (k * 31) % 500
        larg = 280 * (1 - (by - 90 - y) / 700)
        x = cx + math.sin(a) * larg * 0.8
        cor = CORES_LUZ[k % 5]
        acesa = 0.55 + 0.45 * math.sin(t * 5 + k) if plim <= 0 else 1.0
        cor = tuple(int(c * acesa + 255 * plim * 0.3) for c in cor)
        r = 16 + 8 * plim
        d.ellipse((x - r, y - r, x + r, y + r), fill=tuple(min(255, c) for c in cor))
    # estrela
    pts = []
    for k in range(10):
        r = 70 if k % 2 == 0 else 30
        a = -math.pi / 2 + k * math.pi / 5
        pts.append((cx + r * math.cos(a), by - 660 + r * math.sin(a)))
    d.polygon(pts, fill=(255, 215, 60), outline=(200, 150, 20))


def varal_luzes(base, t, plim=0.0):
    d = ImageDraw.Draw(base)
    pts = [(x, 60 + 40 * math.sin(x / 300)) for x in range(0, W + 40, 40)]
    d.line(pts, fill=(40, 60, 40), width=5)
    for k, x in enumerate(range(40, W, 110)):
        y = 70 + 40 * math.sin(x / 300)
        acesa = (k + int(t * 4)) % 3 != 0 if plim <= 0 else True
        cor = CORES_LUZ[k % 5] if acesa else tuple(c // 3 for c in CORES_LUZ[k % 5])
        r = 18 + 10 * plim
        d.ellipse((x - r * 0.7, y, x + r * 0.7, y + r * 2), fill=cor)
        if acesa and plim > 0:
            lay = Image.new("RGBA", (W, H))
            ImageDraw.Draw(lay).ellipse((x - 60, y - 40, x + 60, y + 80), fill=cor + (int(70 * plim),))
            base.alpha_composite(lay)


def porta(base, cx, by, abre=0.0, treme=0.0):
    d = ImageDraw.Draw(base)
    d.rectangle((cx - 230, by - 820, cx + 230, by), fill=(90, 60, 40))           # batente
    d.rectangle((cx - 200, by - 790, cx + 200, by), fill=(255, 240, 200))       # luz de fora
    larg = 400 * (1 - 0.85 * abre)
    dx = 8 * math.sin(treme * 60) * (treme > 0)
    d.rectangle((cx - 200 + dx, by - 790, cx - 200 + larg + dx, by), fill=(170, 100, 50), outline=(110, 65, 30),
                width=8)
    if larg > 120:
        for y0 in (by - 740, by - 380):
            d.rectangle((cx - 170 + dx, y0, cx - 230 + larg + dx, y0 + 300), outline=(130, 80, 40), width=6)
        d.ellipse((cx - 230 + larg - 10 + dx, by - 420, cx - 230 + larg + 20 + dx, by - 390), fill=(240, 200, 60))
    # guirlanda
    d.ellipse((cx - 90 + dx * (1 - abre), by - 720, cx + 90, by - 540), outline=(40, 150, 70), width=34)
    d.ellipse((cx - 22, by - 575, cx + 22, by - 540), fill=(220, 50, 50))


def ventilador(base, cx, cy, t, k=1.0, s=1.0):
    if k <= 0.02:
        return
    d = ImageDraw.Draw(base)
    s *= k
    d.rectangle((cx - 12 * s, cy, cx + 12 * s, cy + 220 * s), fill=(210, 210, 220))
    d.ellipse((cx - 80 * s, cy + 200 * s, cx + 80 * s, cy + 240 * s), fill=(200, 200, 215))
    d.ellipse((cx - 130 * s, cy - 130 * s, cx + 130 * s, cy + 130 * s), outline=(170, 170, 190), width=int(10 * s) + 1)
    for j in range(3):
        a = t * 14 + j * 2 * math.pi / 3
        p1 = (cx + 110 * s * math.cos(a - 0.35), cy + 110 * s * math.sin(a - 0.35))
        p2 = (cx + 110 * s * math.cos(a + 0.35), cy + 110 * s * math.sin(a + 0.35))
        d.polygon([(cx, cy), p1, p2], fill=(120, 190, 240))
    d.ellipse((cx - 22 * s, cy - 22 * s, cx + 22 * s, cy + 22 * s), fill=(90, 150, 210))


def coracoes(base, cx, cy, t, k=1.0):
    for j in range(6):
        ph = (t * 0.5 + j / 6) % 1
        x = cx + 260 * math.sin(j * 1.7 + ph * 2)
        y = cy - 380 * ph
        s = (0.6 + 0.4 * math.sin(j)) * k * (1 - ph * 0.4)
        if s <= 0.05:
            continue
        lay = Image.new("RGBA", (W, H))
        d = ImageDraw.Draw(lay)
        r = 30 * s
        a = int(230 * (1 - ph))
        d.ellipse((x - 2 * r, y - r, x, y + r), fill=(240, 80, 110, a))
        d.ellipse((x, y - r, x + 2 * r, y + r), fill=(240, 80, 110, a))
        d.polygon([(x - 2 * r, y + 0.2 * r), (x + 2 * r, y + 0.2 * r), (x, y + 2.4 * r)], fill=(240, 80, 110, a))
        base.alpha_composite(lay)


# ---------- clipe ----------
class Clipe(PV.Clipe):
    def __init__(self, palavras):
        self.ouvidas = palavras
        self.linhas, self.pal = D.alinha(palavras, LETRA)
        tp = self.t_pal
        lim = lambda w: w["w"].lower().strip('",.!?:…')  # noqa: E731
        # o reconhecimento ouve "tóqui" e "limpinho": acerta o tempo dessas palavras pelo que foi ouvido
        ouv_toc, ouv_plim = [], []
        for o in palavras:
            x = o["w"].lower().strip('",.!?:…')
            if x.startswith(("tóqui", "toqui", "toc")):
                ouv_toc.append((o["a"], o["b"]))
            elif x.startswith("limpinho"):
                meio = (o["a"] + o["b"]) / 2
                ouv_plim += [(o["a"], meio), (meio, o["b"])]
            elif x.startswith(("limp", "plim")):
                ouv_plim.append((o["a"], o["b"]))
        for chave, ouv in (("toc", ouv_toc), ("plim", ouv_plim)):
            meus = [w for w in self.pal if lim(w).startswith(chave)]
            if len(meus) == len(ouv):
                for w, (a, b_) in zip(meus, ouv):
                    w["a"], w["b"] = a, b_
            else:
                print("aviso:", chave, len(meus), "na letra,", len(ouv), "ouvidos", flush=True)
        self.tocs = [w["a"] for w in self.pal if lim(w).startswith("toc")]
        self.plims = [w["a"] for w in self.pal if lim(w).startswith("plim")]
        m = {}
        # cada chegada: o primeiro "toc" do par, e o nome de quem chegou
        t = 0.0
        self.chegadas = []
        for nome, chave, prato_, alt, x in CHEGADAS:
            toc = tp("toc", t)
            quem = tp(chave, toc)
            self.chegadas.append(dict(nome=nome, prato=prato_, alt=alt, x=x, toc=toc, quem=tp("quem", toc), chega=quem))
            t = quem + 0.5
        m["dico"] = tp("dico", t)
        m["abraco"] = tp("abraço", m["dico"])
        m["refrao_final"] = tp("plim", m["abraco"])
        m["feliz"] = tp("feliz", m["refrao_final"] + 10)
        m["fim"] = self.pal[-1]["b"] + 0.6
        self.marcas = m
        # refrões: do primeiro plim de cada bloco ao "só"
        self.refroes = []
        for w in self.pal:
            if lim(w) == "só" and self.refroes is not None:
                ini = max([p for p in self.plims if p < w["a"]], default=None)
                blocos = [p for p in self.plims if p < w["a"] and (not self.refroes or p > self.refroes[-1][1])]
                if blocos:
                    self.refroes.append((blocos[0], w["b"] + 0.3))
        self.batem = []
        print("chegadas", [(c["nome"], round(c["toc"], 1), round(c["chega"], 1)) for c in self.chegadas],
              "marcas", m, "refrões", [(round(a, 1), round(b, 1)) for a, b in self.refroes], flush=True)

    def plim(self, t):
        return max([max(0.0, 1 - (t - p) / 0.45) for p in self.plims if p <= t] + [0.0])

    def gesto(self, t):
        f = ((t - D.FASE) / D.BEAT) % 2.0
        sw = math.sin(math.pi * f)
        m = self.marcas
        if m["abraco"] - 0.2 <= t < m["refrao_final"]:
            return dict(braco_e=-120, braco_d=120, cabeca=4 * sw)
        if m["dico"] <= t < m["abraco"]:
            return dict(braco_e=-60, braco_d=60, cabeca=10 * math.sin(t * 6))   # mãos vazias, "nada"
        return dict(braco_e=-30 - 25 * sw, braco_d=30 - 25 * sw, perna_e=-5 * sw, perna_d=-5 * sw, cabeca=5 * sw)

    def no_refrao(self, t):
        return any(a - 0.1 <= t < b for a, b in self.refroes)

    def sala(self, b, t, ate=None, dico=False, plim=0.0):
        b.paste(D.fundo("sala"))
        varal_luzes(b, t, plim)
        arvore(b, 1700, 1000, t, plim)
        sw = math.sin(math.pi * ((t - D.FASE) / D.BEAT))
        D.cola(b, D.boneco("vovo", 600), X_VOVO, 1010 - abs(D.pulo(t, 18)), 1.0, rot=3 * sw)
        for c in self.chegadas:
            if t >= c["chega"] and (ate is None or c["chega"] <= ate):
                g = C.back_out((t - c["chega"]) / 0.5)
                self.pessoa(b, t, c["nome"], c["alt"], c["x"], fase=0.5)
                prato(b, c["prato"], c["x"], 1010 - c["alt"] * 0.42 + (1 - g) * 200, 0.7)
        if dico:
            self.dico(b, t, 1060, 1010, 560)

    def frame(self, t):
        m = self.marcas
        b = Image.new("RGBA", (W, H))
        pl = self.plim(t)
        cena = None
        for c in self.chegadas:
            if c["toc"] - 0.15 <= t < c["chega"] - 0.1:
                cena = ("porta", c)
            elif c["chega"] - 0.1 <= t < c["chega"] + 2.0:
                cena = ("chegou", c)
        if t < self.chegadas[0]["toc"] - 0.15:
            self.sala(b, t)
            k = C.back_out((t - 0.4) / 0.6)
            C.texto_c(b, "Natal na Casa", W / 2, 300, int(130 * max(0.05, k)), AMARELO, stroke=12, stroke_cor=ROXO)
            C.texto_c(b, "da Vovó", W / 2, 440, int(150 * max(0.05, k)), VERM, stroke=12, stroke_cor=ROXO)
        elif cena and cena[0] == "porta":
            c = cena[1]
            b.paste(D.fundo("sala"))
            varal_luzes(b, t)
            batidas = [x for x in self.tocs if c["toc"] - 0.1 <= x <= t]
            treme = max([max(0.0, 0.25 - (t - x)) for x in batidas] + [0.0])
            abre = C.ease_out((t - c["quem"] - 0.3) / 0.6) if t > c["quem"] else 0.0
            porta(b, W / 2, 1060, abre, treme)
            for i, x in enumerate(batidas[-2:]):
                PV.onomato(b, "TOC!", W / 2 - 360 + 720 * (i % 2), 330, C.back_out((t - x) / 0.2), (150, 90, 40), 150,
                           rot=(-10, 10)[i % 2])
            if t > c["quem"]:
                D.balao(b, "Quem chegou?", W / 2, 180, 90, ROXO, C.back_out((t - c["quem"]) / 0.25))
        elif cena and cena[0] == "chegou":
            c = cena[1]
            cores = {"avo": ((255, 200, 120), (255, 225, 170)), "lili": ((250, 170, 210), (255, 205, 230)),
                     "pai": ((140, 200, 255), (190, 225, 255)), "mae": ((170, 230, 170), (210, 245, 210))}
            b.alpha_composite(PV.raios(*cores[c["nome"]], t))
            g = C.back_out((t - c["chega"]) / 0.45)
            self.pessoa(b, t, c["nome"], c["alt"] * 1.7, W / 2 - 180, by=1250)
            prato(b, c["prato"], W / 2 + 330, 760 + (1 - g) * 500, 1.7)
            nome = {"avo": "Vovô", "lili": "Lili", "pai": "Papai", "mae": "Mamãe"}[c["nome"]]
            C.texto_c(b, nome + "!", W / 2, 150, int(130 * max(0.05, g)), AMARELO, stroke=12, stroke_cor=ROXO)
        elif m["dico"] - 0.15 <= t < m["abraco"] - 0.15:
            b.alpha_composite(PV.raios((255, 215, 80), (255, 235, 150), t))
            self.dico(b, t, W / 2, 1450, 1150)
            k = C.back_out((t - m["dico"] - 1.4) / 0.3)
            PV.onomato(b, "?", W / 2 + 380, 300, k, ROXO, 220)
        elif m["abraco"] - 0.15 <= t < m["refrao_final"] - 0.15:
            b.paste(D.fundo("sala"))
            varal_luzes(b, t)
            D.cola(b, D.boneco("vovo", 1000), W / 2 + 170, 1330, 1.0, rot=-4)
            self.dico(b, t, W / 2 - 170, 1400, 900)
            coracoes(b, W / 2, 520, t, C.clamp((t - m["abraco"]) / 0.5))
            k = C.back_out((t - m["abraco"] - 0.6) / 0.4)
            C.texto_c(b, "Um abraço!", W / 2, 170, int(120 * max(0.05, k)), ROSA, stroke=12, stroke_cor=ROXO)
        elif self.no_refrao(t):
            finais = t >= m["refrao_final"] - 0.15
            # alterna plano aberto com close da vovó a cada 2 compassos
            close = int((t - D.FASE) / (4 * D.BEAT)) % 3 == 1
            if close:
                b.alpha_composite(PV.raios((255, 120, 120), (255, 175, 175), t))
                D.cola(b, D.boneco("vovo", 1150), W / 2 - 250, 1450, D.squash(t), rot=5 * math.sin(t * 3))
                ventilador(b, W / 2 + 450, 520, t, 1.0, 1.4)
            else:
                self.sala(b, t, dico=finais, plim=pl)
                if not finais:
                    ventilador(b, 1040, 560, t, 1.0, 0.65)
            ult = max([p for p in self.plims if p <= t], default=None)
            if ult is not None and t - ult < 0.6:
                i = self.plims.index(ult) % 3
                PV.onomato(b, "PLIM!", (520, 960, 1400)[i], 300, C.back_out((t - ult) / 0.2), AMARELO, 170)
        elif t >= m["feliz"] - 0.15:
            self.sala(b, t, dico=True, plim=0.6 + 0.4 * math.sin(t * 6))
            k = C.back_out((t - m["feliz"]) / 0.5)
            C.texto_c(b, "Feliz Natal!", W / 2, 380, int(190 * max(0.05, k)), VERM, stroke=14, stroke_cor=(255, 255, 255))
            if t > m["fim"] - 1.2:
                C.texto_c(b, "Turma do Dico", W / 2, 560, 90, AMARELO, stroke=10, stroke_cor=ROXO)
        else:
            self.sala(b, t, dico=t >= m["refrao_final"])
        if t < m["fim"]:
            D.karaoke(b, self.linhas, t)
        return b.convert("RGB")


def main():
    pasta, saida = Path(sys.argv[1]), sys.argv[2]
    ini = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
    fim = float(sys.argv[4]) if len(sys.argv) > 4 else None
    D.carrega(pasta)
    D.BEAT = 60 / 100
    mp3 = pasta / "natal_vovo.mp3"
    print("fase da batida", D.acha_batida(mp3), flush=True)
    pal = json.loads((pasta / "natal_vovo_palavras.json").read_text())
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp3)],
                               capture_output=True, text=True).stdout)
    fim = min(dur, fim or dur)
    clipe = Clipe(pal)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(D.FPS), "-i", "-", "-ss", str(ini), "-t", str(fim - ini), "-i", str(mp3),
                           "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000",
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
