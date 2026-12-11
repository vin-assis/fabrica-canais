"""Vídeo 12: por que o teclado é QWERTY.

python teclado.py <pasta> <saida.mp4> [inicio] [fim]
"""
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
import cresci_ep as C  # noqa: E402
import trevo as T  # noqa: E402
import semaforo as S  # noqa: E402
import janela as J  # noqa: E402

W, H, FPS, SR = C.W, C.H, C.FPS, C.SR
AMARELO = T.AMARELO
VERM = (235, 60, 50)
AZUL = (70, 150, 240)
FUNDO = (245, 240, 228)
placa, ano = S.placa, S.ano

QWERTY = ["QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM"]
ABNT2 = ["QWERTYUIOP", "ASDFGHJKLÇ", "ZXCVBNM"]
DVORAK = ["PYFGCRL", "AOEUIDHTNS", "QJKXBMWVZ"]
ABC = ["ABCDEFGHIJ", "KLMNOPQRS", "TUVWXYZ"]


def tecla(d, x, y, s, txt, cor=(255, 255, 255), cor_txt=(40, 40, 48)):
    d.rounded_rectangle((x, y + 6, x + s, y + s + 6), int(s * 0.18), fill=(150, 150, 160))
    d.rounded_rectangle((x, y, x + s, y + s), int(s * 0.18), fill=cor)
    f = C.fonte(int(s * 0.5), True)
    lw = d.textlength(txt, font=f)
    d.text((x + (s - lw) / 2, y + s * 0.18), txt, font=f, fill=cor_txt)


def teclado(base, linhas, cx, cy, s=110, destaque=None, cor_dest=AMARELO):
    """Desenha as linhas de teclas centradas em (cx, cy); destaque = {letra: cor}."""
    d = ImageDraw.Draw(base)
    destaque = destaque or {}
    gap = s * 0.14
    alt = len(linhas) * (s + gap)
    for i, lin in enumerate(linhas):
        larg = len(lin) * (s + gap)
        x0 = cx - larg / 2 + i * s * 0.25
        y = cy - alt / 2 + i * (s + gap)
        for j, ch in enumerate(lin):
            cor = destaque.get(ch)
            tecla(d, x0 + j * (s + gap), y, s, ch, cor or (255, 255, 255))


def posicao(linhas, ch, cx, cy, s=110):
    gap = s * 0.14
    alt = len(linhas) * (s + gap)
    for i, lin in enumerate(linhas):
        if ch in lin:
            larg = len(lin) * (s + gap)
            x0 = cx - larg / 2 + i * s * 0.25
            return x0 + lin.index(ch) * (s + gap) + s / 2, cy - alt / 2 + i * (s + gap) + s / 2


def maquina(base, cx, by, s=1.0):
    """Máquina de escrever antiga, vista de frente."""
    d = ImageDraw.Draw(base)
    preto, dour = (40, 40, 46), (200, 170, 90)
    d.rounded_rectangle((cx - 380 * s, by - 340 * s, cx + 380 * s, by), 40 * s, fill=preto)
    d.rectangle((cx - 460 * s, by - 430 * s, cx + 460 * s, by - 380 * s), fill=(70, 70, 76))
    d.rectangle((cx - 300 * s, by - 520 * s, cx + 300 * s, by - 430 * s), fill=(250, 250, 245))
    for i in range(4):
        n = 11 - i
        for j in range(n):
            x = cx - n * 30 * s + j * 60 * s + 30 * s + i * 8 * s
            y = by - 240 * s + i * 55 * s
            d.ellipse((x - 22 * s, y - 22 * s, x + 22 * s, y + 22 * s), fill=dour, outline=(30, 30, 30), width=3)
    d.text((cx - 120 * s, by - 320 * s), "TYPE-WRITER", font=C.fonte(int(40 * s), True), fill=dour)


def cesta(base, cx, cy, t, bate=None, enrosca=0.0):
    """Hastes em leque saindo de um arco embaixo até o papel no alto; 'bate' = haste que sobe;
    enrosca > 0 = as duas do meio sobem juntas e se encontram no caminho."""
    d = ImageDraw.Draw(base)
    n = 15
    alvo = (cx, cy - 420)
    d.rectangle((cx - 420, cy - 470, cx + 420, cy - 430), fill=(250, 250, 245), outline=(180, 180, 180), width=3)
    for k in range(n):
        a = math.pi * (0.08 + 0.84 * k / (n - 1))
        x0, y0 = cx - 620 * math.cos(a), cy + 120 - 260 * math.sin(a) * 0.4
        sobe = 0.28
        if bate is not None and k == bate:
            sobe = 0.28 + 0.72 * abs(math.sin(t * 5))
        if enrosca > 0 and k in (6, 8):
            sobe = 0.28 + 0.5 * enrosca
        x1 = x0 + (alvo[0] - x0) * sobe
        y1 = y0 + (alvo[1] - y0) * sobe
        d.line((x0, y0, x1, y1), fill=(110, 110, 120), width=14)
        d.rounded_rectangle((x1 - 20, y1 - 20, x1 + 20, y1 + 20), 6, fill=(40, 40, 46))
    if enrosca >= 1:
        d.ellipse((cx - 70, cy - 330, cx + 70, cy - 190), outline=VERM, width=10)
        C.texto_c(base, "TRAVOU!", cx, cy - 560, 110, VERM)


def telegrafo(base, cx, by, t):
    d = ImageDraw.Draw(base)
    d.rectangle((cx - 260, by - 40, cx + 260, by), fill=(120, 80, 50))
    baixa = 12 if (t * 3) % 1 < 0.4 else 0
    d.line((cx - 180, by - 90 + baixa, cx + 160, by - 120), fill=(190, 160, 90), width=22)
    d.ellipse((cx + 140, by - 150 + baixa, cx + 210, by - 110 + baixa), fill=(30, 30, 30))
    d.rectangle((cx - 200, by - 110, cx - 160, by - 40), fill=(190, 160, 90))
    codigo = "·—··  ·  ——·  ·—·  ·—  ··—·  ——— "
    f = C.fonte(90, True)
    off = (t * 200) % 1400
    d.text((W - off, by - 420), codigo, font=f, fill=AMARELO)


def fabrica(base, x, by, s=1.0, cor=(150, 110, 90)):
    d = ImageDraw.Draw(base)
    d.rectangle((x - 120 * s, by - 160 * s, x + 120 * s, by), fill=cor)
    for k in range(3):
        d.polygon([(x - 120 * s + k * 80 * s, by - 160 * s), (x - 40 * s + k * 80 * s, by - 160 * s),
                   (x - 80 * s + k * 80 * s, by - 220 * s)], fill=cor)
    d.rectangle((x + 60 * s, by - 320 * s, x + 100 * s, by - 160 * s), fill=(110, 80, 70))


class Video(J.Video):
    def c_gancho(self, t, tl):
        a1 = self.lt(1, t)
        base = Image.new("RGBA", (W, H), (30, 32, 40, 255))
        d = ImageDraw.Draw(base)
        d.rounded_rectangle((260, 180, W - 260, 940), 60, fill=(215, 218, 226))
        if a1 < 0:
            n = min(6, int(tl / 0.5))
            dest = {ch: AMARELO for ch in "QWERTY"[:n]}
            teclado(base, QWERTY, W / 2, 560, 120, dest)
        else:
            teclado(base, ABC, W / 2, 560, 120)
            C.texto_c(base, "?", W / 2, 140, 140, AMARELO)
        return base

    def c_titulo(self, t, tl):
        base = Image.new("RGBA", (W, H), C.PRETO + (255,))
        k = max(0.05, C.back_out(tl / 0.6))
        C.texto_c(base, "Por que o teclado", W / 2, 330, int(76 * k), C.BRANCO)
        C.texto_c(base, "É QWERTY?", W / 2, 470, int(150 * k), AMARELO)
        return base

    def c_sholes(self, t, tl):
        base = Image.new("RGBA", (W, H), FUNDO + (255,))
        d = ImageDraw.Draw(base)
        ano(base, "1868")
        placa(base, "MILWAUKEE · CHRISTOPHER SHOLES", 640, 70, 46)
        # teclado de piano, em ordem alfabética
        letras = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        n = 13
        for i in range(2):
            for j in range(n):
                x = 200 + j * 118
                y = 380 + i * 250
                d.rectangle((x, y, x + 108, y + 220), fill=(255, 255, 250) if i == 0 else (40, 40, 46),
                            outline=(60, 60, 60), width=4)
                ch = letras[i * n + j]
                acesa = int(tl / 0.35) % 26 == i * n + j
                f = C.fonte(56, True)
                cor = VERM if acesa else ((40, 40, 46) if i == 0 else (250, 250, 245))
                d.text((x + 34, y + 140), ch, font=f, fill=cor)
        placa(base, "ORDEM ALFABÉTICA", W / 2, 260, 46, C.BRANCO)
        return base

    def c_hastes(self, t, tl):
        a4 = self.lt(4, t)
        base = Image.new("RGBA", (W, H), FUNDO + (255,))
        if a4 < 0:
            cesta(base, W / 2, 760, t, bate=int(tl / 0.6) % 15)
            placa(base, "CADA TECLA EMPURRA UMA HASTE", W / 2, 60, 48)
        else:
            cesta(base, W / 2, 760, t, enrosca=C.clamp((a4 - 1.5) / 1.0))
            placa(base, "DUAS VIZINHAS AO MESMO TEMPO", W / 2, 60, 48)
        return base

    def c_separar(self, t, tl):
        a6 = self.lt(6, t)
        base = Image.new("RGBA", (W, H), FUNDO + (255,))
        d = ImageDraw.Draw(base)
        if a6 < 0:
            teclado(base, QWERTY, W / 2, 560, 130, {"T": AMARELO, "H": AMARELO})
            if tl > 3:
                p, q = posicao(QWERTY, "T", W / 2, 560, 130), posicao(QWERTY, "H", W / 2, 560, 130)
                d.line((p[0], p[1], q[0], q[1]), fill=VERM, width=8)
                placa(base, "PARES COMUNS: SEPARADOS", W / 2, 120, 50)
        else:
            teclado(base, QWERTY, W / 2, 560, 130, {"E": VERM, "R": VERM})
            placa(base, "E + R: LADO A LADO", W / 2, 120, 50, VERM)
            if a6 > 2.5:
                C.texto_c(base, "?", W / 2 + 420, 200, 150, VERM)
        return base

    def c_telegrafo(self, t, tl):
        a8 = self.lt(8, t)
        base = Image.new("RGBA", (W, H), (30, 34, 44, 255))
        ano(base, "ANOS 1870")
        telegrafo(base, W / 2, 900, t)
        placa(base, "OPERADORES DE TELÉGRAFO", W / 2 - 300, 70, 48)
        if a8 > 0.5:
            placa(base, "AJUSTADO DURANTE ANOS", W / 2, 260, 56, AMARELO)
        return base

    def c_remington(self, t, tl):
        a10 = self.lt(10, t)
        base = Image.new("RGBA", (W, H), FUNDO + (255,))
        if a10 < 0:
            ano(base, "1873" if self.lt(9, t) < 5 else "1874")
            placa(base, "REMINGTON", 400, 70, 60)
            maquina(base, W / 2, 980, 1.3)
        else:
            placa(base, "CURSO DE DATILOGRAFIA", W / 2, 60, 52)
            for i in range(2):
                for j in range(4):
                    maquina(base, 300 + j * 440, 520 + i * 330, 0.45)
        return base

    def c_padrao(self, t, tl):
        base = Image.new("RGBA", (W, H), (200, 225, 245, 255))
        d = ImageDraw.Draw(base)
        ano(base, "1893")
        d.rectangle((0, 860, W, H), fill=(120, 150, 110))
        k = C.ease_out(C.clamp((tl - 1.0) / 2.5))
        xs = [300, 700, 1220, 1620]
        for i, x in enumerate(xs):
            xx = x + (W / 2 - x) * k
            fabrica(base, xx, 860, 1.0 - 0.2 * k, [(150, 110, 90), (120, 120, 150), (160, 140, 90), (120, 150, 130)][i])
        if k >= 1:
            fabrica(base, W / 2, 860, 1.6)
            placa(base, "QWERTY VIRA PADRÃO", W / 2, 250, 60)
        return base

    def c_dvorak(self, t, tl):
        base = Image.new("RGBA", (W, H), FUNDO + (255,))
        ano(base, "ANOS 30")
        placa(base, "TECLADO DVORAK", 400, 70, 52)
        teclado(base, DVORAK, W / 2, 560, 120, {c: (190, 230, 200) for c in "AOEUI"})
        if tl > 4:
            placa(base, "TODO MUNDO JÁ SABIA O QWERTY", W / 2, 860, 46, VERM)
        return base

    def c_hoje(self, t, tl):
        a13 = self.lt(13, t)
        base = Image.new("RGBA", (W, H), (30, 32, 40, 255))
        d = ImageDraw.Draw(base)
        d.rounded_rectangle((180, 200, W - 180, 920), 50, fill=(215, 218, 226))
        dest = {"Ç": AMARELO} if a13 > 4.5 else {}
        teclado(base, ABNT2, W / 2, 560, 120, dest)
        if a13 > 4.5:
            placa(base, "NO BRASIL: + Ç", W / 2, 80, 60)
        return base

    def c_final(self, t, tl):
        base = Image.new("RGBA", (W, H), (30, 32, 40, 255))
        n = int(tl / 0.4) % 7
        teclado(base, QWERTY, W / 2, 540, 140, {ch: AMARELO for ch in "QWERTY"[:n]})
        return base

    def cta(self, base, tl, texto):
        lay = Image.new("RGBA", (W, H), (0, 0, 0, int(170 * C.clamp(tl / 0.4))))
        base.alpha_composite(lay)
        C.texto_c(base, "Que coisa do dia a dia", W / 2, 470, 80, C.BRANCO, alpha=C.clamp(tl / 0.4))
        C.texto_c(base, "você quer ver explicada?", W / 2, 580, 90, AMARELO, alpha=C.clamp(tl / 0.4))
        C.texto_c(base, "Conta nos comentários", W / 2, 700, 50, C.BRANCO, extra=False,
                  alpha=C.clamp((tl - 0.3) / 0.4))


HOLD = {"gancho": 0.4, "titulo": 2.6, "sholes": 0.5, "hastes": 0.5, "separar": 0.5, "telegrafo": 0.5,
        "remington": 0.5, "padrao": 0.5, "dvorak": 0.5, "hoje": 0.5, "final": 0.8}
NOME = "curiosidade_teclado"
EXIBE = [("mil oitocentos e setenta e três", "1873"), ("mil oitocentos e noventa e três", "1893"),
         ("mil oitocentos e sessenta", "1860"), ("cento e cinquenta", "150")]


def main():
    J.main_generico(sys.modules[__name__])


if __name__ == "__main__":
    main()
