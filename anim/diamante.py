"""Vídeo 2: o diamante divergente (cruzamento que troca os carros de lado), visto de cima.

python diamante.py <pasta> <saida.mp4> [inicio] [fim]
"""
import json
import math
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).parent))
import cresci_ep as C  # noqa: E402
import trevo as T  # noqa: E402

W, H, FPS, SR = C.W, C.H, C.FPS, C.SR
L = T.L
AZ, LAR = (90, 170, 255), (255, 150, 60)

# ---------- geometria ----------
EB_OFF = T._junta(T._lin((-L, 40), (-900, 40), 60), T._bez((-900, 40), (-500, 40), (-300, 260), (-70, 260)))
EB_ON = T._junta(T._bez((70, 260), (300, 260), (500, 40), (900, 40)), T._lin((900, 40), (L, 40), 60))
WB_OFF = [(-x, -y) for x, y in EB_OFF]
WB_ON = [(-x, -y) for x, y in EB_ON]          # começa em (-70,-260) indo para oeste
AV_N = T._lin((35, L), (35, -L), 240)
AV_S = [(-x, -y) for x, y in AV_N]
ESQ_COMUM = T._junta(T._lin((35, L), (35, -200), 120), T._bez((35, -200), (35, -255), (10, -260), (-70, -260)), WB_ON)
DDI_N = T._junta(T._lin((35, L), (35, 420), 100), T._bez((35, 420), (35, 350), (-35, 330), (-35, 270)),
                 T._lin((-35, 270), (-35, -270), 60), T._bez((-35, -270), (-35, -330), (35, -350), (35, -420)),
                 T._lin((35, -420), (35, -L), 100))
DDI_S = [(-x, -y) for x, y in DDI_N]
DDI_ESQ = T._junta(T._lin((35, L), (35, 420), 100), T._bez((35, 420), (35, 350), (-35, 330), (-35, 270)),
                   T._lin((-35, 270), (-35, -200), 60), T._bez((-35, -200), (-35, -245), (-50, -260), (-70, -260)), WB_ON)

for nome, pts in {"eb_off": EB_OFF, "eb_on": EB_ON, "wb_off": WB_OFF, "wb_on": WB_ON, "av_n": AV_N, "av_s": AV_S,
                  "esq_comum": ESQ_COMUM, "ddi_n": DDI_N, "ddi_s": DDI_S, "ddi_esq": DDI_ESQ,
                  "hw_l": T.RETO, "hw_o": [(-x, -y) for x, y in T.RETO]}.items():
    T.CAM[nome] = T.Caminho(pts)
S_ESQ = T.CAM["esq_comum"]
S_PARA = L + 200 - 20   # onde o carro da esquerda espera no diamante comum


@lru_cache(48)
def mapa(cfg, esc, cx, cy):
    """cfg: C = diamante comum, D = divergente; G = guias coloridas dos sentidos."""
    cam = T.Cam(esc, cx, cy)
    im = Image.new("RGB", (W, H), T.GRAMA)
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(9)
    for _ in range(260):
        x, y = rng.integers(0, W), rng.integers(0, H)
        rr = rng.integers(20, 70)
        d.ellipse((x - rr, y - rr // 2, x + rr, y + rr // 2), fill=T.GRAMA2)
    for pts in (EB_OFF[60:], EB_ON[:61], WB_OFF[60:], WB_ON[:61]):
        T._pista(d, cam, pts, 34)
    T._poli(d, cam, [(-L, 0), (L, 0)], 150, T.BORDA)
    T._poli(d, cam, [(-L, 0), (L, 0)], 140, T.ASFALTO)
    T._tracejado(d, cam, [(-L, 0), (L, 0)], (245, 200, 60), cheio=True)
    T._tracejado(d, cam, [(-L, 20), (L, 20)], (240, 240, 240))
    T._tracejado(d, cam, [(-L, -20), (L, -20)], (240, 240, 240))
    # avenida por cima (viaduto)
    sombra = Image.new("L", (W, H), 0)
    ImageDraw.Draw(sombra).line([cam.tela((14, -L)), cam.tela((14, L))], fill=150, width=int(170 * esc))
    im.paste((20, 25, 20), (0, 0), sombra.filter(ImageFilter.GaussianBlur(14 * esc)))
    d = ImageDraw.Draw(im)
    _ = T._poli(d, cam, [(0, -L), (0, L)], 160, (200, 200, 195))
    T._poli(d, cam, [(0, -L), (0, L)], 140, (82, 86, 94))
    # alargamento nas pontas das rampas
    for y in (260, -260):
        d.rectangle([cam.tela((-110, y - 40)), cam.tela((110, y + 40))], fill=(82, 86, 94))
    if "C" in cfg:
        T._tracejado(d, cam, [(0, -L), (0, L)], (245, 200, 60), cheio=True)
    else:
        for y0, y1 in ((-L, -400), (400, L)):
            T._tracejado(d, cam, [(0, y0), (0, y1)], (245, 200, 60), cheio=True)
        # mureta central no trecho invertido
        d.line([cam.tela((0, -230)), cam.tela((0, 230))], fill=(225, 225, 215), width=max(2, int(14 * esc)))
    for x in (-35, 35):
        pass
    if "G" in cfg:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(lay)
        for pts, cor in ((DDI_N if "D" in cfg else AV_N, AZ), (DDI_S if "D" in cfg else AV_S, LAR)):
            dl.line([cam.tela(p) for p in pts[60:-60]], fill=cor + (200,), width=max(3, int(16 * esc)), joint="curve")
        im = Image.alpha_composite(im.convert("RGBA"), lay).convert("RGB")
    return im


def semaforo(d, cam, pos, verde):
    p = cam.tela(pos)
    s = max(0.6, cam.esc)
    d.rounded_rectangle((p[0] - 16 * s, p[1] - 34 * s, p[0] + 16 * s, p[1] + 34 * s), 8, fill=(30, 30, 30))
    d.ellipse((p[0] - 10 * s, p[1] - 28 * s, p[0] + 10 * s, p[1] - 8 * s), fill=(230, 50, 40) if not verde else (70, 30, 30))
    d.ellipse((p[0] - 10 * s, p[1] + 8 * s, p[0] + 10 * s, p[1] + 28 * s), fill=(60, 210, 90) if verde else (30, 60, 35))


class Video(T.Video):
    def __init__(self, segs):
        super().__init__(segs)
        self.tr_comum = T.Transito(["hw_l", "hw_o", "av_n", "av_s", "eb_off", "wb_off"], 1.6, 220, 11)
        self.tr_ddi = T.Transito(["hw_l", "hw_o", "ddi_n", "ddi_s", "eb_off", "wb_off"], 1.6, 220, 12)

    def _m(self, cfg, cam):
        return mapa(cfg, round(cam.esc, 3), round(cam.cx, 1), round(cam.cy, 1)).convert("RGBA")

    def c_gancho(self, t, tl):
        cam = T.Cam(1.0, 0, 120)
        base = self._m("D", cam)
        d = ImageDraw.Draw(base)
        self.tr_ddi.desenha(d, cam, t)
        s = L - 900 + 150 * tl
        T.destaque(base, d, cam, "ddi_n", s)
        if 3 < tl:
            C.etiqueta(base, "CONTRAMÃO?!", 70, 70, C.VERMELHO, 52)
        return base

    def c_titulo(self, t, tl):
        base = Image.new("RGBA", (W, H), C.PRETO + (255,))
        k = C.back_out(tl / 0.6)
        C.texto_c(base, "O cruzamento que te manda", W / 2, 420, int(76 * max(0.05, k)), C.BRANCO)
        C.texto_c(base, "para a CONTRAMÃO", W / 2, 545, int(104 * max(0.05, k)), T.AMARELO)
        C.texto_c(base, "(e é mais seguro)", W / 2, 665, int(64 * max(0.05, k)), C.BRANCO)
        return base

    def c_diamante(self, t, tl):
        z = 0.7 - 0.15 * C.ease_out(tl / 3)
        cam = T.Cam(round(z, 3))
        base = self._m("C", cam)
        d = ImageDraw.Draw(base)
        self.tr_comum.desenha(d, cam, t)
        if t >= self.fala(5):
            k = C.clamp((t - self.fala(5) - 2.5) / 0.8)
            if k > 0:
                pts = [(-900, 40), (-70, 260), (900, 40), (70, -260)]
                pts = [(-900, 0), (0, 300), (900, 0), (0, -300), (-900, 0)]
                d.line([cam.tela(p) for p in pts], fill=(255, 220, 80), width=8)
                C.etiqueta(base, "DIAMANTE", 70, 70, T.AMARELO, 50)
        for y in (260, -260):
            semaforo(d, cam, (150, y), int(t / 3) % 2 == 0)
        return base

    def c_esquerda_dificil(self, t, tl):
        cam = T.Cam(1.25, 0, -230)
        base = self._m("C", cam)
        d = ImageDraw.Draw(base)
        self.tr_comum.desenha(d, cam, t)
        fases = ["FASE 1: RETO, SUBINDO", "FASE 2: RETO, DESCENDO", "FASE 3: QUEM VIRA"]
        f = int(tl / 3.2) % 3
        semaforo(d, cam, (150, -260), f == 2)
        C.etiqueta(base, fases[f], 70, 70, C.BRANCO if f < 2 else T.AMARELO, 44)
        # carro que quer virar: espera até a fase 3
        path = S_ESQ
        if f < 2:
            s = min(L - 600 + 220 * tl, S_PARA)
        else:
            s = S_PARA + 220 * (tl % 3.2)
        T.destaque(base, d, cam, "esq_comum", s)
        if f < 2:
            a = cam.tela((30, -270))
            b = cam.tela((-80, -262))
            d.line([a, b], fill=C.VERMELHO, width=8)
        ts = self.fala(9)
        if t > ts:
            k = C.back_out((t - ts) / 0.5)
            C.painel(base, (1180, 760, 1860, 1000), C.BRANCO, 24)
            C.texto_c(base, "Springfield, Missouri", 1520, 820, 40, C.PRETO)
            C.texto_c(base, "virar à esquerda: até 20 min", 1520, 920, 46, C.VERMELHO, alpha=C.clamp(k))
        return base

    def c_ideia(self, t, tl):
        cam = T.Cam(0.85, 0, 0)
        cfg = "DG" if t >= self.fala(11) else "CG"
        base = self._m(cfg, cam)
        d = ImageDraw.Draw(base)
        self.tr_ddi.desenha(d, cam, t) if "D" in cfg else self.tr_comum.desenha(d, cam, t)
        if "D" in cfg:
            C.etiqueta(base, "TROCA DE LADO", 70, 70, AZ, 48)
            for y in (340, -340):
                semaforo(d, cam, (150, y), int(t / 2.5) % 2 == 0)
        return base

    def c_esquerda_livre(self, t, tl):
        cam = T.Cam(1.1, 0, -150)
        base = self._m("D", cam)
        d = ImageDraw.Draw(base)
        self.tr_ddi.desenha(d, cam, t)
        s = L - 700 + 170 * tl
        T.destaque(base, d, cam, "ddi_esq", s)
        if t >= self.fala(14):
            C.etiqueta(base, "SÓ 2 FASES", 70, 70, T.AMARELO, 50)
        else:
            C.etiqueta(base, "VIRA SEM CRUZAR NINGUÉM", 70, 70, C.BRANCO, 44)
        return base

    def _cartao(self, linhas, tl):
        base = Image.new("RGBA", (W, H), (240, 232, 210, 255))
        d = ImageDraw.Draw(base)
        for y in range(0, H, 46):
            d.line((0, y, W, y), fill=(225, 215, 190), width=2)
        k = C.back_out(tl / 0.6)
        C.painel(base, (260, 170 + (1 - k) * 700, 1660, 900 + (1 - k) * 700), C.BRANCO, 24)
        y = 300
        for txt, tam, cor, atraso in linhas:
            C.texto_c(base, txt, W / 2, y + (1 - k) * 700, tam, cor, alpha=C.clamp((tl - atraso) / 0.4))
            y += tam * 1.6
        return base

    def c_inventor(self, t, tl):
        return self._cartao([("Gilbert Chlewicki", 84, C.PRETO, 0.3),
                             ("Universidade de Maryland (EUA)", 46, (100, 100, 100), 0.8),
                             ("2003: primeiro grande artigo", 56, C.VERMELHO, self.fala(17) - self.cena_em(t)[0]),
                             ("e o nome: diamante divergente", 46, (100, 100, 100), self.fala(17) - self.cena_em(t)[0] + 2)], tl)

    def c_franca(self, t, tl):
        return self._cartao([("Versailles, França", 84, AZ, 0.3),
                             ("o mesmo cruzamento, já existia", 46, (100, 100, 100), 1.0),
                             ("anos 1970", 110, C.VERMELHO, self.fala(19) - self.cena_em(t)[0]),
                             ("Versailles · Le Perreux-sur-Marne · Seclin", 38, (100, 100, 100),
                              self.fala(19) - self.cena_em(t)[0] + 1.5)], tl)

    def c_springfield(self, t, tl):
        base = self._cartao([("Springfield, Missouri", 72, C.PRETO, 0.3),
                             ("junho de 2009 · I-44 com a Rota 13", 44, (100, 100, 100), 0.8)], tl)
        t2 = self.fala(21)
        if t >= t2:
            tt = t - t2
            d = ImageDraw.Draw(base)
            for k, (rot, v, cor) in enumerate([("plano antigo", 10.0, (150, 150, 150)), ("diamante divergente", 3.2, C.VERDE)]):
                g = C.ease_out((tt - k * 1.2) / 0.8)
                if g <= 0:
                    continue
                y = 560 + k * 140
                wbar = 900 * v / 10 * g
                d.rounded_rectangle((420, y, 420 + wbar, y + 90), 14, fill=cor, outline=C.PRETO, width=4)
                d.text((420, y - 44), rot, font=C.fonte(34, False), fill=(90, 90, 90))
                if g > 0.7:
                    d.text((440 + wbar, y + 14), f"US$ {str(v).replace('.', ',')} mi", font=C.fonte(48), fill=C.PRETO)
        return base

    def c_numeros(self, t, tl):
        base = Image.new("RGBA", (W, H), C.CREME + (255,))
        C.fundo_creme(base, tl)
        t2, t3 = self.fala(23), self.fala(24)
        if t < t2:
            C.painel(base, (200, 200, 1720, 880), C.BRANCO, 28)
            C.texto_c(base, "pontos onde um carro pode bater em outro", W / 2, 290, 44, C.PRETO, extra=False)
            g = C.ease_out((tl - 1.0) / 1.0)
            C.texto_c(base, str(round(26 * g)), 620, 540, 220, C.VERMELHO)
            C.texto_c(base, "diamante comum", 620, 720, 44, (90, 90, 90), extra=False)
            g2 = C.ease_out((tl - 4.0) / 1.0)
            if g2 > 0:
                C.texto_c(base, str(round(14 * g2)), 1300, 540, 220, C.VERDE)
                C.texto_c(base, "divergente", 1300, 720, 44, (90, 90, 90), extra=False)
            C.texto_c(base, "Fonte: FHWA (EUA)", W / 2, 830, 28, (120, 120, 120), extra=False)
        elif t < t3:
            tt = t - t2
            C.painel(base, (200, 200, 1720, 880), C.BRANCO, 28)
            C.texto_c(base, "batidas no Missouri", W / 2, 300, 54, C.PRETO)
            C.texto_c(base, "-40% a -50%", W / 2, 520, int(170 * max(0.05, C.back_out(tt / 0.6))), C.VERDE)
            C.texto_c(base, "segundo engenheiro do departamento de transportes (NPR)", W / 2, 760, 32, (120, 120, 120),
                      extra=False)
        else:
            tt = t - t3
            C.painel(base, (200, 200, 1720, 880), C.BRANCO, 28)
            n = int(200 * C.ease_out(tt / 1.5))
            C.texto_c(base, f"+{n}", W / 2, 470, 220, AZ)
            C.texto_c(base, "nos Estados Unidos, em mais de 30 estados", W / 2, 700, 48, C.PRETO, extra=False)
        return base

    def c_pedestre(self, t, tl):
        cam = T.Cam(1.6, 0, -250)
        base = self._m("D", cam)
        d = ImageDraw.Draw(base)
        self.tr_ddi.desenha(d, cam, t)
        # pedestre atravessa em duas etapas, parando na ilha central
        ciclo = tl % 9
        if ciclo < 3:
            x = -120 + 120 * ciclo / 3
        elif ciclo < 5.5:
            x = 0
        else:
            x = min(120, 120 * (ciclo - 5.5) / 3)
        p = cam.tela((x, -150))
        r = 14
        d.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=(255, 230, 0), outline=C.PRETO, width=3)
        C.etiqueta(base, "PEDESTRE: EM DUAS ETAPAS", 70, 70, C.BRANCO, 44)
        return base

    def c_final(self, t, tl):
        z = 0.95 - 0.35 * C.ease_out(tl / 10)
        cam = T.Cam(round(z, 3))
        base = self._m("D", cam)
        d = ImageDraw.Draw(base)
        self.tr_ddi.desenha(d, cam, t)
        return base

    def cta(self, base, tl, texto):
        lay = Image.new("RGBA", (W, H), (0, 0, 0, int(170 * C.clamp(tl / 0.4))))
        base.alpha_composite(lay)
        C.texto_c(base, "Você já viu um cruzamento", W / 2, 470, 72, C.BRANCO, alpha=C.clamp(tl / 0.4))
        C.texto_c(base, "assim no Brasil?", W / 2, 580, 96, T.AMARELO, alpha=C.clamp(tl / 0.4))
        C.texto_c(base, "Conta onde nos comentários", W / 2, 700, 50, C.BRANCO, extra=False, alpha=C.clamp((tl - 0.3) / 0.4))


EXIBE_D = [("vinte minutos", "20 minutos"), ("dois mil e três", "2003"), ("anos setenta", "anos 70"),
           ("dois mil e nove", "2009"), ("dez milhões de dólares", "US$ 10 milhões"),
           ("três vírgula dois milhões", "US$ 3,2 milhões"), ("vinte e seis", "26"), ("catorze", "14"),
           ("quarenta e cinquenta por cento", "40% e 50%"), ("mais de duzentos", "mais de 200"),
           ("mais de trinta estados", "mais de 30 estados")]

T.HOLD.update({"esquerda_dificil": 0.6, "ideia": 0.6, "esquerda_livre": 0.6, "inventor": 0.6, "franca": 0.6,
               "springfield": 0.6, "numeros": 0.6, "pedestre": 0.6, "diamante": 0.6})


def main():
    pasta, saida = Path(sys.argv[1]), sys.argv[2]
    ini = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
    fim = float(sys.argv[4]) if len(sys.argv) > 4 else None
    nome = "curiosidade_diamante"
    C.carrega("/home/claude/cresci/assets")
    C.EXIBE[:0] = EXIBE_D
    rot = json.loads((pasta / f"{nome}.json").read_text())
    rel = {r["i"]: r for r in json.loads((pasta / f"{nome}_rel.json").read_text())}
    ouvidas = json.loads((pasta / f"{nome}_palavras.json").read_text())
    voz = C.le_audio(pasta / f"{nome}.mp3")
    segs, dur = T.linha_do_tempo(rot["falas"], rel, voz, ouvidas)
    v = Video(segs)
    fim = min(dur, fim or dur)
    mix = T.mixa(segs, dur, v)
    wav = Path(saida).with_suffix(".wav")
    import wave
    pcm = (np.clip(mix[int(ini * SR):int(fim * SR)], -1, 1) * 32767).astype(np.int16)
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print(f"duração {dur:.1f} s", flush=True)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", str(wav), "-af", "volume=2.8dB,alimiter=limit=0.79:level=false",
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
        [{"i": s["i"], "p": s["p"], "texto": s["texto"][:40], "t0": round(s["t0"], 2)} for s in segs], ensure_ascii=False))


if __name__ == "__main__":
    main()
