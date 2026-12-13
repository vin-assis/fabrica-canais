"""Clipe "O Bichinho da Cárie" (Turma do Dico): frevo em forma de história. O docinho fica no dente,
os bichinhos fazem festa, a escova chega e eles fogem pro ralo.

python bichinho.py <pasta_assets> <saida.mp4> [inicio] [fim]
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

REFRAO = """Foge, foge, bichinho da cárie!
Vem a escova: vrum, vrum, vrum!
Foge, foge, bichinho da cárie!
Aqui não fica nenhum!"""
LETRA = "\n".join([REFRAO,
                   "Depois do almoço, que coisa gostosa,\nsobrou um docinho no dente do Dico.\n"
                   "O bichinho chegou, chamou os amigos:\n\"Que festa, que festa, aqui eu me fico!\"",
                   "Mas o Dico pegou a escova e a pasta,\num pinguinho só, do tamanho de um grão.\n"
                   "Esfrega na frente, esfrega no fundo,\ne o bichinho saiu correndo pro ralo!",
                   REFRAO,
                   "Agora enxágua: glu, glu, glu!\nE cospe: ptchu!",
                   "Escova de manhã, escova de noite,\ndepois de comer, não pode esquecer.\n"
                   "Um sorriso limpinho, brilhando assim:\nplim!",
                   REFRAO, REFRAO, "Êêê!"])


def bichinho(base, x, y, s=1.0, t=0.0, fase=0.0, chapeu=False, susto=False):
    """Bichinho da cárie: bolinha verde com chifrinhos e olhos grandes."""
    d = ImageDraw.Draw(base)
    pulo = 14 * s * abs(math.sin(t * 9 + fase))
    y -= pulo
    verde, escuro = (120, 200, 80), (70, 140, 50)
    for dx in (-26, 26):
        d.polygon([(x + dx * s - 10 * s, y - 50 * s), (x + dx * s + 10 * s, y - 50 * s), (x + dx * s * 1.2, y - 80 * s)],
                  fill=escuro)
    d.ellipse((x - 55 * s, y - 60 * s, x + 55 * s, y + 50 * s), fill=verde, outline=escuro, width=max(2, int(4 * s)))
    for dx in (-20, 20):
        r = 16 if susto else 13
        d.ellipse((x + dx * s - r * s, y - 25 * s - r * s, x + dx * s + r * s, y - 25 * s + r * s), fill=(255, 255, 255))
        d.ellipse((x + dx * s - 6 * s, y - 25 * s - 6 * s, x + dx * s + 6 * s, y - 25 * s + 6 * s), fill=(30, 30, 30))
    if susto:
        d.ellipse((x - 14 * s, y + 5 * s, x + 14 * s, y + 33 * s), fill=(60, 30, 30))
    else:
        d.arc((x - 22 * s, y - 5 * s, x + 22 * s, y + 25 * s), 20, 160, fill=(40, 60, 30), width=max(2, int(5 * s)))
    if chapeu:
        d.polygon([(x - 22 * s, y - 55 * s), (x + 22 * s, y - 55 * s), (x, y - 115 * s)], fill=(240, 90, 160))
        d.ellipse((x - 9 * s, y - 125 * s, x + 9 * s, y - 107 * s), fill=AMARELO)


def dente(base, cx, cy, s=1.0, docinho=False, brilho=0.0):
    d = ImageDraw.Draw(base)
    branco, borda = (252, 252, 248), (200, 205, 215)
    d.rounded_rectangle((cx - 260 * s, cy - 260 * s, cx + 260 * s, cy + 80 * s), 150 * s, fill=branco, outline=borda,
                        width=int(8 * s))
    for dx in (-140, 140):
        d.rounded_rectangle((cx + dx * s - 80 * s, cy, cx + dx * s + 80 * s, cy + 300 * s), 70 * s, fill=branco,
                            outline=borda, width=int(8 * s))
    d.rectangle((cx - 230 * s, cy - 10 * s, cx + 230 * s, cy + 60 * s), fill=branco)
    for dx in (-80, 80):
        d.ellipse((cx + dx * s - 26 * s, cy - 150 * s, cx + dx * s + 26 * s, cy - 92 * s), fill=(40, 40, 50))
        d.ellipse((cx + dx * s - 10 * s, cy - 140 * s, cx + dx * s + 4 * s, cy - 126 * s), fill=(255, 255, 255))
    d.arc((cx - 70 * s, cy - 110 * s, cx + 70 * s, cy - 20 * s), 20, 160, fill=(200, 70, 90), width=int(10 * s))
    d.ellipse((cx - 150 * s, cy - 85 * s, cx - 100 * s, cy - 55 * s), fill=(255, 190, 200))
    d.ellipse((cx + 100 * s, cy - 85 * s, cx + 150 * s, cy - 55 * s), fill=(255, 190, 200))
    if docinho:
        d.ellipse((cx + 40 * s, cy - 240 * s, cx + 150 * s, cy - 150 * s), fill=(150, 90, 60))
        d.ellipse((cx + 60 * s, cy - 230 * s, cx + 90 * s, cy - 205 * s), fill=(250, 210, 230))
    if brilho > 0:
        for k in range(4):
            a = k * math.pi / 2 + 0.6
            x, y = cx - 140 * s + 40 * math.cos(a) * brilho, cy - 170 * s + 40 * math.sin(a) * brilho
            d.line((cx - 140 * s, cy - 170 * s, x, y), fill=AMARELO, width=10)


def escova(base, x, y, ang=0, s=1.0):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((x - 40 * s, y - 30 * s, x + 520 * s, y + 30 * s), 30 * s, fill=(80, 160, 240))
    d.rectangle((x - 200 * s, y + 25 * s, x + 40 * s, y + 70 * s), fill=(255, 255, 255))
    for k in range(9):
        xx = x - 190 * s + k * 26 * s
        d.line((xx, y + 70 * s, xx, y + 130 * s), fill=(240, 240, 250), width=int(14 * s))
    d.ellipse((x - 180 * s, y + 115 * s, x + 20 * s, y + 175 * s), fill=(230, 240, 255))
    if ang:
        lay = lay.rotate(ang, center=(x, y))
    base.alpha_composite(lay)


def pia(base, t, ralo_x=960, ralo_y=820):
    d = ImageDraw.Draw(base)
    d.rectangle((0, 0, W, H), fill=(200, 225, 235))
    d.ellipse((360, 520, 1560, 1000), fill=(240, 245, 248), outline=(190, 200, 210), width=10)
    d.ellipse((470, 580, 1450, 940), fill=(220, 230, 238))
    d.ellipse((ralo_x - 60, ralo_y - 30, ralo_x + 60, ralo_y + 30), fill=(120, 125, 135))
    for k in range(-2, 3):
        d.line((ralo_x + k * 20, ralo_y - 24, ralo_x + k * 20, ralo_y + 24), fill=(80, 85, 95), width=5)
    d.rectangle((900, 300, 1020, 360), fill=(190, 195, 205))
    d.rectangle((990, 340, 1030, 470), fill=(190, 195, 205))


class Clipe(PV.Clipe):
    def __init__(self, palavras):
        self.ouvidas = palavras
        self.linhas, self.pal = D.alinha(palavras, LETRA)
        tp = self.t_pal
        lim = lambda w: w["w"].lower().strip('",.!?:…')  # noqa: E731
        self.foges = [w["a"] for w in self.pal if lim(w) == "foge"]
        self.vrums = [w["a"] for w in self.pal if lim(w).startswith("vrum")]
        m = {}
        m["almoco"] = tp("almoço", 2)
        m["chegou"] = tp("chegou", m["almoco"])
        m["festa"] = tp("festa", m["chegou"])
        m["mas"] = tp("pegou", m["festa"]) - 0.6
        m["pinguinho"] = tp("pinguinho", m["mas"])
        m["esfrega"] = tp("esfrega", m["pinguinho"])
        m["ralo"] = tp("ralo", m["esfrega"])
        m["enxagua"] = tp("enxágua", m["ralo"])
        m["cospe"] = tp("cospe", m["enxagua"])
        m["manha"] = tp("manhã", m["cospe"])
        m["plim"] = tp("plim", m["manha"])
        m["fim"] = self.pal[-1]["b"] + 0.6
        self.marcas = m
        # refrões: cada par de "foge" que abre o bloco até "nenhum"
        self.refroes = []
        nenhuns = [w["b"] for w in self.pal if lim(w) == "nenhum"]
        for nb in nenhuns:
            ini = min([f for f in self.foges if f < nb and f > (self.refroes[-1][1] if self.refroes else -1)],
                      default=nb - 6)
            self.refroes.append((ini - 0.2, nb + 0.4))
        self.refroes = [(max(a, m["ralo"] + 2.5) if a > m["ralo"] - 1 and a < m["ralo"] + 2.5 else a, f)
                        for a, f in self.refroes]
        self.batem = []
        print("marcas", {k: round(v, 1) for k, v in m.items()},
              "refrões", [(round(a, 1), round(b, 1)) for a, b in self.refroes], flush=True)

    def gesto(self, t):
        f = ((t - D.FASE) / D.BEAT) % 2.0
        sw = math.sin(math.pi * f)
        m = self.marcas
        if m["mas"] <= t < m["ralo"] + 1.0:   # escovando: braço direito vai e vem
            return dict(braco_e=-20, braco_d=110 + 25 * math.sin(t * 14), cabeca=3 * sw)
        return dict(braco_e=-35 - 25 * sw, braco_d=35 - 25 * sw, perna_e=-6 * sw, perna_d=-6 * sw, cabeca=6 * sw)

    def no_refrao(self, t):
        return any(a <= t < b for a, b in self.refroes)

    def cena_refrao(self, b, t, a0):
        b.alpha_composite(PV.raios((190, 235, 255), (225, 245, 255), t))
        dente(b, W / 2, 560, 1.0)
        # escova passando de um lado pro outro a cada "vrum"
        ult = max([v for v in self.vrums if v <= t], default=None)
        if ult is not None and t - ult < 0.6:
            x = -400 + (W + 800) * C.clamp((t - ult) / 0.45)
            escova(b, x, 120, 0, 1.0)
            PV.onomato(b, "VRUM!", W / 2, 150, C.back_out((t - ult) / 0.2), AZUL, 160)
        # bichinhos correndo pra fora do dente
        for i in range(5):
            fase = (t - a0) * 0.35 + i * 0.2
            x = W / 2 - 200 + i * 100 + ((fase % 1.0) * 1400) * (1 if i % 2 else -1)
            bichinho(b, x, 830, 1.5, t, i, susto=True)

    def frame(self, t):
        m = self.marcas
        b = Image.new("RGBA", (W, H))
        if t < (self.refroes[0][0] if self.refroes else 3):
            b.paste(D.fundo("banheiro"))
            self.dico(b, t, W / 2, 1010, 600)
            k = C.back_out((t - 0.3) / 0.6)
            C.texto_c(b, "O Bichinho", W / 2, 220, int(140 * max(0.05, k)), AMARELO, stroke=12, stroke_cor=ROXO)
            C.texto_c(b, "da Cárie", W / 2, 370, int(150 * max(0.05, k)), VERDE, stroke=12, stroke_cor=ROXO)
        elif self.no_refrao(t):
            a0 = next(a for a, f in self.refroes if a <= t < f)
            self.cena_refrao(b, t, a0)
        elif m["almoco"] - 0.3 <= t < m["chegou"] - 0.2:
            b.paste(D.fundo("cozinha_vazia"))
            self.dico(b, t, 700, 1010, 620)
            d = ImageDraw.Draw(b)
            d.ellipse((1150, 620, 1450, 720), fill=(250, 250, 250))
            d.ellipse((1250, 600, 1350, 660), fill=(150, 90, 60))
            C.texto_c(b, "nham!", 1300, 480, 90, VERM, stroke=8, stroke_cor=(255, 255, 255))
        elif m["chegou"] - 0.2 <= t < m["mas"]:
            b.alpha_composite(PV.raios((255, 220, 240), (255, 240, 250), t * 0.6))
            dente(b, W / 2, 560, 1.0, docinho=True)
            n = 1 + min(4, int((t - m["chegou"]) / 0.8))
            for i in range(n):
                bichinho(b, 500 + i * 230, 330 + 30 * (i % 2), 1.3, t, i, chapeu=t > m["festa"] - 0.3)
            if t > m["festa"] - 0.3:
                D.balao(b, "Que festa!", W / 2, 120, 90, (40, 140, 60), C.back_out((t - m["festa"]) / 0.3))
        elif m["mas"] <= t < m["ralo"] - 0.2:
            if t < m["esfrega"] - 0.2:
                b.paste(D.fundo("banheiro"))
                self.dico(b, t, 760, 1010, 640)
                if t > m["pinguinho"] - 0.2:
                    d = ImageDraw.Draw(b)
                    d.rounded_rectangle((1150, 640, 1650, 700), 30, fill=(80, 160, 240))
                    d.ellipse((1170, 600, 1230, 650), fill=(240, 250, 255))
                    C.texto_c(b, "só um pinguinho!", 1400, 520, 60, AZUL, stroke=7, stroke_cor=(255, 255, 255))
            else:
                b.alpha_composite(PV.raios((190, 235, 255), (225, 245, 255), t))
                dente(b, W / 2, 560, 1.0)
                x = W / 2 - 300 + 420 * math.sin((t - m["esfrega"]) * 6)
                escova(b, x, 130, 0, 0.9)
                for i in range(4):
                    bichinho(b, 560 + i * 260 + 60 * math.sin(t * 5 + i), 830, 1.4, t, i, susto=True)
        elif m["ralo"] - 0.2 <= t < m["enxagua"] - 0.2 and not self.no_refrao(t):
            pia(b, t)
            k = C.clamp((t - m["ralo"]) / 2.0)
            for i in range(4):
                x = 700 + i * 140 + (960 - 700 - i * 140) * k
                y = 700 + (820 - 700) * k
                bichinho(b, x, y, 1.2 * (1 - 0.6 * k), t, i, susto=True)
            PV.onomato(b, "TCHAU!", W / 2, 200, C.back_out((t - m["ralo"]) / 0.3), VERDE, 140)
        elif m["enxagua"] - 0.2 <= t < m["manha"] - 0.3:
            pia(b, t)
            d = ImageDraw.Draw(b)
            if t < m["cospe"] - 0.1:
                for k in range(8):
                    y = 700 - ((t * 200 + k * 60) % 400)
                    x = 960 + 40 * math.sin(k + t * 3)
                    d.ellipse((x - 25, y - 25, x + 25, y + 25), outline=(120, 180, 230), width=6)
                PV.onomato(b, "GLU, GLU!", W / 2, 200, 1.0, AZUL, 150)
            else:
                k = C.clamp((t - m["cospe"]) / 0.4)
                for j in range(10):
                    a = j * math.pi / 5
                    r = 40 + 200 * k
                    d.ellipse((960 + r * math.cos(a) - 14, 760 + 0.5 * r * math.sin(a) - 14,
                               960 + r * math.cos(a) + 14, 760 + 0.5 * r * math.sin(a) + 14), fill=(150, 200, 240))
                PV.onomato(b, "PTCHU!", W / 2, 200, C.back_out((t - m["cospe"]) / 0.2), AZUL, 170)
        elif m["manha"] - 0.3 <= t < m["fim"] and not self.no_refrao(t) and t < self.refroes[-1][1]:
            b.paste(D.fundo("quarto_dico"))
            self.dico(b, t, W / 2, 1010, 640)
            d = ImageDraw.Draw(b)
            noite = t > m["manha"] + 1.6
            if not noite:
                d.ellipse((200, 120, 400, 320), fill=(255, 210, 60))
            else:
                d.ellipse((1520, 120, 1720, 320), fill=(240, 240, 220))
                d.ellipse((1580, 100, 1760, 280), fill=(60, 70, 110))
            if t > m["plim"] - 0.2:
                PV.onomato(b, "PLIM!", W / 2 + 260, 380, C.back_out((t - m["plim"]) / 0.2), AMARELO, 170)
        else:
            b.paste(D.fundo("banheiro"))
            self.dico(b, t, W / 2, 1010, 640)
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
    D.BEAT = 60 / 116
    mp3 = pasta / "bichinho_carie.mp3"
    print("fase da batida", D.acha_batida(mp3), flush=True)
    pal = json.loads((pasta / "bichinho_carie_palavras.json").read_text())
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
