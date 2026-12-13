"""Clipe "A Chuva Chegou" (Turma do Dico): ijexá em lista e pergunta-resposta. Chove no quintal,
cada bicho reage, a família se protege, o trovão assusta, e no fim aparece o arco-íris.

python chuva.py <pasta_assets> <saida.mp4> [inicio] [fim]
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
import contando as K  # noqa: E402
import vovo_cochilou as VC  # noqa: E402

W, H = D.W, D.H
AMARELO, AZUL, ROSA, VERDE = D.AMARELO, D.AZUL, D.ROSA, D.VERDE
VERM = PV.VERM
ROXO = (60, 40, 90)

R1 = "Plic, ploc, plic, ploc,\na chuva chegou!\nPlic, ploc, plic, ploc,\no quintal molhou!"
LETRA = "\n".join([R1,
                   "O sapo gostou: coaxou, coaxou!\nA planta bebeu: cresceu, cresceu!\n"
                   "A minhoca saiu da terra pra ver,\ne o gato correu pra não se molhar!",
                   R1,
                   "Cadê o guarda-chuva? Tá com o papai!\nCadê a capa amarela? Tá com a Lili!\n"
                   "Cadê a bota de borracha? Tá com o Dico!\nE a vovó? Na janela, olhando a chuva cair.",
                   "Trovão! Bum!\nCalma, é só barulho...\nConta comigo: um, dois, três...\nPassou!",
                   R1,
                   "O sol voltou, olha lá no céu:\no arco-íris apareceu!",
                   "Plic, ploc, plic, ploc,\na chuva passou!\nPlic, ploc, plic, ploc,\no arco-íris chegou!"])


def escurece(base, k):
    if k > 0:
        base.alpha_composite(Image.new("RGBA", (W, H), (30, 40, 70, int(110 * k))))


def pingos(base, t, k=1.0, n=120):
    if k <= 0:
        return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for i in range(int(n * k)):
        x = (i * 157) % W
        y = (i * 71 + t * 1100) % (H + 60) - 30
        d.line((x, y, x - 10, y + 36), fill=(200, 220, 255, 200), width=4)
    base.alpha_composite(lay)


def poca(base, x, y, t, s=1.0):
    d = ImageDraw.Draw(base)
    d.ellipse((x - 160 * s, y - 30 * s, x + 160 * s, y + 30 * s), fill=(120, 160, 210))
    for j in range(2):
        f = ((t * 1.2 + j * 0.5) % 1)
        d.ellipse((x - 120 * s * f, y - 22 * s * f, x + 120 * s * f, y + 22 * s * f), outline=(220, 235, 255),
                  width=3)


def planta(base, x, by, cresce):
    d = ImageDraw.Draw(base)
    h = 160 + 420 * cresce
    d.polygon([(x - 140, by - 170), (x + 140, by - 170), (x + 110, by), (x - 110, by)], fill=(190, 100, 60))
    d.line((x, by - 170, x, by - 170 - h), fill=(60, 150, 70), width=22)
    for k in range(int(2 + 5 * cresce)):
        y = by - 210 - k * 75
        s = 1 if k % 2 else -1
        x0, x1 = sorted((x + s * 14, x + s * 170))
        d.ellipse((x0, y - 36, x1, y + 36), fill=(80, 180, 90))


def minhoca(base, x, by, k, t):
    d = ImageDraw.Draw(base)
    pts = [(x + i * 18, by - 160 * k * math.sin(min(1, i / 8) * math.pi / 2) + 10 * math.sin(t * 6 + i))
           for i in range(12)]
    d.line(pts, fill=(230, 140, 150), width=30, joint="curve")
    hx, hy = pts[-1]
    d.ellipse((hx - 6, hy - 10, hx + 6, hy + 2), fill=(30, 30, 30))


def guarda_chuva(base, x, y, s=1.0, cor=(230, 60, 80)):
    d = ImageDraw.Draw(base)
    d.pieslice((x - 220 * s, y - 160 * s, x + 220 * s, y + 160 * s), 180, 360, fill=cor)
    for k in range(-2, 3):
        d.line((x, y - 160 * s, x + k * 88 * s, y), fill=(160, 30, 50), width=4)
    d.line((x, y, x, y + 220 * s), fill=(60, 60, 60), width=int(12 * s))
    d.arc((x - 40 * s, y + 190 * s, x, y + 250 * s), 0, 180, fill=(60, 60, 60), width=int(12 * s))


def arco_iris(base, k):
    if k <= 0:
        return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    cores = [(235, 70, 60), (245, 150, 50), (250, 220, 70), (90, 190, 100), (70, 140, 230), (140, 90, 200)]
    for i, c in enumerate(cores):
        r = 900 - i * 45
        d.arc((W / 2 - r, 760 - r, W / 2 + r, 760 + r), 180, 180 + 180 * k, fill=c + (230,), width=44)
    base.alpha_composite(lay)


def sol(base, x, y, t):
    d = ImageDraw.Draw(base)
    for k in range(12):
        a = k * math.pi / 6 + t * 0.4
        d.line((x + 110 * math.cos(a), y + 110 * math.sin(a), x + 160 * math.cos(a), y + 160 * math.sin(a)),
               fill=(255, 200, 40), width=12)
    d.ellipse((x - 90, y - 90, x + 90, y + 90), fill=(255, 210, 60))


class Clipe(PV.Clipe):
    def __init__(self, palavras):
        self.ouvidas = palavras
        self.linhas, self.pal = D.alinha(palavras, LETRA)
        tp = self.t_pal
        lim = lambda w: w["w"].lower().strip('",.!?:…')  # noqa: E731
        self.plics = [w["a"] for w in self.pal if lim(w) in ("plic", "ploc")]
        m = {}
        m["sapo"] = tp("sapo", 3)
        m["planta"] = tp("planta", m["sapo"])
        m["minhoca"] = tp("minhoca", m["planta"])
        m["gato"] = tp("gato", m["minhoca"])
        def ouv(pref, depois):
            for w in palavras:
                if w["a"] > depois and w["w"].lower().strip('",.!?:…').startswith(pref):
                    return w["a"]
            return depois + 2.0
        m["guarda"] = ouv("guarda", m["gato"]) - 0.6
        m["capa"] = tp("capa", m["guarda"])
        m["bota"] = tp("bota", m["capa"])
        m["vovo"] = ouv("vovó", m["bota"])
        m["trovao"] = ouv("trovão", m["vovo"])
        m["conta"] = ouv("conta", m["trovao"])
        m["passou"] = ouv("passou", m["conta"])
        m["sol"] = tp("sol", m["passou"])
        m["arco"] = tp("arco-íris", m["sol"])
        m["fim"] = self.pal[-1]["b"] + 0.6
        self.marcas = m
        # refrões: do primeiro plic até "molhou" / "chegou" do bloco
        fims = [w["b"] for w in self.pal if lim(w) in ("molhou", "chegou") and w["a"] > 0]
        fims = [f for f in fims if not any(abs(f - x) < 3 for x in [])]
        self.refroes = []
        for w in self.pal:
            if lim(w) in ("molhou",) or (lim(w) == "chegou" and w["a"] > m["sol"]):
                ini = min([p for p in self.plics if p < w["a"] and p > (self.refroes[-1][1] if self.refroes else -1)],
                          default=w["a"] - 6)
                self.refroes.append((ini - 0.2, w["b"] + 0.4))
        self.batem = []
        print("marcas", {k: round(v, 1) for k, v in m.items()},
              "refrões", [(round(a, 1), round(b, 1)) for a, b in self.refroes], flush=True)

    def no_refrao(self, t):
        return any(a <= t < b for a, b in self.refroes)

    def quintal(self, b, t, chuva=1.0, arco=0.0):
        b.paste(D.fundo("quintal"))
        escurece(b, chuva)
        arco_iris(b, arco)
        if chuva < 0.5:
            sol(b, 1700, 180, t)
        poca(b, 500, 960, t, 1.0)
        poca(b, 1450, 990, t, 0.8)
        pingos(b, t, chuva)

    def frame(self, t):
        m = self.marcas
        b = Image.new("RGBA", (W, H))
        apos_sol = t >= m["sol"] - 0.3
        if t < (self.refroes[0][0] if self.refroes else 4):
            k = C.clamp(t / 3.0)
            self.quintal(b, t, k)
            self.dico(b, t, W / 2, 1010, 600)
            kk = C.back_out((t - 0.3) / 0.6)
            C.texto_c(b, "A Chuva Chegou", W / 2, 220, int(150 * max(0.05, kk)), AMARELO, stroke=12, stroke_cor=ROXO)
        elif self.no_refrao(t):
            self.quintal(b, t, 0.0 if apos_sol else 1.0, 1.0 if apos_sol else 0.0)
            self.dico(b, t, 760, 1010, 600)
            self.pessoa(b, t, "lili", 470, 1180, fase=0.5)
            ult = max([p for p in self.plics if p <= t], default=None)
            if ult is not None and t - ult < 0.5:
                i = self.plics.index(ult)
                PV.onomato(b, ("PLIC!", "PLOC!")[i % 2], (480, 1440)[i % 2], 280,
                           C.back_out((t - ult) / 0.2), (120, 180, 255), 150, rot=(-8, 8)[i % 2])
        elif m["sapo"] - 0.3 <= t < m["guarda"] - 0.3:
            self.quintal(b, t, 1.0)
            if t < m["planta"] - 0.2:
                K.bicho(b, "sapo", W / 2, 900, 2.0, t)
                if t > m["sapo"] + 0.8:
                    PV.onomato(b, "CRÓAC!", W / 2 + 300, 400, C.back_out((t - m["sapo"] - 0.8) / 0.2), VERDE, 130)
            elif t < m["minhoca"] - 0.2:
                planta(b, W / 2, 980, C.clamp((t - m["planta"]) / 2.0))
            elif t < m["gato"] - 0.2:
                minhoca(b, W / 2 - 100, 980, C.clamp((t - m["minhoca"]) / 0.8), t)
            else:
                x = W / 2 - 200 + 900 * C.clamp((t - m["gato"]) / 2.0)
                VC.gato(b, x, 960, 1.6, pulo=40 * abs(math.sin(t * 10)))
        elif m["guarda"] - 0.3 <= t < m["trovao"] - 0.3:
            self.quintal(b, t, 1.0)
            if t < m["capa"] - 0.2:
                self.pessoa(b, t, "pai", 640, W / 2, fase=0.0)
                guarda_chuva(b, W / 2 + 40, 260, 1.2)
            elif t < m["bota"] - 0.2:
                d = ImageDraw.Draw(b)
                d.chord((W / 2 - 170, 380, W / 2 + 170, 640), 180, 360, fill=(250, 210, 50))
                d.polygon([(W / 2 - 190, 560), (W / 2 + 190, 560), (W / 2 + 260, 900), (W / 2 - 260, 900)],
                          fill=(250, 210, 50))
                self.pessoa(b, t, "lili", 560, W / 2)
            elif t < m["vovo"] - 0.2:
                self.dico(b, t, W / 2, 1010, 640)
                d = ImageDraw.Draw(b)
                for dx in (-70, 40):
                    d.rounded_rectangle((W / 2 + dx, 900, W / 2 + dx + 90, 1015), 16, fill=(240, 80, 70))
                PV.onomato(b, "SPLASH!", W / 2 + 330, 760, C.back_out((t - m["bota"] - 0.6) / 0.25), AZUL, 110)
            else:
                d = ImageDraw.Draw(b)
                d.rectangle((560, 160, 1360, 900), fill=(140, 100, 70))
                d.rectangle((600, 200, 1320, 860), fill=(250, 235, 200))
                D.cola(b, D.boneco("vovo", 900), W / 2, 1300, 1.0)
                d.rectangle((560, 520, 1360, 560), fill=(140, 100, 70))
                d.rectangle((940, 160, 980, 900), fill=(140, 100, 70))
                pingos(b, t, 1.0, 60)
        elif m["trovao"] - 0.3 <= t < m["sol"] - 0.3 and not self.no_refrao(t):
            self.quintal(b, t, 1.0)
            self.dico(b, t, W / 2, 1010, 620)
            if t < m["conta"] - 0.2:
                flash = max(0.0, 1 - (t - m["trovao"]) / 0.4)
                if flash > 0:
                    b.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(200 * flash))))
                    d = ImageDraw.Draw(b)
                    d.line([(1400, 0), (1340, 160), (1420, 180), (1330, 380)], fill=(255, 240, 120), width=14)
                PV.onomato(b, "BUM!", W / 2, 260, C.back_out((t - m["trovao"] - 0.4) / 0.2), AMARELO, 200)
            elif t < m["passou"] - 0.2:
                n = 1 + min(2, int((t - m["conta"] - 0.8) / 0.7)) if t > m["conta"] + 0.8 else 0
                if n:
                    C.texto_c(b, str(n), W / 2, 280, 260, AMARELO, stroke=14, stroke_cor=ROXO)
            else:
                PV.onomato(b, "PASSOU!", W / 2, 260, C.back_out((t - m["passou"]) / 0.2), VERDE, 170)
        else:
            k = C.clamp((t - m["sol"]) / 2.0)
            self.quintal(b, t, 1 - k, C.clamp((t - m["arco"] + 0.5) / 1.5))
            self.dico(b, t, 760, 1010, 600)
            self.pessoa(b, t, "lili", 470, 1180, fase=0.5)
            if t > m["fim"] - 1.5:
                C.texto_c(b, "Turma do Dico", W / 2, 200, 130, AMARELO, stroke=12, stroke_cor=ROXO)
        if t < m["fim"]:
            D.karaoke(b, self.linhas, t)
        return b.convert("RGB")


def main():
    pasta, saida = Path(sys.argv[1]), sys.argv[2]
    ini = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
    fim = float(sys.argv[4]) if len(sys.argv) > 4 else None
    D.carrega(pasta)
    D.BEAT = 60 / 100
    mp3 = pasta / "chuva_chegou.mp3"
    print("fase da batida", D.acha_batida(mp3), flush=True)
    pal = json.loads((pasta / "chuva_chegou_palavras.json").read_text())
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
