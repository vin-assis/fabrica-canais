"""Clipe "Prato Colorido" (Turma do Dico): marchinha. O Dico não quer almoçar, a vovó mostra
cada cor do prato, ele prova tudo e no fim pede pra repetir.

python prato.py <pasta_assets> <saida.mp4> [inicio] [fim] [--quadros t1,t2,...]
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
import lava as L  # noqa: E402

W, H = D.W, D.H
AMARELO, AZUL, ROSA, VERDE = D.AMARELO, D.AZUL, D.ROSA, D.VERDE
ROXO = (60, 40, 90)
LARANJA = (245, 140, 40)
VERM = (225, 60, 50)
BROC = (70, 160, 70)

R1 = ("Prato colorido, tem de toda cor,\num pouquinho de cada, prova, por favor!\n"
      "Prato colorido, nhac, nhac, nhac,\nquem experimenta descobre o sabor!")
LETRA = "\n".join([
    "Chegou a hora do almoço, a mesa tá servida,\nmas o Dico cruzou os braços e fez cara de bravo:\n"
    "Não quero, não quero, não quero comer!\nA vovó sorriu: Então vamos ver...",
    R1,
    "Cenoura laranja? Crec, crec, crec!\nBrócolis verdinho? Parece arvorezinha!\n"
    "Tomate vermelho? Redondo e bonito!\nE o feijão com arroz? Hum, que gostoso!",
    R1,
    "Uma garfada... mais uma... olha só...\no prato ficou limpinho!",
    R1, R1,
    "Pode repetir? Êêê!"])


def cenoura(d, x, y, s=1.0, mordida=0):
    d.polygon([(x - 50 * s, y - 150 * s), (x + 50 * s, y - 150 * s), (x, y + 170 * s)], fill=LARANJA)
    for k in range(4):
        yy = y - 100 * s + k * 60 * s
        d.line((x - 30 * s + k * 7 * s, yy, x - 8 * s + k * 5 * s, yy), fill=(210, 110, 30), width=int(6 * s))
    for k in (-1, 0, 1):
        d.polygon([(x + k * 25 * s, y - 150 * s), (x + k * 55 * s - 15 * s, y - 260 * s),
                   (x + k * 55 * s + 15 * s, y - 250 * s)], fill=BROC)
    for i in range(mordida):
        d.ellipse((x - 70 * s, y + (120 - i * 70) * s, x + 10 * s, y + (190 - i * 70) * s), fill=(0, 0, 0, 0))


def brocolis(d, x, y, s=1.0):
    d.rounded_rectangle((x - 35 * s, y - 20 * s, x + 35 * s, y + 170 * s), int(25 * s), fill=(150, 200, 110))
    for dx, dy, r in ((-90, -60, 80), (0, -110, 95), (90, -60, 80), (-45, -10, 70), (45, -10, 70)):
        d.ellipse((x + (dx - r) * s, y + (dy - r) * s, x + (dx + r) * s, y + (dy + r) * s), fill=BROC)
    for dx, dy in ((-110, -80), (-20, -160), (60, -120), (110, -40), (-60, -20), (20, -50)):
        d.ellipse((x + (dx - 14) * s, y + (dy - 14) * s, x + (dx + 14) * s, y + (dy + 14) * s), fill=(50, 130, 55))


def tomate(d, x, y, s=1.0):
    d.ellipse((x - 150 * s, y - 130 * s, x + 150 * s, y + 140 * s), fill=VERM)
    d.ellipse((x - 90 * s, y - 90 * s, x - 30 * s, y - 40 * s), fill=(250, 140, 130))
    for k in range(5):
        a = k * 2 * math.pi / 5 - math.pi / 2
        d.polygon([(x, y - 130 * s), (x + 70 * s * math.cos(a), y - 130 * s + 40 * s * math.sin(a) - 10 * s),
                   (x + 30 * s * math.cos(a + 0.5), y - 130 * s)], fill=BROC)


def arroz_feijao(d, x, y, s=1.0):
    d.ellipse((x - 170 * s, y - 70 * s, x + 10 * s, y + 70 * s), fill=(255, 246, 215),
              outline=(205, 190, 150), width=max(2, int(5 * s)))
    for i in range(30):
        gx = x - 150 * s + (i * 37 % 150) * s
        gy = y - 50 * s + (i * 23 % 100) * s
        d.ellipse((gx - 9 * s, gy - 4 * s, gx + 9 * s, gy + 4 * s), outline=(200, 185, 145), width=max(1, int(3 * s)))
    d.ellipse((x - 10 * s, y - 70 * s, x + 170 * s, y + 70 * s), fill=(95, 55, 35))
    for i in range(18):
        gx = x + 10 * s + (i * 41 % 140) * s
        gy = y - 45 * s + (i * 29 % 90) * s
        d.ellipse((gx - 12 * s, gy - 8 * s, gx + 12 * s, gy + 8 * s), fill=(70, 40, 25))


def prato(base, cx, cy, s=1.0, resta=1.0):
    """Prato de cima, com as quatro cores. resta de 1 (cheio) a 0 (vazio)."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.ellipse((cx - 420 * s, cy - 300 * s, cx + 420 * s, cy + 300 * s), fill=(245, 248, 252),
              outline=(200, 210, 225), width=int(10 * s))
    d.ellipse((cx - 330 * s, cy - 230 * s, cx + 330 * s, cy + 230 * s), outline=(215, 225, 235), width=int(6 * s))
    itens = []
    if resta > 0.75:
        itens.append(lambda: arroz_feijao(d, cx - 40 * s, cy + 100 * s, 0.9 * s))
    if resta > 0.5:
        itens.append(lambda: tomate(d, cx + 180 * s, cy - 60 * s, 0.45 * s))
    if resta > 0.25:
        itens.append(lambda: brocolis(d, cx - 170 * s, cy - 80 * s, 0.55 * s))
    if resta > 0.02:
        itens.append(lambda: [cenoura(d, cx + 30 * s + k * 50 * s, cy - 60 * s, 0.28 * s) for k in range(2)])
    for f in itens:
        f()
    base.alpha_composite(lay)


def garfo(base, x, y, s=1.0, rot=0):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x - 16 * s, y, x + 16 * s, y + 300 * s), int(14 * s), fill=(185, 195, 210))
    d.rounded_rectangle((x - 50 * s, y - 40 * s, x + 50 * s, y + 20 * s), int(16 * s), fill=(185, 195, 210))
    for k in range(4):
        xx = x - 42 * s + k * 28 * s
        d.rectangle((xx - 6 * s, y - 140 * s, xx + 6 * s, y - 30 * s), fill=(185, 195, 210))
    if rot:
        lay = lay.rotate(rot, center=(x, y + 150 * s), resample=Image.BICUBIC)
    base.alpha_composite(lay)


def mesa(base):
    d = ImageDraw.Draw(base)
    d.rectangle((0, 820, W, 1080), fill=(190, 130, 80))
    d.rectangle((0, 820, W, 850), fill=(160, 105, 60))
    for x in range(0, W, 120):
        d.line((x, 850, x + 60, 1080), fill=(175, 118, 70), width=4)


class Clipe(PV.Clipe):
    def __init__(self, palavras):
        self.ouvidas = palavras
        self.linhas, self.pal = D.alinha(palavras, LETRA)
        lim = lambda w: w["w"].lower().strip('",.!?:…')  # noqa: E731
        ou = palavras

        def ouv(pref, depois, falta=2.0):
            for w in ou:
                if w["a"] > depois and lim(w).startswith(pref):
                    return w["a"]
            return depois + falta
        m = {}
        m["chegou"] = ouv("chegou", 1)
        m["cruza"] = ouv("cruz", m["chegou"])
        m["nao"] = ouv("não", m["cruza"])
        m["vovo"] = ouv("vov", m["nao"])
        m["cenoura"] = ouv("cenoura", m["vovo"] + 10, 16)
        m["crec"] = ouv("cre", m["cenoura"])
        m["brocolis"] = ouv("br", m["crec"])
        m["tomate"] = ouv("tomate", m["brocolis"])
        m["feijao"] = ouv("feij", m["tomate"]) - 0.6
        m["gostoso"] = ouv("gostoso", m["feijao"])
        m["garfada"] = ouv("garfada", m["gostoso"] + 10, 18) - 0.5
        m["mais"] = ouv("mais", m["garfada"])
        m["olha"] = ouv("olha", m["mais"])
        m["limpinho"] = ouv("limpinho", m["olha"])
        m["repetir"] = max(w["a"] for w in ou) - 0.4
        m["fim"] = max(w["b"] for w in ou) + 0.6
        self.marcas = m
        self.nhacs = [w["a"] for w in ou if lim(w).startswith(("nhac", "nyak", "nhak"))]
        self.crecs = [w["a"] for w in ou if lim(w).startswith("cre") and m["cenoura"] < w["a"] < m["brocolis"]]
        # refrões: do "prato" que abre até o "sabor" que fecha
        pratos = [w["a"] for i, w in enumerate(ou) if lim(w) == "prato"
                  and i + 1 < len(ou) and lim(ou[i + 1]).startswith("color")]
        sabores = [w["b"] for w in ou if lim(w) == "sabor"]
        self.refroes = []
        for sb in sabores:
            ini = min([p for p in pratos if sb - 18 < p < sb and p > (self.refroes[-1][1] if self.refroes else -1)],
                      default=sb - 14)
            prox = min([w["a"] for w in ou if w["a"] > sb - 0.05] or [sb + 0.35])
            self.refroes.append((ini - 0.3, min(sb + 0.35, prox - 0.3)))
        self.batem = []
        print("marcas", {k: round(v, 1) for k, v in m.items()},
              "refrões", [(round(a, 1), round(b, 1)) for a, b in self.refroes], flush=True)

    def gesto(self, t):
        m = self.marcas
        if m["cruza"] - 0.2 <= t < m["vovo"] + 1.0:
            return dict(braco_e=75, braco_d=-75, cabeca=-4)
        return super().gesto(t)

    def no_refrao(self, t):
        return next((i for i, (a, b) in enumerate(self.refroes) if a <= t < b), None)

    def cena_refrao(self, b, t, i):
        b.alpha_composite(PV.raios((255, 225, 160), (255, 245, 215), t))
        prato(b, W / 2, 520, 1.15)
        ult = max([n for n in self.nhacs if n <= t], default=None)
        if ult is not None and t - ult < 0.45 and ult >= self.refroes[i][0]:
            k = self.nhacs.index(ult)
            garfo(b, W / 2 + 480, 260 - 60 * C.clamp((t - ult) / 0.2), 1.0, rot=-25)
            PV.onomato(b, "NHAC!", (380, 1540, 960)[k % 3], (180, 180, 120)[k % 3], C.back_out((t - ult) / 0.2),
                       (240, 90, 60), 150, rot=(-8, 8, 0)[k % 3])
        else:
            garfo(b, W / 2 + 480, 260, 1.0, rot=-25)

    def frame(self, t):
        m = self.marcas
        b = Image.new("RGBA", (W, H))
        r = self.no_refrao(t)
        if r is not None:
            self.cena_refrao(b, t, r)
        elif t < m["chegou"] - 0.3:
            b.paste(D.fundo("cozinha_vazia"))
            mesa(b)
            prato(b, W / 2, 900, 0.45)
            self.dico(b, t, 1500, 1010, 600)
            kk = C.back_out((t - 0.3) / 0.6)
            C.texto_c(b, "Prato Colorido", W / 2, 220, int(150 * max(0.05, kk)), AMARELO, stroke=12, stroke_cor=ROXO)
        elif t < m["cenoura"] - 0.4:
            b.paste(D.fundo("cozinha_vazia"))
            if t >= m["vovo"] - 0.3:
                self.pessoa(b, t, "vovo", 520, 420, chega=m["vovo"] - 0.3)
            self.dico(b, t, 1300, 1010, 620)
            mesa(b)
            prato(b, 820, 900, 0.45)
            if m["nao"] - 0.1 <= t < m["vovo"] - 0.3:
                D.balao(b, "Não quero!", 1300, 200, 90, (230, 70, 60), C.back_out((t - m["nao"]) / 0.3))
            elif t >= m["vovo"] + 0.8:
                D.balao(b, "Vamos ver...", 470, 200, 80, AZUL, C.back_out((t - m["vovo"] - 0.8) / 0.3))
        elif t < m["garfada"] - 0.3:
            b.alpha_composite(PV.raios((255, 235, 190), (255, 248, 230), t))
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(lay)
            if t < m["brocolis"] - 0.2:
                k = C.back_out((t - m["cenoura"]) / 0.4)
                cenoura(d, W / 2, 560, 1.6 * max(0.05, k))
                nome, cor = "CENOURA", LARANJA
                ult = max([c for c in self.crecs if c <= t], default=None)
                if ult is not None and t - ult < 0.45:
                    j = self.crecs.index(ult)
                    b.alpha_composite(lay)
                    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                    PV.onomato(b, "CREC!", (500, 1420, 960)[j % 3], (420, 420, 880)[j % 3],
                               C.back_out((t - ult) / 0.2), LARANJA, 140)
            elif t < m["tomate"] - 0.2:
                k = C.back_out((t - m["brocolis"]) / 0.4)
                brocolis(d, W / 2, 600, 2.0 * max(0.05, k))
                nome, cor = "BRÓCOLIS", BROC
            elif t < m["feijao"] - 0.2:
                k = C.back_out((t - m["tomate"]) / 0.4)
                tomate(d, W / 2, 560, 1.5 * max(0.05, k))
                nome, cor = "TOMATE", VERM
            else:
                k = C.back_out((t - m["feijao"]) / 0.4)
                d.ellipse((W / 2 - 480, 330, W / 2 + 480, 830), fill=(245, 248, 252), outline=(200, 210, 225), width=10)
                arroz_feijao(d, W / 2, 580, 2.2 * max(0.05, k))
                nome, cor = "FEIJÃO COM ARROZ", (120, 70, 40)
                if t > m["gostoso"] - 0.6:
                    b.alpha_composite(lay)
                    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                    PV.onomato(b, "HUM!", 1560, 300, C.back_out((t - m["gostoso"] + 0.6) / 0.25), ROSA, 160)
            b.alpha_composite(lay)
            C.texto_c(b, nome, W / 2, 120, 110, cor, stroke=10, stroke_cor=(255, 255, 255))
        elif t < m["repetir"] - 0.3 and t < (self.refroes[2][0] if len(self.refroes) > 2 else m["limpinho"] + 2):
            # ponte: o prato vai esvaziando a cada garfada
            b.paste(D.fundo("cozinha_vazia"))
            self.dico(b, t, 1350, 1010, 620)
            mesa(b)
            passos = [m["garfada"], m["mais"], m["olha"], m["limpinho"]]
            n = sum(1 for p in passos if t >= p + 0.2)
            prato(b, 760, 880, 0.6, resta=1 - n / 4)
            ult = max([p for p in passos[:2] if p <= t], default=None)
            if ult is not None and t - ult < 0.6:
                garfo(b, 1000, 600 - 200 * C.clamp((t - ult) / 0.4), 0.8, rot=-30)
                PV.onomato(b, "NHAC!", 1350, 230, C.back_out((t - ult - 0.3) / 0.2), (240, 90, 60), 130)
            if t >= m["limpinho"]:
                L.brilhos(b, t, 760, 880, C.clamp((t - m["limpinho"]) / 0.3))
                PV.onomato(b, "LIMPINHO!", 760, 300, C.back_out((t - m["limpinho"]) / 0.2), AZUL, 140)
        else:
            b.paste(D.fundo("cozinha_vazia"))
            self.dico(b, t, W / 2 + 240, 1010, 640)
            mesa(b)
            prato(b, 620, 890, 0.55, resta=0.0)
            D.estrelas(b, t)
            if t > m["fim"] - 0.2:
                C.texto_c(b, "Turma do Dico", W / 2, 180, 130, AMARELO, stroke=12, stroke_cor=ROXO)
            else:
                D.balao(b, "Pode repetir?", 1200, 200, 90, (230, 120, 50), C.back_out((t - m["repetir"]) / 0.3))
        if t < m["fim"]:
            D.karaoke(b, self.linhas, t)
        return b.convert("RGB")


def main():
    pasta, saida = Path(sys.argv[1]), sys.argv[2]
    ini = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
    fim = float(sys.argv[4]) if len(sys.argv) > 4 else None
    D.carrega(pasta)
    D.BEAT = 60 / 112
    mp3 = pasta / "prato_colorido.mp3"
    print("fase da batida", D.acha_batida(mp3), flush=True)
    pal = json.loads((pasta / "prato_colorido_palavras.json").read_text())
    pal = [w for w in pal if w["a"] > 1.0]   # "Música" no começo é ruído do transcritor
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp3)],
                               capture_output=True, text=True).stdout)
    clipe = Clipe(pal)
    if len(sys.argv) > 5 and sys.argv[5] == "--quadros":
        out = Path(saida)
        out.mkdir(exist_ok=True)
        for tt in [float(x) for x in sys.argv[6].split(",")]:
            clipe.frame(tt).resize((480, 270)).save(out / f"{tt:06.1f}.jpg")
        return
    fim = min(dur, fim or clipe.marcas["fim"] + 1.5)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(D.FPS), "-i", "-", "-ss", str(ini), "-t", str(fim - ini), "-i", str(mp3),
                           "-af", f"afade=t=out:st={fim - ini - 1.5}:d=1.5,loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000",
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
