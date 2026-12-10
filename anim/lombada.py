"""Vídeo 7: como a lombada eletrônica sabe a sua velocidade (e por que ela é brasileira).

python lombada.py <pasta> <saida.mp4> [inicio] [fim]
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
VERM = (226, 76, 60)
VERDE = (90, 210, 110)
CEU1, CEU2 = (130, 185, 235), (215, 235, 250)
ASF = (70, 72, 78)
CHAO = 800          # topo do asfalto na vista de lado


def gradiente(c1, c2):
    g = np.linspace(0, 1, H)[:, None, None]
    arr = (np.array(c1)[None, None] * (1 - g) + np.array(c2)[None, None] * g).repeat(W, 1)
    return Image.fromarray(arr.astype(np.uint8)).convert("RGBA")


@lru_cache(4)
def rua(corte=False):
    im = gradiente(CEU1, CEU2)
    d = ImageDraw.Draw(im)
    # prédios ao fundo
    rng = np.random.default_rng(5)
    x = -20
    while x < W:
        w = int(rng.integers(140, 260))
        h = int(rng.integers(160, 380))
        cor = tuple(int(c) for c in rng.integers(150, 210, 3))
        d.rectangle((x, CHAO - 60 - h, x + w, CHAO - 60), fill=cor)
        for yy in range(CHAO - 40 - h, CHAO - 90, 60):
            for xx in range(x + 20, x + w - 30, 50):
                d.rectangle((xx, yy, xx + 24, yy + 32), fill=(235, 240, 250))
        x += w + 20
    d.rectangle((0, CHAO - 60, W, CHAO), fill=(190, 190, 185))   # calçada
    if corte:
        d.rectangle((0, CHAO, W, CHAO + 40), fill=ASF)
        d.rectangle((0, CHAO + 40, W, H), fill=(150, 120, 85))
        rng = np.random.default_rng(1)
        for _ in range(300):
            xx, yy = rng.integers(0, W), rng.integers(CHAO + 45, H)
            d.ellipse((xx - 3, yy - 3, xx + 3, yy + 3), fill=(125, 98, 68))
    else:
        d.rectangle((0, CHAO, W, H), fill=ASF)
        for xx in range(0, W, 160):
            d.rectangle((xx, CHAO + 120, xx + 80, CHAO + 132), fill=(240, 240, 240))
    return im


def carro(base, x, y, cor=(40, 90, 170), esc=1.0, pulo=0.0, ang=0.0):
    """Carro de lado, frente para a direita. (x, y) = meio, chão."""
    w, h = 360 * esc, 120 * esc
    lay = Image.new("RGBA", (int(w + 80), int(h * 2 + 80)), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    ox, oy = 40, int(h * 2 + 40)
    d.rounded_rectangle((ox, oy - h - 30 * esc, ox + w, oy - 30 * esc), 30 * esc, fill=cor)
    d.rounded_rectangle((ox + w * 0.22, oy - h - 90 * esc, ox + w * 0.72, oy - h - 10 * esc), 30 * esc, fill=cor)
    d.rounded_rectangle((ox + w * 0.27, oy - h - 78 * esc, ox + w * 0.68, oy - h - 22 * esc), 18 * esc,
                        fill=(200, 225, 245))
    for cx in (ox + w * 0.2, ox + w * 0.8):
        d.ellipse((cx - 38 * esc, oy - 70 * esc, cx + 38 * esc, oy + 6 * esc), fill=(25, 25, 28))
        d.ellipse((cx - 16 * esc, oy - 48 * esc, cx + 16 * esc, oy - 16 * esc), fill=(160, 160, 170))
    d.ellipse((ox + w - 20 * esc, oy - h - 10 * esc, ox + w + 4 * esc, oy - h + 14 * esc), fill=(255, 240, 170))
    if ang:
        lay = lay.rotate(ang, resample=Image.BICUBIC, center=(ox + w / 2, oy))
    base.alpha_composite(lay, (int(x - ox - w / 2), int(y - oy - pulo)))


SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc",
       "8": "abcdefg", "9": "abcdfg"}


def digito(d, x, y, ch, h, cor, apagado=(60, 20, 20)):
    w = h * 0.55
    t = h * 0.12
    seg = {"a": (x + t, y, x + w - t, y + t), "g": (x + t, y + h / 2 - t / 2, x + w - t, y + h / 2 + t / 2),
           "d": (x + t, y + h - t, x + w - t, y + h), "f": (x, y + t, x + t, y + h / 2 - t / 2),
           "b": (x + w - t, y + t, x + w, y + h / 2 - t / 2), "e": (x, y + h / 2 + t / 2, x + t, y + h - t),
           "c": (x + w - t, y + h / 2 + t / 2, x + w, y + h - t)}
    for k, r in seg.items():
        d.rectangle(r, fill=cor if k in SEG.get(ch, "") else apagado)


def painel(base, x, y, valor, cor=VERDE, esc=1.0, limite=None):
    """Totem da lombada eletrônica: (x, y) = pé no chão."""
    d = ImageDraw.Draw(base)
    s = esc
    d.rectangle((x - 18 * s, y - 520 * s, x + 18 * s, y), fill=(120, 125, 135))
    d.rounded_rectangle((x - 150 * s, y - 760 * s, x + 150 * s, y - 480 * s), 20 * s, fill=(30, 32, 38),
                        outline=(200, 200, 210), width=int(6 * s))
    if limite is not None:
        d.ellipse((x - 60 * s, y - 900 * s, x + 60 * s, y - 780 * s), fill=(255, 255, 255), outline=VERM,
                  width=int(14 * s))
        C.texto_c(base, str(limite), x, y - 840 * s, int(50 * s), C.PRETO, extra=False)
    txt = "" if valor is None else str(int(valor))
    txt = txt.rjust(2)[-3:]
    hgt = 150 * s
    xs = x - (len(txt) * hgt * 0.7) / 2
    for i, ch in enumerate(txt):
        digito(d, xs + i * hgt * 0.7, y - 700 * s, ch, hgt, cor if ch != " " else (60, 20, 20),
               apagado=(40, 30, 30))
    d.text((x, y - 520 * s), "km/h", font=C.fonte(int(30 * s), True), fill=(220, 220, 220), anchor="mb")


def placa(base, txt, x, y, tam=44, cor=AMARELO, centro=True):
    f = C.fonte(tam, True)
    d = ImageDraw.Draw(base)
    lw = d.textlength(txt, font=f)
    if centro:
        x -= lw / 2 + 16
    d.rounded_rectangle((x, y, x + lw + 32, y + tam * 1.5), 14, fill=(25, 25, 30), outline=cor, width=4)
    d.text((x + 16, y + tam * 0.12), txt, font=f, fill=cor)


def ano(base, txt, x=W - 70, y=70):
    f = C.fonte(64, True)
    d = ImageDraw.Draw(base)
    lw = d.textlength(txt, font=f)
    d.rounded_rectangle((x - lw - 40, y, x, y + 100), 20, fill=(25, 25, 30))
    d.text((x - lw - 20, y + 8), txt, font=f, fill=AMARELO)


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
        return t - self.fala(k)

    # ---- cenas ----
    def c_gancho(self, t, tl):
        a1 = self.lt(1, t)
        base = rua().copy()
        px = 1350
        ciclo = tl % 4.5
        cx = -300 + ciclo * 520
        passou = cx > px - 200
        painel(base, px, CHAO - 20, 38 if passou else None, VERDE, 0.8, limite=40)
        carro(base, cx, CHAO + 60)
        if a1 > 0:
            placa(base, "INVENTADA EM CURITIBA", W / 2 - 300, 120, 56)
        return base

    def c_titulo(self, t, tl):
        base = Image.new("RGBA", (W, H), C.PRETO + (255,))
        k = max(0.05, C.back_out(tl / 0.6))
        C.texto_c(base, "Como a", W / 2, 340, int(76 * k), C.BRANCO)
        C.texto_c(base, "LOMBADA ELETRÔNICA", W / 2, 470, int(110 * k), AMARELO)
        C.texto_c(base, "sabe a sua velocidade?", W / 2, 600, int(76 * k), C.BRANCO)
        return base

    def c_fisica(self, t, tl):
        a3 = self.lt(3, t)
        base = rua().copy()
        d = ImageDraw.Draw(base)
        bx = 960
        d.chord((bx - 120, CHAO - 40, bx + 120, CHAO + 40), 180, 360, fill=(240, 200, 40))
        for k in range(4):
            d.polygon([(bx - 100 + k * 55, CHAO - 2), (bx - 75 + k * 55, CHAO - 30), (bx - 55 + k * 55, CHAO - 30),
                       (bx - 80 + k * 55, CHAO - 2)], fill=(30, 30, 30))
        if a3 < 0:
            placa(base, "QUEBRA-MOLAS", W / 2, 120, 64)
            cx = -300 + (tl % 4) * 700
            dist = abs(cx - bx)
            pulo = max(0, 160 - dist) * 1.2 if dist < 160 else 0
            carro(base, cx, CHAO + 60, pulo=pulo, ang=-8 if 0 < bx - cx < 160 else (8 if 0 < cx - bx < 160 else 0))
        else:
            k = C.clamp(a3 / 3)
            # carro da frente freia em cima, o de trás bate
            fx = bx - 260
            tx = -200 + 900 * C.ease_out(k)
            carro(base, fx, CHAO + 60, cor=(160, 60, 60))
            carro(base, min(tx, fx - 360), CHAO + 60)
            if tx >= fx - 360:
                C.texto_c(base, "PÁ!", fx - 180, 520, 120, VERM)
            placa(base, "FREIA EM CIMA · O DE TRÁS BATE", W / 2, 120, 50, VERM)
        return base

    def c_ideia(self, t, tl):
        a5 = self.lt(5, t)
        base = rua().copy()
        if a5 < 0:
            ano(base, "PERKONS · CURITIBA", y=70)
            d = ImageDraw.Draw(base)
            bx = 960
            d.chord((bx - 120, CHAO - 40, bx + 120, CHAO + 40), 180, 360, fill=(240, 200, 40))
            C.texto_c(base, "!", bx - 300, 400, 200, VERM)
            carro(base, bx - 320, CHAO + 60, cor=(60, 140, 90))
        else:
            k = C.ease_out(a5 / 1.2)
            painel(base, 1300, CHAO - 20, int(42 * k) if k > 0.3 else None, VERDE, 0.85, limite=40)
            cx = -300 + ((tl * 380) % 1800)
            carro(base, cx, CHAO + 60)
            placa(base, "E SE A RUA SÓ MOSTRASSE A VELOCIDADE?", W / 2 - 200, 120, 46)
        return base

    def c_lacos(self, t, tl):
        a6, a7, a8 = self.lt(6, t), self.lt(7, t), self.lt(8, t)
        base = rua(corte=True).copy()
        d = ImageDraw.Draw(base)
        l1, l2 = 760, 1160
        on = [False, False]
        cx = -300 + ((tl * 420) % 2400) if a7 > 0 else -600
        for i, lx in enumerate((l1, l2)):
            perto = abs(cx - lx) < 150
            on[i] = perto
            cor = AMARELO if perto else (200, 140, 60)
            for r in range(3):
                d.rectangle((lx - 90 + r * 10, CHAO + 8 + r * 6, lx + 90 - r * 10, CHAO + 34 - r * 6), outline=cor,
                            width=4)
            if perto and a7 > 0:
                for r in (60, 110, 160):
                    d.arc((lx - r, CHAO + 20 - r, lx + r, CHAO + 20 + r), 200, 340, fill=AMARELO, width=4)
        if a6 > 0.5:
            seta = (l1 + 90, CHAO + 70, l2 - 90, CHAO + 70)
            d.line(seta, fill=(255, 255, 255), width=5)
            d.text(((l1 + l2) / 2, CHAO + 80), "distância conhecida", font=C.fonte(34, True), fill=(255, 255, 255),
                   anchor="mt")
        carro(base, cx, CHAO + 4)
        if a8 > 0:
            rel = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            dr = ImageDraw.Draw(rel)
            for i, lx in enumerate((l1, l2)):
                dr.rounded_rectangle((lx - 120, 300, lx + 120, 400), 20, fill=(25, 25, 30, 230))
            base.alpha_composite(rel)
            t1 = "12:00:00,00"
            C.texto_c(base, "1ª ESPIRA" if True else "", l1, 330, 34, AMARELO)
            C.texto_c(base, "2ª ESPIRA", l2, 330, 34, AMARELO)
            C.texto_c(base, "marca a hora", l1, 375, 26, C.BRANCO, extra=False)
            C.texto_c(base, "marca a hora", l2, 375, 26, C.BRANCO, extra=False)
        placa(base, "EMBAIXO DO ASFALTO: 2 ESPIRAS DE FIO", W / 2, 120, 50)
        return base

    def c_conta(self, t, tl):
        a10, a11 = self.lt(10, t), self.lt(11, t)
        base = Image.new("RGBA", (W, H), (34, 38, 48, 255))
        d = ImageDraw.Draw(base)
        if a10 < 0:
            C.texto_c(base, "velocidade =", W / 2, 360, 100, C.BRANCO)
            C.texto_c(base, "distância ÷ tempo", W / 2, 520, 120, AMARELO)
        else:
            linhas = [("3 m ÷ 0,2 s", 0.5), ("= 15 m/s", 3.5), ("= 54 km/h", 6.0)]
            for i, (txt, t0) in enumerate(linhas):
                if a10 > t0:
                    al = C.clamp((a10 - t0) / 0.4)
                    C.texto_c(base, txt, W / 2, 260 + i * 190, 120, AMARELO if i == 2 else C.BRANCO, alpha=al)
            if a11 > 0:
                C.texto_c(base, "em milésimos de segundo", W / 2, 880, 50, C.BRANCO, extra=False)
        return base

    def c_tolerancia(self, t, tl):
        a12, a13 = self.lt(12, t), self.lt(13, t)
        base = Image.new("RGBA", (W, H), (34, 38, 48, 255))
        d = ImageDraw.Draw(base)
        painel(base, 420, 1000, 68, VERM, 0.9, limite=60)
        if a12 > 1:
            C.texto_c(base, "MEDIDO: 68", 1250, 300, 80, C.BRANCO)
        if a12 > 3:
            C.texto_c(base, "− 7 de margem", 1250, 420, 70, AMARELO)
        if a12 > 5:
            C.texto_c(base, "= 61", 1250, 560, 110, C.BRANCO)
        if a13 > 0.5:
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(lay).rounded_rectangle((980, 680, 1520, 820), 24, fill=VERM + (240,))
            base.alpha_composite(lay)
            C.texto_c(base, "61 > 60: MULTA", 1250, 750, 64, C.BRANCO)
        C.texto_c(base, "até 100 km/h", 1250, 180, 44, C.BRANCO, extra=False)
        return base

    def c_primeira(self, t, tl):
        a15 = self.lt(15, t)
        base = rua().copy()
        d = ImageDraw.Draw(base)
        # escola
        d.rectangle((140, 360, 820, CHAO - 60), fill=(240, 220, 170), outline=(160, 130, 90), width=6)
        d.polygon([(110, 370), (480, 220), (850, 370)], fill=(190, 80, 60))
        for xx in (200, 370, 560):
            d.rectangle((xx, 440, xx + 110, 540), fill=(110, 160, 210), outline=(120, 90, 60), width=5)
        d.rectangle((420, 600, 540, CHAO - 60), fill=(120, 80, 50))
        C.texto_c(base, "ESCOLA", 480, 400, 40, (120, 70, 40))
        painel(base, 1300, CHAO - 20, 38, VERDE, 0.8, limite=40)
        cx = -300 + ((tl * 360) % 2400)
        carro(base, cx, CHAO + 60)
        ano(base, "20/08/1992")
        placa(base, "CURITIBA", 480, 100, 56)
        if a15 > 3:
            placa(base, "FUNCIONA ATÉ HOJE", 1650, 420, 46, VERDE)
        return base

    def c_final(self, t, tl):
        base = rua().copy()
        cx = -300 + ((tl * 420) % 2400)
        painel(base, 1300, CHAO - 20, 40 if cx > 1100 else None, VERDE, 0.8, limite=40)
        carro(base, cx, CHAO + 60)
        return base

    def cta(self, base, tl, texto):
        lay = Image.new("RGBA", (W, H), (0, 0, 0, int(170 * C.clamp(tl / 0.4))))
        base.alpha_composite(lay)
        C.texto_c(base, "Que coisa do trânsito", W / 2, 470, 80, C.BRANCO, alpha=C.clamp(tl / 0.4))
        C.texto_c(base, "você quer ver explicada?", W / 2, 580, 90, AMARELO, alpha=C.clamp(tl / 0.4))
        C.texto_c(base, "Conta nos comentários", W / 2, 700, 50, C.BRANCO, extra=False,
                  alpha=C.clamp((tl - 0.3) / 0.4))


HOLD = {"gancho": 0.4, "titulo": 2.6, "fisica": 0.5, "ideia": 0.5, "lacos": 0.5, "conta": 0.5, "tolerancia": 0.5,
        "primeira": 0.5, "final": 0.8}

EXIBE_LOMBADA = [("mil novecentos e noventa e dois", "1992"), ("cinquenta e quatro", "54"), ("quinze", "15"),
                 ("cem quilômetros", "100 quilômetros"), ("sete quilômetros", "7 quilômetros"),
                 ("três metros", "3 metros"), ("vinte de agosto", "20 de agosto")]


def main():
    import subprocess
    import wave
    pasta, saida = Path(sys.argv[1]), sys.argv[2]
    ini = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
    fim = float(sys.argv[4]) if len(sys.argv) > 4 else None
    T.HOLD.clear()
    T.HOLD.update(HOLD)
    C.carrega(pasta)
    C.EXIBE[:0] = EXIBE_LOMBADA
    nome = "curiosidade_lombada"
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
