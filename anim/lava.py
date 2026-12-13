"""Clipe "Lava, Lava a Mão" (Turma do Dico): forró infantil. O Dico brinca na lama, a mamãe chama
pro almoço, ele lava a mão passo a passo e a sujeira vai embora pelo ralo.

python lava.py <pasta_assets> <saida.mp4> [inicio] [fim]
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
import bichinho as BI  # noqa: E402

W, H = D.W, D.H
AMARELO, AZUL, ROSA, VERDE = D.AMARELO, D.AZUL, D.ROSA, D.VERDE
ROXO = (60, 40, 90)
PELE = (160, 105, 72)
PELE_ESC = (125, 80, 55)
LAMA = (110, 75, 45)

R1 = "Lava, lava, lava a mão,\nabre a torneira: chuá, chuá!\nLava, lava, lava a mão,\ntchau, sujeirinha, vai pra lá!"
LETRA = "\n".join([
    "O Dico brincou no quintal o dia inteiro,\nfez bolo de lama, caiu no canteiro.\n"
    "A mamãe chamou: Tá na hora do almoço!\nMas antes, Dico, lava a mão, meu moço!",
    R1,
    "Molha a mão, pega o sabão,\nespuma na palma: plop, plop, plop!\n"
    "Esfrega as costas, entre os dedinhos,\nas unhas também, não pode parar!",
    R1,
    "Enxágua bem... fecha a torneira...\ne seca na toalha. Pronto!",
    R1, R1,
    "Mão limpinha! Êêê!"])


def mao(base, cx, cy, s=1.0, rot=0, sujeira=0.0, espuma=0.0, t=0.0, esp=False, unha=False):
    """Mão aberta grande, palma pra frente. sujeira e espuma de 0 a 1."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    sg = -1 if esp else 1
    d.rounded_rectangle((cx - 150 * s, cy - 60 * s, cx + 150 * s, cy + 220 * s), int(90 * s), fill=PELE)
    d.rounded_rectangle((cx - 90 * s, cy + 180 * s, cx + 90 * s, cy + 380 * s), int(40 * s), fill=PELE)
    dedos = [(-110, 190), (-38, 230), (38, 220), (110, 180)]
    for dx, h in dedos:
        x = cx + dx * s
        d.rounded_rectangle((x - 33 * s, cy - h * s, x + 33 * s, cy), int(33 * s), fill=PELE)
        if unha:
            d.rounded_rectangle((x - 20 * s, cy - h * s + 8 * s, x + 20 * s, cy - h * s + 46 * s), int(14 * s),
                                fill=(235, 200, 185))
    tx = cx + sg * 150 * s
    d.polygon([(cx + sg * 110 * s, cy + 150 * s), (tx + sg * 90 * s, cy - 10 * s),
               (tx + sg * 130 * s, cy + 30 * s), (cx + sg * 140 * s, cy + 220 * s)], fill=PELE)
    d.ellipse((tx + sg * 70 * s - 38 * s, cy - 40 * s, tx + sg * 70 * s + 38 * s, cy + 36 * s), fill=PELE)
    d.arc((cx - 80 * s, cy + 40 * s, cx + 80 * s, cy + 160 * s), 200, 340, fill=PELE_ESC, width=int(6 * s))
    if sujeira > 0:
        suj = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ds = ImageDraw.Draw(suj)
        a = int(235 * sujeira)
        for i, (ox, oy, r) in enumerate([(-80, 60, 46), (50, 120, 58), (-20, -40, 30), (100, 10, 36),
                                         (-110, -120, 26), (40, -170, 24), (-60, 170, 40), (110, -110, 22)]):
            x, y = cx + ox * s, cy + oy * s
            ds.ellipse((x - r * s, y - r * 0.8 * s, x + r * s, y + r * 0.8 * s), fill=LAMA + (a,))
        mask = lay.getchannel("A")
        suj.putalpha(Image.composite(suj.getchannel("A"), Image.new("L", (W, H), 0), mask))
        lay.alpha_composite(suj)
        d = ImageDraw.Draw(lay)
    if espuma > 0:
        for i in range(int(22 * espuma)):
            ang = i * 2.39
            rr = (40 + (i * 37) % 170) * s
            x = cx + rr * math.cos(ang) * 0.9
            y = cy + 60 * s + rr * math.sin(ang) * 1.1 + 6 * math.sin(t * 5 + i)
            r = (18 + (i * 13) % 26) * s
            d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, 255), outline=(190, 220, 245, 255),
                      width=max(2, int(3 * s)))
    if rot:
        lay = lay.rotate(rot, center=(cx, cy + 100 * s), resample=Image.BICUBIC)
    base.alpha_composite(lay)


def bolhas(base, t, n=14, semente=0):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for i in range(n):
        f = ((t * 0.25 + i * 0.137 + semente) % 1.0)
        x = (i * 263 + semente * 500) % W + 40 * math.sin(t * 2 + i)
        y = H + 60 - f * (H + 200)
        r = 18 + (i * 7) % 30
        d.ellipse((x - r, y - r, x + r, y + r), outline=(255, 255, 255, 200), width=4)
        d.arc((x - r * 0.6, y - r * 0.6, x + r * 0.2, y + r * 0.2), 200, 260, fill=(255, 255, 255, 230), width=4)
    base.alpha_composite(lay)


def torneira(base, x, y, s=1.0, agua=1.0, t=0.0):
    d = ImageDraw.Draw(base)
    d.rounded_rectangle((x - 30 * s, y - 220 * s, x + 30 * s, y), int(20 * s), fill=(185, 195, 205))
    d.rounded_rectangle((x - 30 * s, y - 220 * s, x + 200 * s, y - 160 * s), int(28 * s), fill=(185, 195, 205))
    d.rounded_rectangle((x + 150 * s, y - 180 * s, x + 210 * s, y - 120 * s), int(14 * s), fill=(165, 175, 190))
    d.ellipse((x - 70 * s, y - 280 * s, x + 70 * s, y - 230 * s), fill=(230, 80, 80))
    if agua > 0:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lay)
        x0 = x + 180 * s
        dl.rectangle((x0 - 22 * s, y - 120 * s, x0 + 22 * s, H), fill=(140, 190, 240, int(200 * agua)))
        for k in range(6):
            yy = y - 120 * s + ((t * 900 + k * 160) % (H - y + 120 * s))
            dl.line((x0 - 10 * s, yy, x0 - 10 * s, yy + 50 * s), fill=(230, 245, 255, int(230 * agua)),
                    width=int(6 * s))
        base.alpha_composite(lay)


def toalha(base, x, y, k):
    d = ImageDraw.Draw(base)
    d.line((x - 260, y, x + 260, y), fill=(150, 110, 80), width=14)
    yy = y + (1 - k) * 600
    d.rectangle((x - 200, yy, x + 200, yy + 420), fill=(90, 170, 230))
    for j in range(3):
        d.line((x - 200, yy + 330 + j * 22, x + 200, yy + 330 + j * 22), fill=(250, 250, 250), width=8)


def brilhos(base, t, cx, cy, k=1.0):
    if k <= 0:
        return
    d = ImageDraw.Draw(base)
    for i in range(6):
        a = i * math.pi / 3 + t * 0.6
        r = 320 + 30 * math.sin(t * 4 + i)
        x, y = cx + r * math.cos(a), cy + r * math.sin(a) * 0.9
        q = (18 + 10 * math.sin(t * 6 + i)) * k
        d.polygon([(x, y - q * 2), (x + q * 0.5, y - q * 0.5), (x + q * 2, y), (x + q * 0.5, y + q * 0.5),
                   (x, y + q * 2), (x - q * 0.5, y + q * 0.5), (x - q * 2, y), (x - q * 0.5, y - q * 0.5)],
                  fill=AMARELO)


class Clipe(PV.Clipe):
    def __init__(self, palavras):
        self.ouvidas = palavras
        self.linhas, self.pal = D.alinha(palavras, LETRA)
        lim = lambda w: w["w"].lower().strip('",.!?:…')  # noqa: E731
        self.lim = lim

        def ouv(pref, depois, falta=2.0):
            for w in palavras:
                if w["a"] > depois and w["w"].lower().strip('",.!?:…').startswith(pref):
                    return w["a"]
            return depois + falta
        tp = self.t_pal
        m = {}
        m["brincou"] = ouv("brinc", 1)
        m["lama"] = ouv("lama", m["brincou"])
        m["canteiro"] = ouv("canteiro", m["lama"])
        m["mamae"] = ouv("mamãe", m["canteiro"])
        m["antes"] = ouv("antes", m["mamae"])
        m["molha"] = ouv("molha", m["antes"] + 8)
        m["sabao"] = ouv("sabão", m["molha"])
        m["espuma"] = min(ouv("espu", m["sabao"], 9), ouv("escu", m["sabao"], 9))
        m["esfrega"] = ouv("esfrega", m["espuma"])
        m["dedinhos"] = ouv("dedinho", m["esfrega"])
        m["unhas"] = ouv("unha", m["dedinhos"])
        m["enxagua"] = min(ouv("enx", m["unhas"] + 8, 30), ouv("ench", m["unhas"] + 8, 12))
        m["fecha"] = ouv("fecha", m["enxagua"])
        m["toalha"] = ouv("toalha", m["fecha"])
        m["pronto"] = ouv("pronto", m["toalha"])
        m["limpinha"] = ouv("limp", m["pronto"] + 10, 30)
        m["fim"] = self.pal[-1]["b"] + 0.6
        self.marcas = m
        self.chuas = [w["a"] for w in self.pal if lim(w).startswith("chu")]
        self.plops = [w["a"] for w in palavras if m["espuma"] - 0.5 < w["a"] < m["esfrega"]
                      and lim(w).startswith("plo")]
        if len(self.plops) < 3:
            self.plops = [m["espuma"] + 1.0 + 0.45 * k for k in range(3)]
        # refrões: de cada "lava" que abre um bloco até "lá" que fecha
        ou = palavras
        las = [w["b"] for i, w in enumerate(ou) if lim(w) == "lá"
               and not (i + 1 < len(ou) and lim(ou[i + 1]) in ("pra", "lá"))]
        lavas = [w["a"] for w in ou if lim(w) == "lava"]
        self.refroes = []
        for lb in las:
            ini = min([v for v in lavas if lb - 18 < v < lb and v > (self.refroes[-1][1] if self.refroes else -1)],
                      default=lb - 9)
            self.refroes.append((ini - 0.2, min(lb + 0.3, max([w["a"] for w in ou if w["a"] > lb][:1] or [lb + 0.3]) - 0.05)))
        self.batem = []
        print("marcas", {k: round(v, 1) for k, v in m.items()},
              "refrões", [(round(a, 1), round(b, 1)) for a, b in self.refroes], flush=True)

    def no_refrao(self, t):
        return next((i for i, (a, b) in enumerate(self.refroes) if a <= t < b), None)

    def sujeira(self, t):
        """1 até o primeiro refrão, cai a cada refrão/etapa, 0 depois do enxágue."""
        m = self.marcas
        if t < m["molha"]:
            r0 = self.refroes[0] if self.refroes else (m["antes"] + 2, m["molha"])
            return 1.0 - 0.4 * C.clamp((t - r0[0]) / (r0[1] - r0[0]))
        if t < m["enxagua"]:
            return 0.6 - 0.3 * C.clamp((t - m["molha"]) / max(1.0, m["unhas"] - m["molha"]))
        return 0.3 * (1 - C.clamp((t - m["enxagua"]) / 1.5))

    def banheiro(self, b, t, agua=1.0):
        b.paste(D.fundo("banheiro"))
        torneira(b, 620, 560, 1.4, agua, t)

    def cena_refrao(self, b, t, i, a0):
        m = self.marcas
        limpo = t > m["pronto"]
        b.alpha_composite(PV.raios((185, 225, 250) if not limpo else (255, 235, 150),
                                   (215, 240, 255) if not limpo else (255, 248, 210), t))
        bolhas(b, t, 16, i * 0.3)
        torneira(b, 380, 470, 1.4, 1.0, t)
        f = ((t - D.FASE) / D.BEAT)
        esf = 40 * math.sin(f * math.pi)
        suj = 0.0 if limpo else self.sujeira(t)
        mao(b, W / 2 + 160 - esf, 520, 1.05, rot=-10, sujeira=suj, espuma=0.0 if limpo else 0.5, t=t)
        mao(b, W / 2 + 520 + esf, 520, 1.05, rot=10, sujeira=suj, espuma=0.0 if limpo else 0.5, t=t, esp=True)
        if limpo:
            brilhos(b, t, W / 2 + 340, 600)
        ult = max([c for c in self.chuas if c <= t and c >= a0], default=None)
        if ult is not None and t - ult < 0.5:
            k = self.chuas.index(ult)
            PV.onomato(b, "CHUÁ!", (360, 1560)[k % 2], 200, C.back_out((t - ult) / 0.2), AZUL, 150,
                       rot=(-8, 8)[k % 2])

    def frame(self, t):
        m = self.marcas
        b = Image.new("RGBA", (W, H))
        r = self.no_refrao(t)
        if r is not None:
            self.cena_refrao(b, t, r, self.refroes[r][0])
        elif t < m["brincou"] - 0.3:
            b.paste(D.fundo("quintal"))
            self.dico(b, t, W / 2, 1010, 600)
            kk = C.back_out((t - 0.3) / 0.6)
            C.texto_c(b, "Lava, Lava a Mão", W / 2, 220, int(150 * max(0.05, kk)), AMARELO, stroke=12, stroke_cor=ROXO)
        elif t < m["molha"] - 0.4:
            b.paste(D.fundo("quintal"))
            d = ImageDraw.Draw(b)
            if t < m["mamae"] - 0.3:
                d.ellipse((260, 900, 900, 1040), fill=LAMA)
                if t > m["lama"] - 0.2:   # bolo de lama
                    k = C.back_out((t - m["lama"] + 0.2) / 0.4)
                    d.pieslice((470, 760 - 120 * k, 690, 960 - 120 * k), 180, 360, fill=(95, 62, 38))
                    d.rectangle((470, 860 - 120 * k, 690, 900 - 120 * k), fill=(95, 62, 38))
                rot = 0
                if t > m["canteiro"] - 0.2:
                    rot = -70 * C.clamp((t - m["canteiro"] + 0.2) / 0.35)
                    PV.onomato(b, "PLOFT!", 1500, 330, C.back_out((t - m["canteiro"]) / 0.2), LAMA, 150)
                self.dico(b, t, 1250, 1010, 600, rot=rot)
                for ox, oy in ((1180, 640), (1310, 780), (1220, 900), (1320, 560)):
                    d.ellipse((ox - 26, oy - 20, ox + 26, oy + 20), fill=LAMA)
            else:
                self.pessoa(b, t, "mae", 640, 560, chega=m["mamae"] - 0.3)
                self.dico(b, t, 1300, 1010, 600)
                for ox, oy in ((1230, 640), (1360, 780), (1270, 900), (1370, 560)):
                    d.ellipse((ox - 26, oy - 20, ox + 26, oy + 20), fill=LAMA)
                if t < m["antes"] - 0.2:
                    D.balao(b, "Almoço!", 560, 230, 90, (230, 120, 50), C.back_out((t - m["mamae"] - 0.6) / 0.3))
                else:
                    k = C.back_out((t - m["antes"]) / 0.3)
                    D.balao(b, "Lava a mão!", 560, 230, 90, AZUL, k)
                    mao(b, 1640, 420, 0.55 * max(0.05, k), sujeira=1.0)
        elif t < m["enxagua"] - 0.4:
            # passo a passo em close
            b.alpha_composite(PV.raios((200, 230, 250), (225, 242, 255), t))
            suj = self.sujeira(t)
            if t < m["sabao"] - 0.2:
                torneira(b, 520, 420, 1.3, 1.0, t)
                mao(b, 1150, 520, 1.1, sujeira=suj, t=t)
                PV.onomato(b, "MOLHA!", 1500, 200, C.back_out((t - m["molha"]) / 0.2), AZUL, 130)
            elif t < m["espuma"] - 0.2:
                mao(b, 960, 560, 1.1, sujeira=suj, t=t)
                d = ImageDraw.Draw(b)
                y = 260 + 120 * C.clamp((t - m["sabao"]) / 0.6)
                d.rounded_rectangle((800, y - 70, 1120, y + 70), 40, fill=(250, 170, 200))
                C.texto_c(b, "SABÃO", 960, y, 60, (255, 255, 255))
            elif t < m["esfrega"] - 0.2:
                esp = C.clamp((t - m["espuma"]) / 1.5)
                mao(b, 960, 560, 1.1, sujeira=suj, espuma=esp, t=t)
                ult = max([p for p in self.plops if p <= t], default=None)
                if ult is not None and t - ult < 0.45:
                    k = self.plops.index(ult)
                    PV.onomato(b, "PLOP!", (520, 1400, 960)[k % 3], (260, 260, 140)[k % 3],
                               C.back_out((t - ult) / 0.2), ROSA, 130)
            else:
                f = math.sin(t * 12)
                if t < m["dedinhos"] - 0.2:
                    titulo = "COSTAS"
                    mao(b, 800 + 30 * f, 560, 1.0, rot=8, sujeira=suj, espuma=0.8, t=t)
                    mao(b, 1120 - 30 * f, 540, 1.0, rot=-8, sujeira=suj, espuma=0.8, t=t, esp=True)
                elif t < m["unhas"] - 0.2:
                    titulo = "DEDINHOS"
                    mao(b, 900 + 40 * f, 560, 1.0, rot=12, sujeira=suj, espuma=0.8, t=t)
                    mao(b, 1020 - 40 * f, 560, 1.0, rot=-12, sujeira=suj, espuma=0.8, t=t, esp=True)
                else:
                    titulo = "UNHAS"
                    mao(b, 960, 600, 1.15, sujeira=suj, espuma=0.5, t=t, unha=True)
                    BI.escova(b, 760 + 60 * f, 250, -20, 0.7)
                C.texto_c(b, titulo, W / 2, 110, 110, AMARELO, stroke=10, stroke_cor=ROXO)
        elif t < m["limpinha"] - 0.3:
            # ponte: enxágua, fecha, toalha, pronto
            if t < m["fecha"] - 0.2:
                self.banheiro(b, t, 1.0)
                mao(b, 1150, 560, 1.0, sujeira=self.sujeira(t), espuma=1 - C.clamp((t - m["enxagua"]) / 1.2), t=t)
            elif t < m["toalha"] - 0.2:
                self.banheiro(b, t, 1 - C.clamp((t - m["fecha"]) / 0.4))
                mao(b, 1150, 560, 1.0, t=t)
                if t > m["fecha"] + 0.3:
                    PV.onomato(b, "FECHOU!", 1500, 220, C.back_out((t - m["fecha"] - 0.3) / 0.2), VERDE, 120)
            else:
                b.paste(D.fundo("banheiro"))
                toalha(b, 760, 260, C.back_out((t - m["toalha"]) / 0.5))
                self.dico(b, t, 1300, 1010, 600)
                if t > m["pronto"] - 0.1:
                    brilhos(b, t, 1300, 620, C.clamp((t - m["pronto"]) / 0.3))
                    PV.onomato(b, "PRONTO!", W / 2, 180, C.back_out((t - m["pronto"]) / 0.2), AMARELO, 180)
        else:
            b.alpha_composite(PV.raios((255, 235, 150), (255, 248, 210), t))
            self.dico(b, t, W / 2, 1010, 640)
            brilhos(b, t, W / 2, 620)
            D.estrelas(b, t)
            if t > m["fim"] - 1.5:
                C.texto_c(b, "Turma do Dico", W / 2, 180, 130, AMARELO, stroke=12, stroke_cor=ROXO)
            else:
                PV.onomato(b, "MÃO LIMPINHA!", W / 2, 200, C.back_out((t - m["limpinha"]) / 0.25), AZUL, 140)
        if t < m["fim"]:
            D.karaoke(b, self.linhas, t)
        return b.convert("RGB")


def main():
    pasta, saida = Path(sys.argv[1]), sys.argv[2]
    ini = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
    fim = float(sys.argv[4]) if len(sys.argv) > 4 else None
    D.carrega(pasta)
    D.BEAT = 60 / 118
    mp3 = pasta / "lava_mao.mp3"
    print("fase da batida", D.acha_batida(mp3), flush=True)
    pal = json.loads((pasta / "lava_mao_palavras.json").read_text())
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp3)],
                               capture_output=True, text=True).stdout)
    fim = min(dur, fim or dur)
    clipe = Clipe(pal)
    if len(sys.argv) > 5 and sys.argv[5] == "--quadros":
        out = Path(saida)
        out.mkdir(exist_ok=True)
        for tt in [float(x) for x in sys.argv[6].split(",")]:
            clipe.frame(tt).resize((480, 270)).save(out / f"{tt:06.1f}.jpg")
        return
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
