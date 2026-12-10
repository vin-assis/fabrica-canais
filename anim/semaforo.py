"""Vídeo 8: por que o semáforo é vermelho, amarelo e verde (e o primeiro explodiu).

python semaforo.py <pasta> <saida.mp4> [inicio] [fim]
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).parent))
import cresci_ep as C  # noqa: E402
import trevo as T  # noqa: E402
import lombada as L  # noqa: E402

W, H, FPS, SR = C.W, C.H, C.FPS, C.SR
AMARELO = T.AMARELO
VERM = (235, 60, 50)
VERDE = (60, 210, 100)
AMBAR = (255, 190, 30)
BRANCO = (255, 255, 240)
APAG = (55, 55, 60)
NOITE1, NOITE2 = (12, 16, 36), (34, 40, 70)


def brilho(base, x, y, r, cor, forca=1.0):
    if forca <= 0.02:
        return
    lay = Image.new("RGBA", (int(r * 6), int(r * 6)), (0, 0, 0, 0))
    c = lay.width / 2
    d = ImageDraw.Draw(lay)
    d.ellipse((c - r * 2.4, c - r * 2.4, c + r * 2.4, c + r * 2.4), fill=cor + (int(90 * forca),))
    lay = lay.filter(ImageFilter.GaussianBlur(r * 0.6))
    d = ImageDraw.Draw(lay)
    d.ellipse((c - r, c - r, c + r, c + r), fill=cor + (255,))
    base.alpha_composite(lay, (int(x - c), int(y - c)))


def semaforo(base, x, y, acesa, esc=1.0, cores=(VERM, AMBAR, VERDE)):
    """Semáforo de 3 luzes, (x, y) = topo da caixa."""
    d = ImageDraw.Draw(base)
    s = esc
    n = len(cores)
    d.rectangle((x - 14 * s, y + (90 + 120 * n) * s, x + 14 * s, y + (90 + 120 * n + 420) * s), fill=(70, 72, 78))
    d.rounded_rectangle((x - 80 * s, y, x + 80 * s, y + (60 + 120 * n) * s), 24 * s, fill=(30, 32, 36))
    for i, cor in enumerate(cores):
        cy = y + (90 + 120 * i) * s
        if i == acesa:
            brilho(base, x, cy, 46 * s, cor)
        else:
            d.ellipse((x - 46 * s, cy - 46 * s, x + 46 * s, cy + 46 * s), fill=APAG)


def noite():
    g = np.linspace(0, 1, H)[:, None, None]
    arr = (np.array(NOITE1)[None, None] * (1 - g) + np.array(NOITE2)[None, None] * g).repeat(W, 1)
    im = Image.fromarray(arr.astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(4)
    for _ in range(80):
        x, y = rng.uniform(0, W), rng.uniform(0, 600)
        d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(230, 230, 255))
    return im


def trilhos(base, y=900):
    d = ImageDraw.Draw(base)
    d.rectangle((0, y, W, H), fill=(70, 60, 50))
    for x in range(-40, W + 40, 70):
        d.rectangle((x, y + 20, x + 36, y + 70), fill=(110, 80, 50))
    d.rectangle((0, y + 26, W, y + 36), fill=(170, 170, 180))
    d.rectangle((0, y + 56, W, y + 66), fill=(170, 170, 180))


def trem(base, x, y=926, esc=1.0):
    d = ImageDraw.Draw(base)
    s = esc
    d.rectangle((x - 300 * s, y - 230 * s, x + 120 * s, y - 40 * s), fill=(40, 60, 90))
    d.rectangle((x + 120 * s, y - 160 * s, x + 260 * s, y - 40 * s), fill=(40, 60, 90))
    d.rectangle((x + 160 * s, y - 260 * s, x + 210 * s, y - 160 * s), fill=(30, 30, 36))
    d.rectangle((x - 260 * s, y - 210 * s, x - 120 * s, y - 120 * s), fill=(230, 200, 120))
    for cx in (-220, -60, 100, 210):
        d.ellipse((x + cx * s - 45 * s, y - 80 * s, x + cx * s + 45 * s, y + 10 * s), fill=(20, 20, 24))
    brilho(base, x + 262 * s, y - 120 * s, 16 * s, (255, 240, 180))


def lampiao(base, x, y, cor, esc=1.0, vidro=True):
    d = ImageDraw.Draw(base)
    s = esc
    d.rectangle((x - 10 * s, y, x + 10 * s, y + 520 * s), fill=(60, 60, 66))
    d.rounded_rectangle((x - 70 * s, y - 150 * s, x + 70 * s, y), 16 * s, fill=(40, 40, 44))
    brilho(base, x, y - 75 * s, 44 * s, cor if vidro else BRANCO)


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


def explosao(base, x, y, k):
    if k <= 0:
        return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    r = 380 * C.ease_out(k)
    pts = []
    for j in range(24):
        a = j * math.pi / 12
        rr = r * (1.0 if j % 2 == 0 else 0.55)
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    al = int(255 * max(0, 1 - k * 0.6))
    d.polygon(pts, fill=(255, 150, 40, al))
    d.polygon([(x + (p[0] - x) * 0.55, y + (p[1] - y) * 0.55) for p in pts], fill=(255, 235, 120, al))
    base.alpha_composite(lay)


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
        base = L.rua().copy()
        if a1 < 0:
            ciclo = int(tl / 1.2) % 3
            acesa = [0, 2, 1][ciclo]
            cores = (VERM, AMBAR, VERDE)
            if tl > 4.0:
                cores = (VERM, AMBAR, BRANCO)
                acesa = 2
            semaforo(base, W / 2, 140, acesa, 1.1, cores)
            if tl > 4.0:
                placa(base, "PODE SEGUIR = BRANCO?", W / 2, 60, 56)
        else:
            semaforo(base, W / 2, 140, 0, 1.1)
            explosao(base, W / 2, 360, (a1 - 1.2) / 0.8)
            if a1 > 1.2:
                C.texto_c(base, "BUM!", W / 2, 360, 200, VERM)
        return base

    def c_titulo(self, t, tl):
        base = Image.new("RGBA", (W, H), C.PRETO + (255,))
        k = max(0.05, C.back_out(tl / 0.6))
        C.texto_c(base, "Por que o", W / 2, 330, int(76 * k), C.BRANCO)
        C.texto_c(base, "SEMÁFORO", W / 2, 460, int(140 * k), AMARELO)
        C.texto_c(base, "é vermelho, amarelo e verde?", W / 2, 600, int(66 * k), C.BRANCO)
        return base

    def c_trem(self, t, tl):
        a3 = self.lt(3, t)
        base = noite()
        trilhos(base)
        x = -400 + (tl * 220) % (W + 900)
        trem(base, x)
        if a3 < 0:
            lampiao(base, 1500, 380, VERM)
            ano(base, "SÉCULO 19")
        else:
            for i, (cor, txt, t0) in enumerate(((VERM, "PERIGO", 0.0), (VERDE, "ATENÇÃO", 3.5), (BRANCO, "PODE SEGUIR", 5.0))):
                if a3 > t0:
                    xx = 480 + i * 480
                    lampiao(base, xx, 380, cor, 0.9)
                    C.texto_c(base, txt, xx, 150, 50, cor)
        return base

    def c_branco(self, t, tl):
        a4, a5, a6 = self.lt(4, t), self.lt(5, t), self.lt(6, t)
        base = noite()
        trilhos(base)
        if a6 < 0:
            d = ImageDraw.Draw(base)
            k = C.clamp((a4 - 2.0) / 1.0)
            caiu = k >= 1
            lampiao(base, 1300, 380, VERM, 1.1, vidro=not caiu)
            if 0 < k < 1:
                # vidro vermelho caindo
                y = 300 + 560 * k * k
                d.polygon([(1260, y - 40), (1340, y - 40), (1330, y + 30), (1270, y + 30)], fill=VERM)
            if caiu:
                d.polygon([(1230, 880), (1290, 870), (1330, 890), (1260, 896)], fill=VERM)
            if a5 > 0:
                x = -300 + 1300 * C.ease_out(a5 / 3)
                trem(base, x)
                if a5 > 2.5:
                    C.texto_c(base, "?!", x + 300, 420, 160, VERM)
            placa(base, "CAIU O VIDRO: SOBROU O BRANCO", W / 2, 60, 48)
        else:
            for i, (cor, txt) in enumerate(((VERM, "PARE"), (AMBAR, "ATENÇÃO"), (VERDE, "PODE SEGUIR"))):
                k = C.back_out((a6 - 0.5 - i * 1.6) / 0.4)
                if k > 0:
                    xx = 480 + i * 480
                    lampiao(base, xx, 380, cor, 0.9 * k)
                    C.texto_c(base, txt, xx, 150, int(50 * k) + 1, cor)
        return base

    def c_londres(self, t, tl):
        a8, a9 = self.lt(8, t), self.lt(9, t)
        base = noite() if a8 > 2 else L.gradiente((170, 160, 150), (210, 200, 190))
        d = ImageDraw.Draw(base)
        # Parlamento (silhueta simples)
        d.rectangle((900, 300, W, 760), fill=(110, 95, 80) if a8 <= 2 else (40, 36, 44))
        d.rectangle((1480, 120, 1600, 760), fill=(110, 95, 80) if a8 <= 2 else (40, 36, 44))
        d.polygon([(1470, 120), (1540, 30), (1610, 120)], fill=(90, 78, 66) if a8 <= 2 else (34, 30, 38))
        d.rectangle((0, 760, W, H), fill=(120, 110, 100))
        ano(base, "DEZ/1868")
        px = 600
        d.rectangle((px - 14, 260, px + 14, 900), fill=(60, 60, 66))
        braco = 0 if (a8 < 0 or (tl % 4) < 2) else -45
        for s in (-1, 1):
            ang = math.radians(braco * s)
            x2 = px + s * 260 * math.cos(ang)
            y2 = 320 + 260 * math.sin(math.radians(braco))
            d.line((px, 320, x2, y2), fill=VERM, width=26)
        if a8 > 2:
            lampiao(base, px, 260, VERM if (tl % 4) < 2 else VERDE, 0.6)
        # policial
        d.ellipse((760, 640, 820, 700), fill=(240, 200, 170))
        d.polygon([(760, 650), (790, 590), (820, 650)], fill=(30, 40, 80))
        d.rectangle((755, 700, 825, 880), fill=(30, 40, 80))
        if a8 < 0:
            placa(base, "PRIMEIRO SEMÁFORO", 520, 120, 52)
        elif a8 < 2:
            placa(base, "JOHN PEAKE KNIGHT", 520, 120, 52)
        if a9 > 2.0:
            explosao(base, px, 200, (a9 - 2.8) / 0.8)
            if a9 > 2.8:
                C.texto_c(base, "BUM!", px, 200, 180, VERM)
        return base

    def c_eletrico(self, t, tl):
        a11 = self.lt(11, t)
        base = L.rua().copy()
        ano(base, "05/08/1914")
        placa(base, "CLEVELAND · JAMES HOGE", W / 2 - 260, 60, 50)
        acesa = 0 if (tl % 3) < 1.5 else 1
        semaforo(base, W / 2 + 300, 180, acesa, 1.0, cores=(VERM, VERDE))
        cx = -300 + ((tl * 380) % 2400)
        if acesa == 1:
            L.carro(base, cx, L.CHAO + 60)
        else:
            L.carro(base, W / 2 - 100, L.CHAO + 60)
        if a11 > 0.3:
            placa(base, "SÓ DUAS CORES", W / 2 + 300, 960 - 180, 46, (255, 255, 255))
        return base

    def c_potts(self, t, tl):
        a13 = self.lt(13, t)
        base = L.rua().copy()
        ano(base, "1920 · DETROIT")
        placa(base, "WILLIAM POTTS", W / 2 - 300, 60, 56)
        cic = (tl % 6)
        acesa = 0 if cic < 2.5 else (2 if cic < 5 else 1)
        semaforo(base, W / 2 + 300, 150, acesa, 1.0)
        if a13 > 0:
            if acesa == 1:
                placa(base, "VAI MUDAR!", W / 2 - 300, 300, 70, AMBAR)
            L.carro(base, W / 2 - 350 + 200 * C.ease_out(min(1, cic / 2.5)) if acesa == 2 else W / 2 - 350,
                    L.CHAO + 60)
        return base

    def c_morgan(self, t, tl):
        a15 = self.lt(15, t)
        base = L.rua().copy()
        d = ImageDraw.Draw(base)
        ano(base, "1923")
        placa(base, "GARRETT MORGAN", W / 2 - 320, 60, 56)
        # sinal em T
        x = W / 2 + 300
        d.rectangle((x - 14, 250, x + 14, L.CHAO), fill=(70, 72, 78))
        d.rectangle((x - 240, 220, x + 240, 290), fill=(60, 60, 66))
        pos = int(tl / 1.6) % 3
        txt = ["PARE", "SIGA", "PARE TUDO"][pos]
        cor = [VERM, VERDE, AMBAR][pos]
        d.rounded_rectangle((x - 220, 200, x + 220, 310), 16, fill=cor)
        C.texto_c(base, txt, x, 255, 56, (255, 255, 255))
        if a15 > 1.5:
            placa(base, "PATENTE COMPRADA PELA GE", W / 2 - 260, 300, 46, (255, 255, 255))
        return base

    def c_final(self, t, tl):
        base = L.rua().copy()
        ciclo = int(tl / 1.4) % 3
        semaforo(base, W / 2, 140, [0, 2, 1][ciclo], 1.1)
        cx = -300 + ((tl * 380) % 2400)
        L.carro(base, cx, L.CHAO + 60)
        return base

    def cta(self, base, tl, texto):
        lay = Image.new("RGBA", (W, H), (0, 0, 0, int(170 * C.clamp(tl / 0.4))))
        base.alpha_composite(lay)
        C.texto_c(base, "Qual coisa do trânsito", W / 2, 470, 80, C.BRANCO, alpha=C.clamp(tl / 0.4))
        C.texto_c(base, "você quer ver explicada?", W / 2, 580, 90, AMARELO, alpha=C.clamp(tl / 0.4))
        C.texto_c(base, "Conta nos comentários", W / 2, 700, 50, C.BRANCO, extra=False,
                  alpha=C.clamp((tl - 0.3) / 0.4))


HOLD = {"gancho": 0.4, "titulo": 2.6, "trem": 0.5, "branco": 0.5, "londres": 0.5, "eletrico": 0.5, "potts": 0.5,
        "morgan": 0.5, "final": 0.8}

EXIBE_SEMAFORO = [("mil oitocentos e sessenta e oito", "1868"), ("mil novecentos e catorze", "1914"),
                  ("mil novecentos e vinte e três", "1923"), ("mil novecentos e vinte", "1920"),
                  ("cinco de agosto", "5 de agosto"), ("século dezenove", "século 19")]


def main():
    import subprocess
    import wave
    pasta, saida = Path(sys.argv[1]), sys.argv[2]
    ini = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
    fim = float(sys.argv[4]) if len(sys.argv) > 4 else None
    T.HOLD.clear()
    T.HOLD.update(HOLD)
    C.carrega(pasta)
    C.EXIBE[:0] = EXIBE_SEMAFORO
    nome = "curiosidade_semaforo"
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
