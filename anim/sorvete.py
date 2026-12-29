"""Clipe "O Sorvete Derreteu" (Turma do Dico): axé infantil na pracinha. O sorvete de morango do Dico
derrete enquanto ele olha um passarinho, pinga em tudo, a formiga e o cachorro aparecem, e a Lili divide.

python sorvete.py <pasta_assets> <saida.mp4> [inicio] [fim] [--quadros t1,t2,...]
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
MORANGO = (245, 130, 170)
LIMAO = (170, 225, 120)
CASQUINHA = (215, 160, 90)

R1 = ("O sorvete derreteu, pingou, pingou,\nploc, ploc, no chão, escorregou!\n"
      "O sorvete derreteu, que confusão,\nlambe rapidinho antes de cair no chão!")
LETRA = "\n".join([
    "Dia de sol na pracinha, o carrinho passou,\no Dico escolheu morango, e a Lili, limão.\n"
    "Mas o Dico ficou olhando o passarinho voar,\ne o sol, bem quentinho, começou a esquentar!",
    R1,
    "Pingou no nariz, pingou no dedão,\npingou na camiseta, pingou no pé!\n"
    "A formiguinha veio correndo ver,\ne o cachorro lambeu, que festa, olé!",
    R1,
    "A Lili dividiu: uma pra você, uma pra mim...\ne dessa vez, Dico, toma logo!",
    R1, R1])


def casquinha(base, cx, cy, s=1.0, cor=MORANGO, derrete=0.0, t=0.0, rot=0):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.polygon([(cx - 70 * s, cy), (cx + 70 * s, cy), (cx, cy + 200 * s)], fill=CASQUINHA)
    for k in range(-2, 3):
        d.line((cx + k * 30 * s - 30 * s, cy, cx + k * 15 * s + 30 * s, cy + 120 * s), fill=(185, 130, 70),
               width=max(2, int(4 * s)))
    achata = 1 - 0.35 * derrete
    d.ellipse((cx - 85 * s, cy - 150 * s * achata, cx + 85 * s, cy + 20 * s), fill=cor)
    d.ellipse((cx - 50 * s, cy - 130 * s * achata, cx - 10 * s, cy - 95 * s * achata), fill=(255, 255, 255, 140))
    for j in range(4):
        dx = (-60 + j * 40) * s
        comp = (20 + 60 * derrete * (0.6 + 0.4 * math.sin(j * 2.1 + t))) * s
        d.rounded_rectangle((cx + dx - 11 * s, cy - 5 * s, cx + dx + 11 * s, cy + comp), int(11 * s), fill=cor)
        d.ellipse((cx + dx - 14 * s, cy + comp - 10 * s, cx + dx + 14 * s, cy + comp + 16 * s), fill=cor)
    if rot:
        lay = lay.rotate(rot, center=(cx, cy), resample=Image.BICUBIC)
    base.alpha_composite(lay)


def gota(d, x, y, s, cor=MORANGO):
    d.ellipse((x - 14 * s, y - 10 * s, x + 14 * s, y + 18 * s), fill=cor)
    d.polygon([(x - 10 * s, y - 2 * s), (x + 10 * s, y - 2 * s), (x, y - 26 * s)], fill=cor)


def sol(base, t, k=1.0, cx=1680, cy=180):
    d = ImageDraw.Draw(base)
    r = 90 + 20 * k
    for j in range(12):
        a = j * math.pi / 6 + t * 0.6
        d.line((cx + (r + 15) * math.cos(a), cy + (r + 15) * math.sin(a), cx + (r + 60 + 20 * k) * math.cos(a),
                cy + (r + 60 + 20 * k) * math.sin(a)), fill=(255, 190, 40), width=12)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 210, 60))
    d.ellipse((cx - 35, cy - 20, cx - 15, cy + 5), fill=(80, 50, 30))
    d.ellipse((cx + 15, cy - 20, cx + 35, cy + 5), fill=(80, 50, 30))
    d.arc((cx - 40, cy - 10, cx + 40, cy + 45), 20, 160, fill=(80, 50, 30), width=7)


def carrinho(base, x, y):
    d = ImageDraw.Draw(base)
    d.rounded_rectangle((x - 170, y - 160, x + 170, y), 20, fill=(250, 250, 250), outline=(90, 160, 220), width=8)
    d.rectangle((x - 190, y - 250, x + 190, y - 210), fill=(240, 90, 110))
    for k in range(-2, 3):
        d.polygon([(x + k * 76 - 38, y - 210), (x + k * 76 + 38, y - 210), (x + k * 76, y - 175)],
                  fill=(240, 90, 110) if k % 2 else (255, 255, 255))
    d.line((x, y - 250, x, y - 160), fill=(150, 150, 160), width=10)
    for wx in (x - 110, x + 110):
        d.ellipse((wx - 40, y - 20, wx + 40, y + 60), fill=(60, 60, 70))
    C.texto_c(base, "SORVETE", x, y - 80, 52, (90, 160, 220))


def passarinho(base, x, y, t):
    d = ImageDraw.Draw(base)
    asa = 30 * math.sin(t * 14)
    d.ellipse((x - 40, y - 25, x + 40, y + 25), fill=(80, 150, 230))
    d.polygon([(x - 10, y), (x - 70, y - 30 - asa), (x - 20, y - 10)], fill=(60, 120, 200))
    d.polygon([(x + 38, y - 5), (x + 62, y + 3), (x + 38, y + 10)], fill=(250, 180, 40))
    d.ellipse((x + 16, y - 14, x + 28, y - 2), fill=(20, 20, 30))


def formiga(d, x, y, t, s=1.0):
    for k, r in enumerate((10, 12, 15)):
        cx = x + (k - 1) * 22 * s
        d.ellipse((cx - r * s, y - r * 0.8 * s, cx + r * s, y + r * 0.8 * s), fill=(40, 30, 30))
    for k in range(3):
        px = x + (k - 1) * 12 * s
        o = 6 * math.sin(t * 20 + k)
        d.line((px, y, px - 8 * s + o, y + 22 * s), fill=(40, 30, 30), width=max(2, int(3 * s)))
        d.line((px, y, px + 8 * s - o, y - 22 * s), fill=(40, 30, 30), width=max(2, int(3 * s)))


def cachorro(base, x, by, t, s=1.0, lingua=False, esp=False):
    """Cachorrinho caramelo (o Biscoito)."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    COR, ESC = (205, 140, 70), (150, 95, 45)
    rabo = 25 * math.sin(t * 12)
    d.line((x - 120 * s, by - 150 * s, x - 175 * s, by - 210 * s - rabo * s), fill=COR, width=int(18 * s))
    d.rounded_rectangle((x - 140 * s, by - 190 * s, x + 90 * s, by - 80 * s), int(50 * s), fill=COR)
    for px in (-110, -60, 30, 70):
        d.rounded_rectangle((x + px * s, by - 100 * s, x + (px + 26) * s, by), int(12 * s), fill=COR)
    d.ellipse((x + 40 * s, by - 290 * s, x + 190 * s, by - 150 * s), fill=COR)
    d.ellipse((x + 130 * s, by - 225 * s, x + 215 * s, by - 165 * s), fill=(235, 190, 140))
    d.ellipse((x + 188 * s, by - 215 * s, x + 214 * s, by - 192 * s), fill=(40, 30, 30))
    d.ellipse((x + 100 * s, by - 255 * s, x + 122 * s, by - 232 * s), fill=(40, 30, 30))
    d.ellipse((x + 30 * s, by - 290 * s, x + 85 * s, by - 180 * s), fill=ESC)
    if lingua:
        d.rounded_rectangle((x + 170 * s, by - 180 * s, x + 200 * s, by - 130 * s), int(14 * s), fill=(240, 110, 120))
    if esp:
        lay = lay.transpose(Image.FLIP_LEFT_RIGHT)
    base.alpha_composite(lay)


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
        m["dia"] = ouv("dia", 1)
        m["carrinho"] = ouv("carrinho", m["dia"])
        m["morango"] = ouv("morango", m["carrinho"])
        m["passarinho"] = ouv("passarinho", m["morango"])
        m["sol"] = ouv("sol", m["passarinho"])
        m["nariz"] = ouv("nariz", m["sol"] + 10, 15)
        m["dedao"] = ouv("dedão", m["nariz"])
        m["camiseta"] = ouv("camiseta", m["dedao"])
        m["pe"] = ouv("pé", m["camiseta"])
        m["formiga"] = ouv("formig", m["pe"])
        m["cachorro"] = ouv("cachorro", m["formiga"])
        m["lili"] = ouv("lili", m["cachorro"] + 8, 12)
        m["toma"] = ouv("toma", m["lili"])
        m["fim"] = max(w["b"] for w in ou) + 0.6
        self.marcas = m
        self.plocs = [w["a"] for w in ou if lim(w).startswith(("ploc", "plock", "plok"))]
        sorv = [w["a"] for w in ou if lim(w) == "sorvete"]
        chaos = [w["b"] for w in ou if lim(w) == "chão"]
        fins = [c for c in chaos if any(w["a"] > c - 2.5 and w["a"] < c and lim(w) == "cair" for w in ou)]
        self.refroes = []
        for fb in fins:
            ini = min([v for v in sorv if fb - 14 < v < fb and v > (self.refroes[-1][1] if self.refroes else -1)],
                      default=fb - 10)
            prox = min([w["a"] for w in ou if w["a"] > fb - 0.05] or [fb + 0.4])
            self.refroes.append((ini - 0.5, min(fb + 0.4, prox - 0.3)))
        self.batem = []
        print("marcas", {k: round(v, 1) for k, v in m.items()},
              "refrões", [(round(a, 1), round(b, 1)) for a, b in self.refroes], flush=True)

    def no_refrao(self, t):
        return next((i for i, (a, b) in enumerate(self.refroes) if a <= t < b), None)

    def cena_refrao(self, b, t, i):
        a0, a1 = self.refroes[i]
        b.alpha_composite(PV.raios((255, 200, 220), (255, 235, 240), t))
        k = C.clamp((t - a0) / (a1 - a0))
        d = ImageDraw.Draw(b)
        poca = 120 + 360 * k
        d.ellipse((W / 2 - poca, 820, W / 2 + poca, 890), fill=MORANGO)
        casquinha(b, W / 2, 420, 1.9, MORANGO, derrete=0.4 + 0.6 * k, t=t, rot=8 * math.sin(t * 3))
        for j in range(5):
            f = ((t * 1.1 + j * 0.2) % 1)
            gota(d, W / 2 - 110 + j * 55, 600 + f * 300, 1.3)
        ult = max([p for p in self.plocs if p <= t and p >= a0], default=None)
        if ult is not None and t - ult < 0.45:
            j = self.plocs.index(ult)
            PV.onomato(b, "PLOC!", (420, 1500)[j % 2], 300, C.back_out((t - ult) / 0.2), ROSA, 160,
                       rot=(-8, 8)[j % 2])
        L.brilhos(b, t, W / 2, 500, 0.0)

    def frame(self, t):
        m = self.marcas
        b = Image.new("RGBA", (W, H))
        r = self.no_refrao(t)
        if r is not None:
            self.cena_refrao(b, t, r)
        elif t < m["dia"] - 0.3:
            b.paste(D.fundo("rua_bairro"))
            self.dico(b, t, W / 2, 1010, 600)
            kk = C.back_out((t - 0.3) / 0.6)
            C.texto_c(b, "O Sorvete Derreteu", W / 2, 220, int(140 * max(0.05, kk)), AMARELO, stroke=12,
                      stroke_cor=ROXO)
        elif t < m["nariz"] - 0.4:
            b.paste(D.fundo("rua_bairro"))
            quente = C.clamp((t - m["sol"]) / 2.0)
            if quente > 0:
                lay = Image.new("RGBA", (W, H), (255, 150, 40, int(50 * quente)))
                b.alpha_composite(lay)
            if t < m["morango"] + 0.5:
                carrinho(b, 300 + 900 * C.clamp((t - m["carrinho"] + 1.5) / 2.5), 880)
            self.pessoa(b, t, "lili", 430, 1650, chega=m["morango"] - 0.2)
            self.dico(b, t, 1250, 1010, 600)
            if t > m["morango"] - 0.2:
                casquinha(b, 1100, 560, 0.7, MORANGO, derrete=quente, t=t)
                casquinha(b, 1520, 640, 0.6, LIMAO, derrete=0.1, t=t)
            if m["passarinho"] - 0.3 < t < m["sol"] + 1.5:
                f = C.clamp((t - m["passarinho"] + 0.3) / 2.5)
                passarinho(b, 200 + 1200 * f, 300 - 120 * math.sin(f * math.pi), t)
        elif t < m["lili"] - 0.4:
            b.alpha_composite(PV.raios((255, 220, 180), (255, 245, 230), t))
            d = ImageDraw.Draw(b)
            if t < m["formiga"] - 0.3:
                self.dico(b, t, W / 2, 1010, 640)
                alvos = [("nariz", (W / 2 + 40, 380)), ("dedao", (W / 2 - 230, 760)),
                         ("camiseta", (W / 2, 640)), ("pe", (W / 2 + 90, 990))]
                for nome, (gx, gy) in alvos:
                    if t >= m[nome] - 0.1:
                        gota(d, gx, gy, 1.6)
                ult = max([n for n, _ in alvos if t >= m[n] - 0.1], key=lambda n: m[n], default=None)
                if ult:
                    txt = {"nariz": "NO NARIZ!", "dedao": "NO DEDÃO!", "camiseta": "NA CAMISETA!", "pe": "NO PÉ!"}[ult]
                    PV.onomato(b, txt, 400, 220, C.back_out((t - m[ult]) / 0.2), ROSA, 110)
            else:
                d.rectangle((0, 680, W, H), fill=(200, 190, 170))
                d.ellipse((W / 2 - 260, 730, W / 2 + 260, 820), fill=MORANGO)
                for k in range(5):
                    fx = -150 + (W / 2 - 300 + 150) * C.clamp((t - m["formiga"] + 0.2 - k * 0.15) / 2.0) + k * 230
                    formiga(d, fx, 760, t, 2.4)
                if t > m["cachorro"] - 0.3:
                    kx = W + 200 - (W + 200 - (W / 2 + 330)) * C.back_out(C.clamp((t - m["cachorro"] + 0.3) / 0.8))
                    cachorro(b, kx, 860, t, 1.4, lingua=t > m["cachorro"] + 0.4, esp=True)
                    if t > m["cachorro"] + 0.8:
                        PV.onomato(b, "OLÉ!", 1450, 260, C.back_out((t - m["cachorro"] - 0.8) / 0.2), AMARELO, 150)
                else:
                    PV.onomato(b, "FORMIGUINHA!", W / 2, 260, C.back_out((t - m["formiga"]) / 0.25), (90, 60, 40), 110)
        elif t < m["fim"] + 5:
            # ponte e final: Lili divide o sorvete
            b.paste(D.fundo("rua_bairro"))
            self.pessoa(b, t, "lili", 430, 760)
            self.dico(b, t, 1250, 1010, 600)
            casquinha(b, 900, 600, 0.6, LIMAO, derrete=0.0, t=t)
            if t > m["lili"] + 2.5:
                casquinha(b, 1100, 560, 0.7, LIMAO, derrete=0.0, t=t)
            if m["toma"] - 0.2 < t < m["toma"] + 2.0:
                PV.onomato(b, "NHAC!", 1250, 230, C.back_out((t - m["toma"]) / 0.2), VERDE, 150)
            if t > m["fim"] - 1.5:
                C.texto_c(b, "Turma do Dico", W / 2, 180, 130, AMARELO, stroke=12, stroke_cor=ROXO)
        if t < m["fim"]:
            D.karaoke(b, self.linhas, t)
        return b.convert("RGB")


def main():
    pasta, saida = Path(sys.argv[1]), sys.argv[2]
    ini = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
    fim = float(sys.argv[4]) if len(sys.argv) > 4 else None
    D.carrega(pasta)
    D.BEAT = 60 / 104
    mp3 = pasta / "sorvete.mp3"
    print("fase da batida", D.acha_batida(mp3), flush=True)
    pal = json.loads((pasta / "sorvete_palavras.json").read_text())
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp3)],
                               capture_output=True, text=True).stdout)
    clipe = Clipe(pal)
    if len(sys.argv) > 5 and sys.argv[5] == "--quadros":
        out = Path(saida)
        out.mkdir(exist_ok=True)
        for tt in [float(x) for x in sys.argv[6].split(",")]:
            clipe.frame(tt).resize((480, 270)).save(out / f"{tt:06.1f}.jpg")
        return
    fim = min(dur, fim or dur)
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
