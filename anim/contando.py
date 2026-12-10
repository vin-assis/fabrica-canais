"""Clipe "Contando até Dez" (Turma do Dico): marchinha de contar. Cada número traz uma fila de
bichos que fazem o som deles; no refrão, a mão abre um dedo de cada vez.

python contando.py <pasta_assets> <saida.mp4> [inicio] [fim]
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
import vovo_cochilou as VC  # noqa: E402

W, H = D.W, D.H
AMARELO, AZUL, ROSA, VERDE = D.AMARELO, D.AZUL, D.ROSA, D.VERDE
VERM = PV.VERM
ROXO = (60, 40, 90)

REFRAO = """Abre a mão, conta comigo,
um dedinho de cada vez!
Abre a mão, conta comigo,
até dez, até dez!"""
LETRA = "\n".join([REFRAO,
                   "Um sapinho pulou: tchibum!\nDois patinhos: quá, quá!\nTrês gatinhos: miau, miau!\nQuatro cachorros: au, au!",
                   REFRAO,
                   "Cinco abelhas: zum, zum!\nSeis vaquinhas: muuu!\nSete porquinhos: oinc, oinc!\nOito galinhas: có, có!",
                   REFRAO,
                   "Nove passarinhos: piu, piu...\nE o dez? Quem é o dez?\nDez amigos da Turma do Dico!\nPula, pula, pula, êêê!",
                   REFRAO, REFRAO])

# número, palavra-chave da letra, bicho, som, cor do fundo
BICHOS = [(1, "sapinho", "sapo", "TCHIBUM!", (150, 220, 170)), (2, "patinhos", "pato", "QUÁ, QUÁ!", (170, 215, 255)),
          (3, "gatinhos", "gato", "MIAU!", (255, 205, 150)), (4, "cachorros", "cachorro", "AU, AU!", (225, 200, 170)),
          (5, "abelhas", "abelha", "ZUM, ZUM!", (255, 235, 140)), (6, "vaquinhas", "vaca", "MUUU!", (200, 235, 190)),
          (7, "porquinhos", "porco", "OINC!", (255, 200, 215)), (8, "galinhas", "galinha", "CÓ, CÓ!", (255, 225, 180)),
          (9, "passarinhos", "passaro", "PIU, PIU!", (190, 225, 255))]


def bicho(base, tipo, x, by, s=1.0, t=0.0):
    """Bichos desenhados à mão, simples; (x, by) = chão."""
    if tipo == "gato":
        VC.gato(base, x + 60 * s, by, 0.9 * s)
        return
    if tipo == "cachorro":
        VC.cachorro(base, x + 60 * s, by, 0.75 * s, boca=abs(math.sin(t * 8)))
        return
    d = ImageDraw.Draw(base)
    olho = lambda ox, oy, r=12: (d.ellipse((ox - r * s, oy - r * s, ox + r * s, oy + r * s), fill=(255, 255, 255)),  # noqa: E731
                                 d.ellipse((ox - r * 0.55 * s, oy - r * 0.55 * s, ox + r * 0.55 * s, oy + r * 0.55 * s),
                                           fill=(30, 30, 30)))
    if tipo == "sapo":
        c = (80, 180, 80)
        d.ellipse((x - 110 * s, by - 130 * s, x + 110 * s, by), fill=c)
        for dx in (-55, 55):
            d.ellipse((x + dx * s - 32 * s, by - 175 * s, x + dx * s + 32 * s, by - 110 * s), fill=c)
            olho(x + dx * s, by - 145 * s, 20)
        d.arc((x - 60 * s, by - 110 * s, x + 60 * s, by - 50 * s), 20, 160, fill=(40, 100, 40), width=int(6 * s) + 1)
    elif tipo == "pato":
        d.ellipse((x - 100 * s, by - 120 * s, x + 80 * s, by), fill=(255, 220, 60))
        d.ellipse((x - 130 * s, by - 210 * s, x - 30 * s, by - 110 * s), fill=(255, 220, 60))
        d.polygon([(x - 130 * s, by - 160 * s), (x - 190 * s, by - 150 * s), (x - 130 * s, by - 135 * s)],
                  fill=(250, 140, 40))
        olho(x - 95 * s, by - 170 * s, 10)
        d.chord((x - 40 * s, by - 100 * s, x + 60 * s, by - 30 * s), 180, 360, fill=(240, 200, 40))
    elif tipo == "abelha":
        y = by - 160 * s + 20 * s * math.sin(t * 9 + x)
        for dx in (-30, 25):
            d.ellipse((x + dx * s - 35 * s, y - 95 * s, x + dx * s + 35 * s, y - 25 * s), fill=(220, 240, 255))
        d.ellipse((x - 90 * s, y - 50 * s, x + 90 * s, y + 50 * s), fill=(255, 205, 40))
        for dx in (-30, 15, 55):
            d.rectangle((x + dx * s - 10 * s, y - 48 * s, x + dx * s + 10 * s, y + 48 * s), fill=(40, 35, 30))
        olho(x - 60 * s, y - 10 * s, 11)
    elif tipo == "vaca":
        d.rounded_rectangle((x - 120 * s, by - 170 * s, x + 110 * s, by - 50 * s), 50 * s, fill=(250, 250, 250))
        for dx in (-95, -30, 60, 90):
            d.rectangle((x + dx * s - 13 * s, by - 70 * s, x + dx * s + 13 * s, by), fill=(250, 250, 250))
        for (sx, sy, r) in ((-20, -130, 30), (50, -100, 24)):
            d.ellipse((x + (sx - r) * s, by + (sy - r) * s, x + (sx + r) * s, by + (sy + r) * s), fill=(40, 40, 40))
        d.ellipse((x - 210 * s, by - 250 * s, x - 90 * s, by - 120 * s), fill=(250, 250, 250))
        d.ellipse((x - 220 * s, by - 175 * s, x - 120 * s, by - 115 * s), fill=(250, 180, 190))
        for dx in (-205, -115):
            d.polygon([(x + dx * s, by - 235 * s), (x + (dx - 10) * s, by - 280 * s), (x + (dx + 20) * s, by - 245 * s)],
                      fill=(230, 210, 160))
        olho(x - 175 * s, by - 205 * s, 11)
        olho(x - 130 * s, by - 205 * s, 11)
    elif tipo == "porco":
        p = (255, 170, 190)
        d.ellipse((x - 110 * s, by - 160 * s, x + 110 * s, by - 20 * s), fill=p)
        for dx in (-70, 60):
            d.rectangle((x + dx * s - 14 * s, by - 50 * s, x + dx * s + 14 * s, by), fill=p)
        d.ellipse((x - 190 * s, by - 210 * s, x - 70 * s, by - 90 * s), fill=p)
        for dx in (-180, -100):
            d.polygon([(x + dx * s, by - 190 * s), (x + (dx + 15) * s, by - 235 * s), (x + (dx + 35) * s, by - 195 * s)],
                      fill=(240, 140, 165))
        d.ellipse((x - 200 * s, by - 160 * s, x - 145 * s, by - 120 * s), fill=(240, 130, 160))
        olho(x - 140 * s, by - 175 * s, 10)
    elif tipo == "galinha":
        d.ellipse((x - 90 * s, by - 150 * s, x + 90 * s, by - 10 * s), fill=(255, 255, 250))
        d.ellipse((x - 120 * s, by - 230 * s, x - 40 * s, by - 130 * s), fill=(255, 255, 250))
        for k in range(3):
            d.ellipse((x + (-110 + k * 22) * s, by - 255 * s, x + (-88 + k * 22) * s, by - 222 * s), fill=(230, 50, 50))
        d.polygon([(x - 120 * s, by - 185 * s), (x - 160 * s, by - 175 * s), (x - 120 * s, by - 165 * s)],
                  fill=(250, 180, 40))
        olho(x - 90 * s, by - 195 * s, 9)
        d.line((x - 20 * s, by - 10 * s, x - 20 * s, by), fill=(250, 180, 40), width=int(6 * s) + 1)
        d.line((x + 20 * s, by - 10 * s, x + 20 * s, by), fill=(250, 180, 40), width=int(6 * s) + 1)
    elif tipo == "passaro":
        y = by - 30 * s
        d.ellipse((x - 70 * s, y - 100 * s, x + 70 * s, y), fill=(80, 150, 240))
        d.ellipse((x - 100 * s, y - 140 * s, x - 20 * s, y - 60 * s), fill=(80, 150, 240))
        asa = 30 * math.sin(t * 14 + x)
        d.polygon([(x - 10 * s, y - 60 * s), (x + 60 * s, y - (90 + asa) * s), (x + 50 * s, y - 40 * s)], fill=(50, 110, 200))
        d.polygon([(x - 100 * s, y - 105 * s), (x - 135 * s, y - 98 * s), (x - 100 * s, y - 90 * s)], fill=(250, 180, 40))
        olho(x - 70 * s, y - 110 * s, 9)


def mao(base, cx, cy, n, s=1.0):
    """Mão aberta com n dedos levantados (até 5); n > 5 desenha duas mãos."""
    for m in range(2 if n > 5 else 1):
        dedos = min(5, n - 5 * m)
        x0 = cx + (m - (0.5 if n > 5 else 0)) * 300 * s
        d = ImageDraw.Draw(base)
        pele = (200, 140, 100)
        d.rounded_rectangle((x0 - 110 * s, cy - 40 * s, x0 + 110 * s, cy + 170 * s), 60 * s, fill=pele)
        for k in range(5):
            ang = -70 + k * 35 if k else -110
            alto = 170 if k in (1, 2, 3) else 130
            if k >= dedos:
                alto = 50
            a = math.radians(ang)
            bx = x0 + (-80 + k * 42) * s if k else x0 - 100 * s
            by = cy if k else cy + 40 * s
            ex = bx + alto * s * math.cos(a) * (0.35 if k else 1)
            ey = by + alto * s * math.sin(a) * (1 if k else 0.6)
            d.line((bx, by, ex, ey), fill=pele, width=int(52 * s))
            d.ellipse((ex - 26 * s, ey - 26 * s, ex + 26 * s, ey + 26 * s), fill=pele)


def contas(base, n):
    """Dez bolinhas no alto; as n primeiras acendem, com o número em cima."""
    d = ImageDraw.Draw(base)
    for k in range(10):
        x = 1000 + k * 88
        cor = CORES[k % 5] if k < n else (255, 255, 255)
        d.ellipse((x - 34, 250, x + 34, 318), fill=cor, outline=ROXO, width=6)
    C.texto_c(base, str(n), 1000 + (n - 1) * 88, 170, 120, AMARELO, stroke=10, stroke_cor=ROXO)


CORES = [(255, 90, 90), (255, 200, 60), (90, 200, 120), (80, 160, 255), (255, 120, 200)]


class Clipe(PV.Clipe):
    def __init__(self, palavras):
        self.ouvidas = palavras
        self.linhas, self.pal = D.alinha(palavras, LETRA)
        tp = self.t_pal
        lim = lambda w: w["w"].lower().strip('",.!?:…')  # noqa: E731
        self.numeros = []
        t = 0.0
        for n, chave, tipo, som, cor in BICHOS:
            a = tp(chave, t)
            self.numeros.append(dict(n=n, tipo=tipo, som=som, cor=cor, t=a - 0.6))
            t = a + 0.3
        m = {}
        m["dez"] = max(tp("dez?", t), self.numeros[-1]["t"] + 2.6)
        m["amigos"] = tp("amigos", m["dez"])
        m["pula"] = tp("pula", m["amigos"])
        m["fim"] = self.pal[-1]["b"] + 0.6
        self.marcas = m
        # refrões: de cada "abre" que começa estrofe até o último "dez!" dela
        self.refroes = []
        abres = [w["a"] for w in self.pal if lim(w) == "abre"]
        for k in range(0, len(abres), 2):
            ini = abres[k]
            fim_r = tp("dez!", tp("até", abres[k + 1] if k + 1 < len(abres) else ini) + 0.3)
            fim_r = [w for w in self.pal if w["a"] >= fim_r and lim(w) == "dez"]
            self.refroes.append((ini - 0.2, (fim_r[0]["b"] if fim_r else ini + 10) + 0.4))
        self.batem = []
        print("números", [(x["n"], round(x["t"], 1)) for x in self.numeros], "marcas", m,
              "refrões", [(round(a, 1), round(b, 1)) for a, b in self.refroes], flush=True)

    def no_refrao(self, t):
        return any(a <= t < b for a, b in self.refroes)

    def quintal(self, b, t, quem=("juca", "lili")):
        b.paste(D.fundo("quintal"))
        self.dico(b, t, 700, 1010, 600)
        self.pessoa(b, t, "lili", 480, 1220, fase=0.5)

    def frame(self, t):
        m = self.marcas
        b = Image.new("RGBA", (W, H))
        atual = None
        for x in self.numeros:
            if x["t"] <= t:
                atual = x
        if self.no_refrao(t) or atual is None:
            r = next(((a, f) for a, f in self.refroes if a <= t < f), None)
            self.quintal(b, t)
            if r:
                # um dedo a cada batida, de 1 a 10
                n = 1 + min(9, int((t - r[0]) / ((r[1] - r[0]) / 10)))
                contas(b, n)
            if t < 4.0:
                k = C.back_out((t - 0.3) / 0.6)
                C.texto_c(b, "Contando até Dez", W / 2, 230, int(140 * max(0.05, k)), AMARELO, stroke=12,
                          stroke_cor=ROXO)
        elif t >= m["dez"] - 0.2:
            b.alpha_composite(PV.raios((255, 215, 80), (255, 235, 150), t))
            if t < m["amigos"] - 0.1:
                PV.onomato(b, "E o dez?", W / 2, 420, C.back_out((t - m["dez"]) / 0.3), ROXO, 170)
            else:
                xs = [260, 560, 860, 1160, 1460, 1720]
                for i, (nome, alt) in enumerate([("avo", 560), ("vovo", 520), ("pai", 600), ("mae", 580),
                                                 ("lili", 450)]):
                    self.pessoa(b, t, nome, alt, xs[i], by=1010 - (40 if t >= m["pula"] else 0) * abs(
                        math.sin(math.pi * (t - D.FASE) / D.BEAT)), fase=0.25 * i)
                self.dico(b, t, xs[5], 1010, 560, extra_pulo=60 * abs(math.sin(math.pi * (t - D.FASE) / D.BEAT))
                          if t >= m["pula"] else 0)
                k = C.back_out((t - m["amigos"]) / 0.3)
                C.texto_c(b, "10", W / 2, 200, int(220 * max(0.05, k)), VERM, stroke=14, stroke_cor=(255, 255, 255))
        else:
            x = atual
            b.alpha_composite(PV.raios(x["cor"], tuple(min(255, c + 30) for c in x["cor"]), t))
            n = x["n"]
            linhas = 1 if n <= 4 else 2
            por = math.ceil(n / linhas)
            s = min(1.8, 6.0 / (por + 1.4))
            larg = W - 480
            for i in range(n):
                lin, col = divmod(i, por)
                nesta = por if lin < linhas - 1 else n - por * (linhas - 1)
                px = 330 + larg * (col + 0.5) / nesta
                chao = 820 if linhas == 1 else (560 + 300 * lin)
                pulo = 40 * abs(math.sin(math.pi * ((t - D.FASE) / D.BEAT) + i * 0.6))
                bicho(b, x["tipo"], px + 60 * s, chao - pulo, s, t)
            g = C.back_out((t - x["t"]) / 0.35)
            C.texto_c(b, str(n), 220, 200, int(230 * max(0.05, g)), AMARELO, stroke=14, stroke_cor=ROXO)
            som = C.back_out((t - x["t"] - 1.1) / 0.25)
            PV.onomato(b, x["som"], W / 2 + 160, 250, som, (255, 255, 255), 150, rot=-6)
        if t < m["fim"]:
            D.karaoke(b, self.linhas, t)
        return b.convert("RGB")


def main():
    pasta, saida = Path(sys.argv[1]), sys.argv[2]
    ini = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
    fim = float(sys.argv[4]) if len(sys.argv) > 4 else None
    D.carrega(pasta)
    D.BEAT = 60 / 108
    mp3 = pasta / "contando_dez.mp3"
    print("fase da batida", D.acha_batida(mp3), flush=True)
    pal = json.loads((pasta / "contando_dez_palavras.json").read_text())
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
