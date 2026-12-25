"""Vídeo: o que é o El Niño (corte do Pacífico, ventos, água quente, chuva e o efeito no Brasil).

python elnino.py <pasta> <saida.mp4> [inicio] [fim]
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
import brs as B  # noqa: E402

W, H = C.W, C.H
AMARELO = T.AMARELO
QUENTE = (230, 90, 60)
FRIO = (60, 120, 200)
MAR = (40, 90, 150)
TERRA = (150, 120, 80)
placa, ano, seta = S.placa, S.ano, J.seta

SUP = 520          # linha da superfície do mar no corte
FUNDO_MAR = 960
X_ASIA, X_AMS = 260, 1660


def nuvem(d, cx, cy, s=1.0, cor=(245, 245, 250)):
    for dx, dy, r in ((0, 0, 70), (75, -30, 85), (150, 0, 70), (75, 25, 75)):
        d.ellipse((cx + (dx - r) * s, cy + (dy - r) * s, cx + (dx + r) * s, cy + (dy + r) * s), fill=cor)


def chuva(d, cx, cy, t, s=1.0):
    for k in range(12):
        x = cx + (k * 23) % 170 * s
        y = cy + ((t * 500 + k * 37) % 160)
        d.line((x, y, x - 8, y + 28), fill=(170, 200, 240), width=4)


def oceano(base, t, quente=0.0, vento=1.0, frio=1.0, nuvem_x=None, rot_vento=True):
    """Corte do Pacífico: Ásia à esquerda, América do Sul à direita.
    quente: 0 = água quente empilhada na Ásia, 1 = espalhada até a América do Sul."""
    d = ImageDraw.Draw(base)
    d.rectangle((0, SUP, W, FUNDO_MAR), fill=MAR)
    d.rectangle((0, FUNDO_MAR, W, H), fill=(90, 75, 60))
    # continentes
    d.polygon([(0, SUP - 120), (X_ASIA - 40, SUP - 110), (X_ASIA + 30, SUP), (X_ASIA + 60, H), (0, H)], fill=TERRA)
    d.polygon([(W, SUP - 260), (X_AMS + 120, SUP - 270), (X_AMS + 60, SUP - 120), (X_AMS, SUP), (X_AMS - 40, H), (W, H)],
              fill=TERRA)
    d.polygon([(X_AMS + 120, SUP - 270), (X_AMS + 170, SUP - 360), (X_AMS + 230, SUP - 270)], fill=(120, 100, 70))
    C.texto_c(base, "ÁSIA", 130, SUP - 180, 46, C.BRANCO)
    C.texto_c(base, "AMÉRICA", X_AMS + 140, SUP - 430, 38, C.BRANCO)
    C.texto_c(base, "DO SUL", X_AMS + 140, SUP - 385, 38, C.BRANCO)
    # lâmina de água quente: grossa perto da Ásia, fina do outro lado; com El Niño ela se espalha
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dl = ImageDraw.Draw(lay)
    x_fim = X_ASIA + 30 + (X_AMS - X_ASIA - 30) * (0.55 + 0.45 * quente)
    esp_a = 200 - 110 * quente
    esp_b = 30 + 70 * quente
    pts = [(X_ASIA + 30, SUP), (x_fim, SUP), (x_fim, SUP + esp_b)]
    for k in range(21):
        f = k / 20
        x = x_fim - (x_fim - X_ASIA - 30) * f
        pts.append((x, SUP + esp_b + (esp_a - esp_b) * f ** 1.4))
    dl.polygon(pts, fill=QUENTE + (230,))
    base.alpha_composite(lay)
    # água fria subindo perto do Peru
    if frio > 0.05:
        for k in range(3):
            x = X_AMS - 70 - k * 70
            f = ((t * 0.6 + k * 0.33) % 1)
            y0 = FUNDO_MAR - 40 - f * (FUNDO_MAR - SUP - 100)
            seta(d, x, y0 + 90, x, y0, FRIO, 8)
        dl2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(dl2).ellipse((X_AMS - 300, SUP - 20, X_AMS + 20, SUP + 120), fill=FRIO + (int(200 * frio),))
        base.alpha_composite(dl2)
    # ventos alísios (soprando para a Ásia)
    if vento > 0.05:
        for k in range(3):
            y = 230 + k * 70
            ln = 260 * vento
            x0 = X_AMS - 200 - ((t * 220 * vento + k * 300) % 900)
            seta(d, x0, y, x0 - ln, y, (250, 250, 250), int(6 + 6 * vento))
        if rot_vento:
            C.texto_c(base, "VENTOS", 960, 185, 46, C.BRANCO)
    # nuvem e chuva onde o mar está mais quente
    nx = nuvem_x if nuvem_x is not None else (X_ASIA + 200 + (x_fim - X_ASIA - 400) * quente)
    nuvem(d, nx - 75, 300, 1.2, (225, 228, 238))
    chuva(d, nx - 80, 360, t, 1.0)


def mapa_regioes(base, k):
    if B.ESTADOS is None:
        B.ESTADOS = B._carrega_estados()
    cam = B.Cam(*B.CAM_BR)
    norte = {"AC", "AM", "RR", "RO", "PA", "AP", "TO"}
    nordeste = {"MA", "PI", "CE", "RN", "PB", "PE", "AL", "SE", "BA"}
    sul = {"PR", "SC", "RS"}
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for sig, polys in B.ESTADOS.items():
        if sig in norte or sig in nordeste:
            cor = (235, 150, 60, int(200 * k))
        elif sig in sul:
            cor = (70, 130, 230, int(220 * k))
        else:
            continue
        for p in polys:
            pts = [cam.tela(q) for q in p[::2]]
            if len(pts) > 2:
                d.polygon(pts, fill=cor)
    base.alpha_composite(lay)
    return cam


class Video(J.Video):
    def c_gancho(self, t, tl):
        base = J.ceu((120, 180, 235), (210, 235, 255))
        d = ImageDraw.Draw(base)
        d.rectangle((0, 620, W, H), fill=MAR)
        for k in range(8):
            y = 650 + k * 50
            d.line([(x, y + 8 * math.sin(x / 60 + t * 2 + k)) for x in range(0, W + 40, 40)], fill=(70, 120, 180), width=4)
        bx = 760 + 30 * math.sin(t * 0.8)
        d.polygon([(bx - 200, 600), (bx + 200, 600), (bx + 150, 670), (bx - 150, 670)], fill=(150, 90, 50))
        d.line((bx, 600, bx, 380), fill=(90, 60, 40), width=10)
        d.polygon([(bx + 6, 390), (bx + 180, 560), (bx + 6, 560)], fill=(245, 240, 225))
        sumir = C.clamp((tl - 3) / 3)
        for k in range(6):
            x = 300 + k * 260
            y = 820 + 30 * math.sin(t * 3 + k)
            a = int(255 * (1 - sumir))
            if a > 10:
                lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                dl = ImageDraw.Draw(lay)
                dl.ellipse((x - 50, y - 22, x + 30, y + 22), fill=(250, 200, 80, a))
                dl.polygon([(x + 25, y), (x + 60, y - 25), (x + 60, y + 25)], fill=(250, 200, 80, a))
                base.alpha_composite(lay)
        ano(base, "PERU, NATAL")
        if tl > 3:
            # termômetro subindo
            nivel = C.clamp((tl - 3) / 2)
            d.rounded_rectangle((1640, 280, 1720, 680), 40, fill=(250, 250, 250), outline=(60, 60, 70), width=6)
            d.ellipse((1610, 640, 1750, 780), fill=QUENTE, outline=(60, 60, 70), width=6)
            d.rounded_rectangle((1660, 660 - 340 * (0.3 + 0.7 * nivel), 1700, 680), 20, fill=QUENTE)
            C.texto_c(base, "mar mais quente", 1380, 420, 52, QUENTE, stroke=8, stroke_cor=(255, 255, 255))
        if tl > 7:
            C.texto_c(base, "EL NIÑO", W / 2, 180, 150, AMARELO, stroke=12, stroke_cor=(30, 30, 40))
        return base

    def c_titulo(self, t, tl):
        base = Image.new("RGBA", (W, H), C.PRETO + (255,))
        k = max(0.05, C.back_out(tl / 0.6))
        C.texto_c(base, "O que é o", W / 2, 330, int(90 * k), C.BRANCO)
        C.texto_c(base, "EL NIÑO?", W / 2, 480, int(170 * k), AMARELO)
        return base

    def c_normal(self, t, tl):
        base = J.ceu((110, 170, 230), (200, 225, 250))
        oceano(base, t, quente=0.0, vento=1.0, frio=1.0, nuvem_x=430)
        if tl > 5:
            C.texto_c(base, "água fria sobe", X_AMS - 200, FUNDO_MAR - 330, 44, C.BRANCO, stroke=6, stroke_cor=FRIO)
        if tl > 2.5:
            C.texto_c(base, "água quente", 520, SUP + 80, 44, C.BRANCO, stroke=6, stroke_cor=QUENTE)
        placa(base, "ANO NORMAL", W / 2, 60, 52)
        return base

    def c_fraco(self, t, tl):
        base = J.ceu((110, 170, 230), (200, 225, 250))
        k = C.clamp(tl / 4)
        oceano(base, t, quente=k, vento=1 - 0.8 * k, frio=1 - 0.85 * k, nuvem_x=430 + 900 * k)
        if tl > 6:
            C.texto_c(base, "+2 °C", X_AMS - 300, SUP + 70, 90, AMARELO, stroke=10, stroke_cor=(120, 30, 20))
        placa(base, "EL NIÑO: O VENTO ENFRAQUECE", W / 2, 60, 52)
        return base

    def c_nuvens(self, t, tl):
        base = J.ceu((110, 170, 230), (200, 225, 250))
        oceano(base, t, quente=1.0, vento=0.2, frio=0.15, nuvem_x=1330, rot_vento=False)
        if tl > 5:
            d = ImageDraw.Draw(base)
            for k in range(4):
                r = ((tl - 5) * 260 + k * 180) % 900
                a = int(255 * max(0, 1 - r / 900))
                lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                ImageDraw.Draw(lay).ellipse((1330 - r, 300 - r * 0.5, 1330 + r, 300 + r * 0.5),
                                            outline=(255, 255, 255, a), width=6)
                base.alpha_composite(lay)
            del d
            C.texto_c(base, "o mundo inteiro sente", 760, 455, 60, AMARELO, stroke=8, stroke_cor=(30, 30, 40))
        placa(base, "A CHUVA MUDA DE LUGAR", W / 2, 60, 52)
        return base

    def c_brasil(self, t, tl):
        base = B.base_mapa(*B.CAM_BR).convert("RGBA")
        k = C.clamp(tl / 1.2)
        cam = mapa_regioes(base, k)
        d = ImageDraw.Draw(base)
        if tl > 1.5:
            sx, sy = cam.tela((-48, -28))
            nuvem(d, sx - 120, sy - 120, 0.8, (220, 225, 235))
            chuva(d, sx - 120, sy - 70, t, 0.8)
            C.texto_c(base, "MAIS CHUVA", sx + 330, sy + 30, 54, (40, 90, 200), stroke=8, stroke_cor=(255, 255, 255))
        if tl > 3.5:
            nx, ny = cam.tela((-52, -3))
            d.ellipse((nx - 70, ny - 70, nx + 70, ny + 70), fill=(255, 200, 40))
            for j in range(10):
                a = j * math.pi / 5 + t
                d.line((nx + 90 * math.cos(a), ny + 90 * math.sin(a), nx + 120 * math.cos(a), ny + 120 * math.sin(a)),
                       fill=(255, 200, 40), width=8)
            ex, ey = cam.tela((-40, -7))
            C.texto_c(base, "MENOS CHUVA", ex + 300, ey - 120, 54, (210, 110, 30), stroke=8, stroke_cor=(255, 255, 255))
        if tl > 6:
            placa(base, "CALOR ACIMA DA MÉDIA EM QUASE TODO O PAÍS", W / 2, 140, 44, C.BRANCO)
        placa(base, "PREVISÃO INPE / INMET PARA O VERÃO", W / 2, 60, 48)
        return base

    def c_forte(self, t, tl):
        base = J.ceu((70, 40, 40), (150, 70, 50))
        d = ImageDraw.Draw(base)
        cx, cy, r = W / 2, 760, 420
        cores = [(90, 180, 90), (230, 200, 60), (240, 140, 50), (220, 60, 50)]
        nomes = ["fraco", "moderado", "forte", "muito forte"]
        for i, cor in enumerate(cores):
            a0, a1 = 180 + i * 45, 180 + (i + 1) * 45
            d.pieslice((cx - r, cy - r, cx + r, cy + r), a0, a1, fill=cor)
            am = math.radians((a0 + a1) / 2)
            C.texto_c(base, nomes[i], cx + (r + 90) * math.cos(am), cy + (r + 50) * math.sin(am), 40, C.BRANCO)
        d.pieslice((cx - r + 120, cy - r + 120, cx + r - 120, cy + r - 120), 180, 360, fill=(110, 55, 45))
        ang = math.radians(180 + 168 * C.back_out(C.clamp(tl / 1.5)))
        d.line((cx, cy, cx + (r - 40) * math.cos(ang), cy + (r - 40) * math.sin(ang)), fill=C.BRANCO, width=14)
        d.ellipse((cx - 30, cy - 30, cx + 30, cy + 30), fill=C.BRANCO)
        if tl > 3:
            placa(base, "PICO: FIM DE DEZEMBRO E JANEIRO", W / 2, 60, 50)
        if tl > 7:
            C.texto_c(base, "pode ser o mais forte desde 1950", W / 2, 840, 58, AMARELO, stroke=8, stroke_cor=(40, 20, 20))
        return base

    def c_lanina(self, t, tl):
        base = J.ceu((110, 170, 230), (200, 225, 250))
        oceano(base, t, quente=0.0, vento=1.4, frio=1.0, nuvem_x=380)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(lay).rectangle((X_ASIA + 400, SUP, X_AMS, SUP + 160), fill=FRIO + (110,))
        base.alpha_composite(lay)
        placa(base, "O CONTRÁRIO: LA NIÑA", W / 2, 60, 52)
        C.texto_c(base, "Pacífico mais frio", 1150, SUP + 80, 46, C.BRANCO, stroke=6, stroke_cor=FRIO)
        return base

    def c_final(self, t, tl):
        base = J.ceu((255, 170, 90), (255, 225, 170))
        d = ImageDraw.Draw(base)
        d.ellipse((W / 2 - 150, 220, W / 2 + 150, 520), fill=(255, 220, 80))
        d.rectangle((0, 640, W, H), fill=(70, 140, 200))
        d.rectangle((0, 820, W, H), fill=(240, 210, 150))
        for k in range(6):
            y = 670 + k * 25
            d.line([(x, y + 6 * math.sin(x / 50 + t * 2 + k)) for x in range(0, W + 40, 40)], fill=(110, 170, 220),
                   width=3)
        return base

    def cta(self, base, tl, texto):
        lay = Image.new("RGBA", (W, H), (0, 0, 0, int(170 * C.clamp(tl / 0.4))))
        base.alpha_composite(lay)
        C.texto_c(base, "Que fenômeno do clima", W / 2, 470, 80, C.BRANCO, alpha=C.clamp(tl / 0.4))
        C.texto_c(base, "você quer ver explicado?", W / 2, 580, 90, AMARELO, alpha=C.clamp(tl / 0.4))
        C.texto_c(base, "Conta nos comentários e se inscreve", W / 2, 700, 50, C.BRANCO, extra=False,
                  alpha=C.clamp((tl - 0.3) / 0.4))


HOLD = {"gancho": 0.4, "titulo": 2.6, "normal": 0.5, "fraco": 0.5, "nuvens": 0.5, "brasil": 0.5, "forte": 0.5,
        "lanina": 0.5, "final": 0.8}
NOME = "curiosidade_elnino"
EXIBE = [("mil novecentos e cinquenta", "1950"), ("dois graus", "2 °C")]


def main():
    J.main_generico(sys.modules[__name__])


if __name__ == "__main__":
    main()
