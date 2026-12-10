"""Clipe "A Vovó Cochilou" (Turma do Dico): canção acumulativa em baião.
Cada estrofe traz um personagem novo para a varanda; no refrão, close na vovó roncando.

python vovo_cochilou.py <pasta_assets> <saida.mp4> [inicio] [fim]
"""
import json
import math
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
import cresci_ep as C  # noqa: E402
import dico_tema as D  # noqa: E402
import pao_vovo as PV  # noqa: E402

W, H = D.W, D.H
AMARELO, AZUL, ROSA, VERDE = D.AMARELO, D.AZUL, D.ROSA, D.VERDE
VERM = PV.VERM

LETRA = """Shhh... a vovó tá cochilando...
A vovó cochilou
na cadeira da varanda.
Ronc, ronc... fiu!
Veio o gato e pulou,
pulou no colo da vovó,
que cochilou na varanda.
Ronc, ronc... fiu!
Veio o cachorro e latiu,
latiu pro gato que pulou,
pulou no colo da vovó,
que cochilou na varanda.
Ronc, ronc... fiu!
Veio a Lili e gritou,
gritou pro cachorro que latiu,
latiu pro gato que pulou,
pulou no colo da vovó,
que cochilou na varanda.
Ronc, ronc... fiu!
Veio o Dico e riu,
riu da Lili que gritou,
gritou pro cachorro que latiu,
latiu pro gato que pulou,
pulou no colo da vovó,
que cochilou na varanda.
Ronc, ronc... fiu!
E a vovó acordou!
"Quem foi?" Ninguém! Shhh...
E a vovó cochilou...
Ronc, ronc... fiu!"""

# posições na varanda (cena aberta)
X_VOVO, X_GATO, X_CAO, X_LILI, X_DICO = 960, 960, 640, 1380, 1650


def gato(base, x, by, esc=1.0, pulo=0.0, cor=(240, 150, 60)):
    """Gato desenhado (original): (x, by) = pé no chão."""
    d = ImageDraw.Draw(base)
    s = esc
    y = by - pulo
    escuro = tuple(int(c * 0.75) for c in cor)
    d.ellipse((x - 90 * s, y - 120 * s, x + 90 * s, y), fill=cor)
    d.line([(x + 80 * s, y - 50 * s), (x + 150 * s, y - 110 * s), (x + 140 * s, y - 180 * s)], fill=cor,
           width=int(22 * s), joint="curve")
    d.ellipse((x - 150 * s, y - 210 * s, x - 30 * s, y - 100 * s), fill=cor)
    for dx in (-140, -60):
        d.polygon([(x + dx * s, y - 180 * s), (x + (dx + 20) * s, y - 245 * s), (x + (dx + 40) * s, y - 185 * s)],
                  fill=cor)
    for dx in (-115, -70):
        d.ellipse((x + dx * s - 9 * s, y - 170 * s, x + dx * s + 9 * s, y - 150 * s), fill=(30, 30, 30))
    d.polygon([(x - 98 * s, y - 140 * s), (x - 86 * s, y - 140 * s), (x - 92 * s, y - 132 * s)], fill=(230, 100, 120))
    for k in range(3):
        d.line((x - 60 * s + k * 30 * s, y - 115 * s, x - 50 * s + k * 30 * s, y - 75 * s), fill=escuro,
               width=int(8 * s))


def cachorro(base, x, by, esc=1.0, boca=0.0, cor=(170, 110, 60)):
    d = ImageDraw.Draw(base)
    s = esc
    y = by
    d.rounded_rectangle((x - 130 * s, y - 170 * s, x + 110 * s, y - 60 * s), 50 * s, fill=cor)
    for dx in (-110, -50, 40, 90):
        d.rectangle((x + dx * s - 14 * s, y - 80 * s, x + dx * s + 14 * s, y), fill=cor)
    d.line([(x + 100 * s, y - 150 * s), (x + 160 * s, y - 210 * s)], fill=cor, width=int(20 * s))
    d.ellipse((x - 230 * s, y - 280 * s, x - 70 * s, y - 130 * s), fill=cor)
    d.ellipse((x - 250 * s, y - 270 * s, x - 190 * s, y - 160 * s), fill=(110, 70, 40))
    d.ellipse((x - 190 * s, y - 240 * s, x - 168 * s, y - 218 * s), fill=(30, 30, 30))
    d.ellipse((x - 250 * s, y - 205 * s, x - 220 * s, y - 180 * s), fill=(30, 30, 30))
    if boca > 0:
        d.chord((x - 245 * s, y - 185 * s, x - 150 * s, y - 185 * s + 70 * s * boca), 0, 180, fill=(150, 40, 50))


def cadeira(base, cx, by, frente=False):
    d = ImageDraw.Draw(base)
    madeira, escura = (160, 100, 50), (120, 72, 36)
    if not frente:
        d.rounded_rectangle((cx - 230, by - 760, cx + 230, by - 380), 40, fill=madeira, outline=escura, width=8)
        for k in range(5):
            d.line((cx - 180 + k * 90, by - 720, cx - 180 + k * 90, by - 420), fill=escura, width=8)
    else:
        d.rounded_rectangle((cx - 270, by - 380, cx + 270, by - 300), 20, fill=madeira, outline=escura, width=8)
        for dx in (-240, 220):
            d.rectangle((cx + dx, by - 300, cx + dx + 22, by - 40), fill=escura)
        d.arc((cx - 340, by - 160, cx + 340, by + 60), 20, 160, fill=escura, width=16)


@lru_cache(64)
def vovo_img(alt, dormindo=True, sentada=False):
    im = D.img("vovo_rig_rgba.png").copy()
    if dormindo:
        d = ImageDraw.Draw(im)
        pele = im.getpixel((280, 262))[:3]
        for ex in (208, 350):
            d.ellipse((ex - 34, 262, ex + 34, 330), fill=pele)
            d.arc((ex - 28, 268, ex + 28, 318), 20, 160, fill=(70, 40, 30), width=7)
    if sentada:
        im = im.crop((0, 0, im.size[0], int(im.size[1] * 0.62)))
    s = alt / 1044
    return im.resize((int(im.size[0] * s), int(im.size[1] * s)), Image.LANCZOS)


def zzz(base, x, y, t):
    for k in range(3):
        ph = (t * 0.6 + k / 3) % 1
        PV.onomato(base, "Z", x + 60 * k + 40 * ph, y - 200 * ph, 1 - ph * 0.3, (200, 210, 255), 60 + 30 * k)


class Clipe(PV.Clipe):
    def __init__(self, palavras):
        self.ouvidas = palavras
        self.linhas, self.pal = D.alinha(palavras, LETRA)
        tp = self.t_pal
        m = {}
        m["v1"] = tp("vovó", 10.0)
        m["gato"] = tp("gato", m["v1"])
        m["cao"] = tp("cachorro", m["gato"])
        m["lili"] = tp("lili", m["cao"])
        m["dico"] = tp("dico", m["lili"])
        m["acordou"] = tp("acordou", m["dico"])
        m["quem"] = tp("quem", m["acordou"])
        m["ninguem"] = tp("ninguém", m["quem"])
        m["dorme"] = tp("cochilou", m["ninguem"])
        m["fim"] = self.pal[-1]["b"] + 0.5
        self.marcas = m
        self.roncs = [w["a"] for w in self.pal if w["w"].lower().startswith("ronc")]
        self.fius = [w["a"] for w in self.pal if w["w"].lower().startswith("fiu")]
        # janelas de refrão: do primeiro ronc ao fiu + 0.8
        self.refroes = []
        for f in self.fius:
            r = [x for x in self.roncs if x <= f]
            if r:
                self.refroes.append((r[-2] if len(r) >= 2 else r[-1], f + 0.8))
        # menções de cada personagem (para destacar quem a corrente está citando)
        self.mencoes = {}
        for nome, chave in (("gato", "gato"), ("cao", "cachorro"), ("lili", "lili"), ("dico", "dico"),
                            ("vovo", "vovó")):
            self.mencoes[nome] = [w["a"] for w in self.pal if w["w"].lower().strip('",.!?').startswith(chave)]
        self.batem = []
        print("marcas", m, "refrões", [(round(a, 1), round(b, 1)) for a, b in self.refroes], flush=True)

    def gesto(self, t):
        f = ((t - D.FASE) / D.BEAT) % 2.0
        sw = math.sin(math.pi * f)
        m = self.marcas
        if m["dico"] <= t < m["dico"] + 2.2:      # rindo
            return dict(braco_e=-40 - 20 * abs(math.sin(t * 12)), braco_d=40 + 20 * abs(math.sin(t * 12)),
                        cabeca=8 * math.sin(t * 14))
        return dict(braco_e=-25 - 20 * sw, braco_d=25 - 20 * sw, perna_e=-4 * sw, perna_d=-4 * sw, cabeca=5 * sw)

    def destaque(self, nome, t):
        for tt in self.mencoes.get(nome, []):
            if tt - 0.05 <= t < tt + 0.45:
                return 1 - (t - tt) / 0.5
        return 0.0

    def no_refrao(self, t):
        return any(a - 0.1 <= t < b for a, b in self.refroes)

    def varanda(self, b, t, congela=False):
        m = self.marcas
        b.paste(D.fundo("quintal"))
        d = ImageDraw.Draw(b)
        d.rectangle((0, 900, W, H), fill=(170, 120, 80))
        for x in range(0, W, 120):
            d.line((x, 900, x - 60, H), fill=(150, 104, 66), width=4)
        congelado = congela
        # cadeira + vovó sentada (atrás da frente da cadeira)
        cadeira(b, X_VOVO, 1000)
        bal = 0 if congelado else 4 * math.sin(t * 2.2)
        acorda = congela and t < m["dorme"]
        D.cola(b, vovo_img(720, dormindo=not acorda, sentada=True), X_VOVO, 1000 - 300, 1.0, rot=bal)
        cadeira(b, X_VOVO, 1000, frente=True)
        if t >= m["gato"] - 0.1:
            g = C.ease_out((t - m["gato"]) / 0.6)
            k = self.destaque("gato", t)
            gato(b, X_GATO + 40, 690 - 120 * k, 0.7, pulo=(1 - g) * 300)
        if t >= m["cao"] - 0.1:
            g = C.ease_out((t - m["cao"]) / 0.6)
            k = self.destaque("cao", t)
            cachorro(b, X_CAO - (1 - g) * 900, 1030, 1.15, boca=max(k, 0.0 if congelado else 0))
            if k > 0.2 and not congelado:
                PV.onomato(b, "AU!", X_CAO - 150, 640, k, (150, 90, 40), 90)
        if t >= m["lili"] - 0.1:
            g = C.ease_out((t - m["lili"]) / 0.6)
            k = self.destaque("lili", t)
            self.pessoa(b, t if not congelado else 0, "lili", 460 + 40 * k, X_LILI + (1 - g) * 700, by=1010)
            if k > 0.2 and not congelado:
                PV.onomato(b, "AAAH!", X_LILI, 480, k, ROSA, 100)
        if t >= m["dico"] - 0.1:
            g = C.ease_out((t - m["dico"]) / 0.6)
            k = self.destaque("dico", t)
            if congelado:
                D.cola(b, D.boneco("juca", 600), X_DICO, 1010, 1.0)
            else:
                self.dico(b, t, X_DICO + (1 - g) * 700, 1010, 600 + 40 * k)
            if k > 0.2 and not congelado:
                PV.onomato(b, "HA HA!", X_DICO, 360, k, AMARELO, 100)
        if not congelado and t < m["acordou"]:
            zzz(b, X_VOVO + 120, 360, t)

    def close_vovo(self, b, t, a0):
        b.alpha_composite(PV.raios((200, 215, 255), (225, 235, 255), t * 0.5))
        D.cola(b, vovo_img(1250), W / 2, 1500, 1.0, rot=5 * math.sin(t * 2.5))
        k_r = [x for x in self.roncs if a0 - 0.1 <= x <= t]
        for i, x in enumerate(k_r[-2:]):
            PV.onomato(b, "RONC!", 520 + 880 * (i % 2), 330, C.back_out((t - x) / 0.2), (140, 120, 230), 170,
                       rot=(-8, 8)[i % 2])
        f = [x for x in self.fius if a0 <= x <= t]
        if f:
            PV.onomato(b, "FIU!", W / 2, 200, C.back_out((t - f[-1]) / 0.2), AZUL, 190)

    def close_novo(self, b, t, quem, t0):
        cores = {"gato": ((255, 200, 120), (255, 225, 170)), "cao": ((190, 150, 110), (220, 190, 150)),
                 "lili": ((250, 170, 210), (255, 205, 230)), "dico": ((255, 215, 80), (255, 235, 150))}
        b.alpha_composite(PV.raios(*cores[quem], t))
        if quem == "gato":
            gato(b, W / 2 + 120, 980, 2.4, pulo=160 * abs(math.sin(min(1, (t - t0) / 0.7) * math.pi)))
            PV.onomato(b, "MIAU!", W / 2, 180, C.back_out((t - t0 - 0.7) / 0.25), (220, 120, 40), 150)
        elif quem == "cao":
            cachorro(b, W / 2 + 200, 1000, 2.4, boca=abs(math.sin(t * 9)))
            PV.onomato(b, "AU! AU!", W / 2, 180, C.back_out((t - t0 - 0.6) / 0.25), (150, 90, 40), 150)
        elif quem == "lili":
            self.pessoa(b, t, "lili", 1000, W / 2, by=1350)
            PV.onomato(b, "AAAH!", W / 2, 160, C.back_out((t - t0 - 0.6) / 0.25), ROSA, 160)
        else:
            self.dico(b, t, W / 2, 1450, 1200)
            PV.onomato(b, "HA HA HA!", W / 2, 160, C.back_out((t - t0 - 0.5) / 0.25), (230, 120, 20), 150)

    def frame(self, t):
        m = self.marcas
        b = Image.new("RGBA", (W, H))
        for a, f in self.refroes:
            if a - 0.1 <= t < f and t < m["acordou"]:
                self.close_vovo(b, t, a)
                break
        else:
            novo = None
            for quem in ("gato", "cao", "lili", "dico"):
                if m[quem] - 0.15 <= t < m[quem] + 2.0:
                    novo = quem
            if 6.0 <= t < m["v1"] - 0.2:
                self.close_vovo(b, t, t + 1)
                zzz(b, W / 2 + 250, 420, t)
            elif t < m["v1"] - 0.2:
                self.varanda(b, t)
                C.texto_c(b, "shhh...", W / 2, 260, 120, (90, 90, 160), stroke=8, stroke_cor=(255, 255, 255))
                k = C.back_out((t - 0.3) / 0.5)
                C.texto_c(b, "A Vovó Cochilou", W / 2, 120, int(110 * max(0.05, k)), AMARELO, stroke=10,
                          stroke_cor=(60, 40, 90))
            elif novo:
                self.close_novo(b, t, novo, m[novo])
            elif m["acordou"] - 0.15 <= t < m["dorme"] - 0.15:
                self.varanda(b, t, congela=True)
                if t < m["quem"] - 0.1:
                    PV.onomato(b, "!", X_VOVO + 200, 300, C.back_out((t - m["acordou"]) / 0.2), VERM, 220)
                elif t < m["ninguem"] - 0.1:
                    D.balao(b, "Quem foi?", X_VOVO, 260, 110, VERM, C.back_out((t - m["quem"]) / 0.25))
                else:
                    D.balao(b, "Ninguém!", W / 2, 260, 120, AZUL, C.back_out((t - m["ninguem"]) / 0.25))
            elif t >= m["dorme"] - 0.15:
                self.varanda(b, t)
                escuro = Image.new("RGBA", (W, H), (20, 20, 60, int(120 * C.clamp((t - m["dorme"]) / 2))))
                b.alpha_composite(escuro)
                zzz(b, X_VOVO + 120, 360, t)
                if t > m["fim"] - 1.0:
                    k = C.back_out((t - m["fim"] + 1.0) / 0.5)
                    C.texto_c(b, "Turma do Dico", W / 2, 200, int(130 * max(0.05, k)), AMARELO, stroke=12,
                              stroke_cor=(60, 40, 90))
            else:
                self.varanda(b, t)
        if t < m["fim"]:
            D.karaoke(b, self.linhas, t)
        return b.convert("RGB")


def main():
    pasta, saida = Path(sys.argv[1]), sys.argv[2]
    ini = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
    fim = float(sys.argv[4]) if len(sys.argv) > 4 else None
    D.carrega(pasta)
    D.BEAT = 60 / 104
    mp3 = pasta / "vovo_cochilou.mp3"
    print("fase da batida", D.acha_batida(mp3), flush=True)
    pal = json.loads((pasta / "vovo_cochilou_palavras.json").read_text())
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
