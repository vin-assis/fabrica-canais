"""Animação de um episódio do Cresci, Ferrou! a partir do áudio aprovado (mp3 + json do fabrica.vozes).

python cresci_ep.py <pasta_assets> <saida.mp4> [inicio_s] [fim_s]
"""
import json
import math
import re
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
from rosto import rosto  # noqa: E402

W, H, FPS, SR = 1920, 1080, 30, 24000
CREME, MOSTARDA, AZUL, OLIVA = (255, 246, 229), (242, 178, 51), (61, 111, 168), (107, 122, 63)
PRETO, VERMELHO, VERDE, BRANCO = (27, 27, 27), (226, 76, 60), (60, 160, 90), (255, 255, 255)
FONTE = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
FONTE_X = "/usr/share/fonts/truetype/google-fonts/Poppins-ExtraBold.ttf"
if not Path(FONTE_X).exists():
    FONTE_X = FONTE


@lru_cache(None)
def fonte(tam, extra=False):
    return ImageFont.truetype(FONTE_X if extra else FONTE, tam)


# ---------- curvas ----------
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def back_out(x, s=1.7):
    x = clamp(x)
    x -= 1
    return x * x * ((s + 1) * x + s) + 1


# ---------- assets ----------
A = None


def carrega(pasta):
    global A
    p = Path(pasta)
    A = {}
    for f in p.glob("*.png"):
        im = Image.open(f).convert("RGBA")
        if f.stem in ("ape_leo", "corredor_predio", "refeitorio"):
            im = im.convert("RGB").resize((W, H), Image.LANCZOS)
        A[f.stem.replace("_rgba", "")] = im
    return A


@lru_cache(None)
def escalado(nome, altura):
    im = A[nome]
    s = altura / im.size[1]
    return im.resize((max(1, int(im.size[0] * s)), int(altura)), Image.LANCZOS), s


@lru_cache(4096)
def personagem(nome, altura, abertura_q, pisca, espelho=False):
    im, s = escalado(nome, altura)
    if nome in ("leo_rig", "tati_rig", "tati_explica"):
        chave = {"leo_rig": "leo", "tati_rig": "tati", "tati_explica": "tati_explica"}[nome]
        im = rosto(im, chave, abertura_q / 5, pisca, s)
    if espelho:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    return im


def cola(base, im, cx, by, escala=1.0, alpha=1.0, rot=0):
    """cx: centro x; by: base y (pés)."""
    if escala <= 0.01 or alpha <= 0.01:
        return
    if escala != 1.0:
        im = im.resize((max(1, int(im.size[0] * escala)), max(1, int(im.size[1] * escala))), Image.BILINEAR)
    if rot:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 1:
        a = im.getchannel("A").point(lambda v: int(v * alpha))
        im = im.copy()
        im.putalpha(a)
    base.alpha_composite(im, (int(cx - im.size[0] / 2), int(by - im.size[1])))


def cola_centro(base, im, cx, cy, escala=1.0, alpha=1.0, rot=0):
    h = im.size[1] * escala
    cola(base, im, cx, cy + h / 2, escala, alpha, rot)


def prop(nome, alt):
    return escalado(nome, alt)[0]


# ---------- áudio ----------
def le_audio(mp3):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(mp3), "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768


HOLD = {0: 1.0, 2: 2.4, 3: 2.6, 4: 2.2, 6: 3.4, 8: 2.2, 10: 3.2, 12: 3.4, 14: 2.4, 21: 0.0, 26: 0.6, 31: 0.6,
        38: 2.4, 39: 1.6, 47: 1.4, 57: 2.6, 60: 2.6, 62: 3.2, 63: 3.6}
GAP = 0.28


def linha_do_tempo(falas, rel, voz, ouvidas=None):
    segs, t = [], 0.6
    pcm_out = []
    for i, (pers, texto) in enumerate(falas):
        r = rel[i]
        if pers in ("LEO", "TATI"):
            a = int(r["inicio"] * SR)
            b = a + int(r["dur"] * SR)
            trecho = voz[a:b]
            seg = {"i": i, "p": pers, "texto": texto, "t0": t, "t1": t + r["dur"], "audio": trecho}
            if ouvidas is not None:
                ini, fim = r["inicio"], r["inicio"] + r["dur"]
                minhas = [dict(o, a=o["a"] - ini, b=o["b"] - ini) for o in ouvidas if ini <= (o["a"] + o["b"]) / 2 < fim]
                seg["leg"] = blocos_legenda(exibe(tempos_palavras(texto, minhas)))
            segs.append(seg)
            t += r["dur"] + GAP
        else:
            d = HOLD.get(i, 1.5)
            segs.append({"i": i, "p": pers, "texto": texto, "t0": t, "t1": t + d})
            t += d
    return segs, t + 0.8


def envelope(trecho):
    n = int(len(trecho) / SR * FPS) + 1
    env = np.zeros(n)
    hop = SR // FPS
    for k in range(n):
        x = trecho[k * hop:(k + 1) * hop]
        env[k] = float(np.sqrt((x ** 2).mean())) if len(x) else 0
    if env.max() > 0:
        env = env / np.percentile(env[env > 0], 90)
    return np.clip(env, 0, 1)


# ---------- legenda ----------
EXIBE = [
    ("quatrocentos e quarenta e dois vírgula quatro por cento", "442,4%"),
    ("quatrocentos e quarenta e dois por cento", "442%"),
    ("Quatrocentos por cento", "400%"),
    ("quinze por cento", "15%"),
    ("seiscentos e oitenta", "R$ 680"),
    ("setecentos e oitenta", "R$ 780"),
    ("No outro, novecentos", "No outro, R$ 900"),
    ("mil trezentos e sessenta", "R$ 1.360"),
    ("mil e quinhentos reais", "R$ 1.500"),
    ("dois mil e vinte e quatro", "2024"),
    ("cem por cento", "100%"),
    ("cinquenta por cento", "50%"),
    ("cento e vinte", "R$ 120"),
    ("consumidor ponto gov ponto br", "consumidor.gov.br"),
    ("Oitocentos?", "R$ 800?"),
]


def _toks(palavra):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from fabrica.vozes import _norm
    return _norm(palavra)


def tempos_palavras(texto, ouvidas):
    """Casa as palavras do roteiro com as palavras ouvidas (com tempo). Devolve [(palavra, a, b)]."""
    import difflib
    ws = texto.split()
    st, sidx = [], []
    for k, w in enumerate(ws):
        for tk in _toks(w):
            st.append(tk)
            sidx.append(k)
    ot, otime = [], []
    for o in ouvidas:
        for tk in _toks(o["w"]):
            ot.append(tk)
            otime.append((o["a"], o["b"]))
    ini = [None] * len(ws)
    fim = [None] * len(ws)
    for bl in difflib.SequenceMatcher(None, st, ot, autojunk=False).get_matching_blocks():
        for j in range(bl.size):
            k = sidx[bl.a + j]
            a, b = otime[bl.b + j]
            ini[k] = a if ini[k] is None else min(ini[k], a)
            fim[k] = b if fim[k] is None else max(fim[k], b)
    # palavras sem par: interpola entre vizinhas
    t0 = ouvidas[0]["a"] if ouvidas else 0.0
    t1 = ouvidas[-1]["b"] if ouvidas else 1.0
    k = 0
    while k < len(ws):
        if ini[k] is not None:
            k += 1
            continue
        j = k
        while j < len(ws) and ini[j] is None:
            j += 1
        a = fim[k - 1] if k > 0 else t0
        b = ini[j] if j < len(ws) else t1
        passo = (b - a) / (j - k)
        for m in range(k, j):
            ini[m], fim[m] = a + passo * (m - k), a + passo * (m - k + 1)
        k = j
    return list(zip(ws, ini, fim))


def _limpa(w):
    return re.sub(r"[^\wÀ-ú]", "", w.lower())


def exibe(trios):
    """Troca números falados pela forma escrita (442,4% em vez de quatrocentos e...), juntando os tempos."""
    out, k = [], 0
    pares = [(a.split(), b) for a, b in EXIBE]
    while k < len(trios):
        achou = False
        for fala, mostra in pares:
            n = len(fala)
            if [_limpa(w) for w, _, _ in trios[k:k + n]] == [_limpa(w) for w in fala]:
                ult = trios[k + n - 1][0]
                pont = re.findall(r"[.,!?;:]+$", ult)
                mostra = mostra.rstrip(".,!?") + (pont[0] if pont else "")
                out.append((mostra, trios[k][1], trios[k + n - 1][2]))
                k += n
                achou = True
                break
        if not achou:
            out.append(trios[k])
            k += 1
    return out


def blocos_legenda(trios, maxc=42):
    blocos, cur = [], []
    for item in trios:
        if cur and (len(" ".join(x[0] for x in cur + [item])) > maxc or re.search(r"[.!?]$", cur[-1][0])):
            blocos.append(cur)
            cur = []
        cur.append(item)
    if cur:
        blocos.append(cur)
    return blocos


def desenha_legenda(base, seg, tl):
    bloco = None
    for b in seg.get("leg", []):
        if b[0][1] - 0.08 <= tl:
            bloco = b
    if not bloco or tl > bloco[-1][2] + 0.5:
        return
    f = fonte(50)
    d = ImageDraw.Draw(base)
    frase = " ".join(p for p, _, _ in bloco)
    esp = 16
    larg = d.textlength(frase, font=f) + esp * (len(bloco) - 1)
    x = W / 2 - larg / 2
    y = H - 118
    cor_nome = MOSTARDA if seg["p"] == "LEO" else (120, 170, 225)
    for k, (p, a, b) in enumerate(bloco):
        prox = bloco[k + 1][1] if k + 1 < len(bloco) else b + 0.15
        cor = cor_nome if a - 0.04 <= tl < max(b, prox) - 0.02 else BRANCO
        d.text((x, y), p, font=f, fill=cor, stroke_width=6, stroke_fill=PRETO)
        x += d.textlength(p + " ", font=f) + esp


# ---------- elementos gráficos ----------
def painel(base, box, cor=BRANCO, raio=36, sombra=True, borda=PRETO):
    x0, y0, x1, y1 = box
    if sombra:
        sh = Image.new("RGBA", base.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((x0 + 10, y0 + 14, x1 + 10, y1 + 14), raio, fill=(0, 0, 0, 70))
        base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    ImageDraw.Draw(base).rounded_rectangle(box, raio, fill=cor, outline=borda, width=6)


def texto_c(base, txt, cx, cy, tam, cor=PRETO, extra=True, stroke=0, stroke_cor=PRETO, alpha=1.0):
    f = fonte(tam, extra)
    lay = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    linhas = txt.split("\n")
    alt = tam * 1.18
    y = cy - alt * len(linhas) / 2
    for ln in linhas:
        lw = d.textlength(ln, font=f)
        d.text((cx - lw / 2, y), ln, font=f, fill=cor + (255,), stroke_width=stroke, stroke_fill=stroke_cor)
        y += alt
    if alpha < 1:
        lay.putalpha(lay.getchannel("A").point(lambda v: int(v * alpha)))
    base.alpha_composite(lay)


def etiqueta(base, txt, x, y, cor=MOSTARDA, tam=40):
    f = fonte(tam, True)
    d = ImageDraw.Draw(base)
    lw = d.textlength(txt, font=f)
    d.rounded_rectangle((x, y, x + lw + 48, y + tam * 1.55), 18, fill=cor, outline=PRETO, width=5)
    d.text((x + 24, y + tam * 0.18), txt, font=f, fill=PRETO)


def fundo_creme(base, t):
    d = ImageDraw.Draw(base)
    d.rectangle((0, 0, W, H), fill=CREME)
    off = (t * 30) % 80
    for k in range(-2, 30):
        x = k * 80 - off
        d.line((x, 0, x - 400, H), fill=(248, 236, 212), width=18)


def celular_ui(base, cx, cy, linhas, esc=1.0, alpha=1.0):
    """Celular grande com uma tela de banco simples. linhas: [(texto, tamanho, cor)]."""
    cel = prop("prop_celular", 760)
    lay = Image.new("RGBA", base.size, (0, 0, 0, 0))
    cola_centro(lay, cel, cx, cy)
    d = ImageDraw.Draw(lay)
    y = cy - 230
    for txt, tam, cor in linhas:
        f = fonte(tam, True)
        lw = d.textlength(txt, font=f)
        while lw > cel.size[0] - 70 and tam > 16:
            tam -= 2
            f = fonte(tam, True)
            lw = d.textlength(txt, font=f)
        d.text((cx - lw / 2, y), txt, font=f, fill=cor)
        y += tam * 1.5
    if esc != 1.0 or alpha < 1:
        lay2 = Image.new("RGBA", base.size, (0, 0, 0, 0))
        box = lay.getbbox()
        if box:
            crop = lay.crop(box)
            cola_centro(lay2, crop, (box[0] + box[2]) / 2, (box[1] + box[3]) / 2, esc, alpha)
        lay = lay2
    base.alpha_composite(lay)


def reais(v):
    return "R$ " + f"{v:,.0f}".replace(",", ".")


# ---------- planos ----------
def ator(base, nome, cx, by, alt, fala_env, t, pisca_fase=0.0, espelho=False, dx=0.0):
    abertura = 0.0
    bob = 0.0
    if fala_env is not None:
        abertura = fala_env
        bob = 10 * fala_env
    resp = 1 + 0.006 * math.sin(t * 2.2 + pisca_fase)
    pisca = ((t + pisca_fase) % 4.1) < 0.13
    q = int(round(clamp(abertura) * 5))
    im = personagem(nome, int(alt * resp), q, pisca, espelho)
    cola(base, im, cx + dx, by - bob)


class Cena:
    def __init__(self, segs):
        self.segs = segs
        self.por_i = {s["i"]: s for s in segs}

    def env_em(self, t, pers):
        for s in self.segs:
            if s["p"] == pers and s["t0"] <= t < s["t1"]:
                if "env" not in s:
                    s["env"] = envelope(s["audio"])
                k = int((t - s["t0"]) * FPS)
                e = s["env"]
                return float(e[min(k, len(e) - 1)]) if len(e) else 0.0
        return None

    def seg_em(self, t):
        cur = self.segs[0]
        for s in self.segs:
            if s["t0"] <= t:
                cur = s
        return cur

    def t_de(self, i):
        return self.por_i[i]["t0"]

    def frame(self, t):
        base = Image.new("RGBA", (W, H), CREME + (255,))
        seg = self.seg_em(t)
        i = seg["i"]
        tl = t - seg["t0"]
        el = self.env_em(t, "LEO")
        et = self.env_em(t, "TATI")
        if i <= 1:
            self.gancho(base, t, el)
        elif i == 2:
            self.cartela(base, seg["texto"], tl)
        elif i == 3:
            self.vinheta(base, tl)
        elif i <= 13:
            self.flashback(base, t, i, el)
        elif i <= 37 or i == 38:
            self.corredor(base, t, i, el, et)
        elif i <= 46:
            self.mitos(base, t, i, el, et)
        elif i <= 56:
            self.passos(base, t, i, el, et)
        elif i <= 61:
            self.fecho(base, t, i, el, et)
        else:
            self.final(base, t, i, tl)
        if seg["p"] in ("LEO", "TATI"):
            desenha_legenda(base, seg, tl)
        return base.convert("RGB")

    # 0-1
    def gancho(self, base, t, el):
        base.paste(A["ape_leo"], (0, 0))
        ator(base, "leo_rig", 620, 1060, 900, el, t)
        t0 = self.t_de(1)
        k = ease_out((t - t0) / 3.5)
        valor = 800 + (1140 - 800) * k
        tremor = 6 * math.sin(t * 40) * (1 if k < 1 else 0)
        celular_ui(base, 1350 + tremor, 520, [("Fatura de março", 40, (90, 90, 90)), (reais(valor), 92, VERMELHO),
                                              ("vence dia 10", 36, (90, 90, 90))], back_out((t - 0.3) / 0.6))

    def cartela(self, base, txt, tl):
        fundo_creme(base, tl)
        k = back_out(tl / 0.5)
        painel(base, (200, 290, W - 200, 790), BRANCO)
        txt = txt.replace(": ", ":\n")
        texto_c(base, txt, W / 2, 540, 74, PRETO, alpha=clamp(tl / 0.25))
        etiqueta(base, "EP. 1", 240 + (1 - k) * -300, 220)

    def vinheta(self, base, tl):
        d = ImageDraw.Draw(base)
        d.rectangle((0, 0, W, H), fill=MOSTARDA)
        r = ease_out(tl / 0.7) * 1400
        d.ellipse((W / 2 - r, H / 2 - r, W / 2 + r, H / 2 + r), fill=PRETO)
        k = back_out((tl - 0.3) / 0.6)
        if k > 0:
            lay = Image.new("RGBA", base.size, (0, 0, 0, 0))
            texto_c(lay, "Cresci,", W / 2, H / 2 - 90, 170, MOSTARDA)
            texto_c(lay, "Ferrou!", W / 2, H / 2 + 110, 190, BRANCO)
            cola_centro(base, lay.crop((0, 0, W, H)), W / 2, H / 2, max(0.01, k), rot=-4 * (1 - k))
        if tl > 1.4:
            texto_c(base, "a vida adulta sem manual", W / 2, H / 2 + 300, 46, (200, 200, 200), extra=False,
                    alpha=clamp((tl - 1.4) / 0.4))

    # 4-13
    def flashback(self, base, t, i, el):
        bg = A["ape_leo"]
        base.paste(bg, (0, 0))
        tint = Image.new("RGBA", (W, H), (255, 230, 170, 60))
        base.alpha_composite(tint)
        etiqueta(base, "3 MESES ANTES", 60, 50, BRANCO, 38)
        if i in (4, 5):
            t4 = self.t_de(4)
            nome = "leo_feliz" if i == 4 else "leo_rig"
            ator(base, nome, 600, 1060, 880, el if i == 5 else None, t)
            k = back_out((t - t4 - 0.3) / 0.6)
            cola_centro(base, prop("prop_envelope", 300), 1380, 560, k, rot=8 * math.sin(t * 2))
            k2 = back_out((t - t4 - 1.3) / 0.6)
            if k2 > 0:
                cola_centro(base, prop("prop_cartao", 330), 1380, 430 - 40 * k2, k2, rot=-10 + 4 * math.sin(t * 3))
            if i == 5:
                k3 = back_out((t - self.t_de(5) - 1.6) / 0.5)
                if k3 > 0:
                    etiqueta(base, "LIMITE: R$ 1.500", 1180, 700 + (1 - k3) * 60, MOSTARDA, 48)
        elif i in (6, 7):
            ator(base, "leo_rig", 450, 1060, 860, el, t)
            t6 = self.t_de(6)
            itens = [("prop_fone", 1050, 380), ("prop_jaqueta", 1450, 360), ("prop_rodizio", 1050, 760),
                     ("prop_controle", 1460, 760)]
            for k, (nome, x, y) in enumerate(itens):
                kk = back_out((t - t6 - 0.35 - k * 0.75) / 0.45)
                if kk > 0:
                    cola_centro(base, prop(nome, 300), x, y, kk, rot=(k % 2 * 2 - 1) * 6)
        elif i in (8, 9):
            ator(base, "leo_rig", 560, 1060, 880, el, t)
            k = back_out((t - self.t_de(8) - 0.2) / 0.6)
            celular_ui(base, 1350, 520, [("Fatura do cartão", 40, (90, 90, 90)), ("R$ 800,00", 96, PRETO),
                                         ("pagamento mínimo", 30, (120, 120, 120)), ("R$ 120,00", 34, (120, 120, 120))], k)
            if i == 9:
                kk = clamp((t - self.t_de(9) - 2.2) / 0.3)
                if kk > 0:
                    d = ImageDraw.Draw(base)
                    d.ellipse((1185, 690, 1515, 810), outline=VERMELHO, width=8)
        elif i in (10, 11):
            nome = "leo_feliz" if i == 10 else "leo_rig"
            ator(base, nome, 520, 1060, 880, el if i == 11 else None, t)
            t10 = self.t_de(10)
            # caixa do rotativo
            d = ImageDraw.Draw(base)
            bx, by = 1380, 860
            painel(base, (bx - 230, by - 200, bx + 230, by), (120, 80, 50), 20, borda=PRETO)
            texto_c(base, "ROTATIVO", bx, by - 100, 58, BRANCO)
            kt = clamp((t - t10 - 1.6) / 0.5)
            ang = 1 - ease_out(kt)
            d.polygon([(bx - 240, by - 200), (bx + 240, by - 200), (bx + 240 - 20 * ang, by - 200 - 300 * ang),
                       (bx - 240 + 20 * ang, by - 200 - 300 * ang)], fill=(150, 105, 70), outline=PRETO)
            kq = ease_out((t - t10 - 0.4) / 1.1)
            if kq < 1:
                y = 200 + 520 * kq
                etiqueta(base, "R$ 680", bx - 120, y, VERMELHO, 52)
            etiqueta(base, "PAGO: R$ 120", 1180, 160, VERDE, 44)
        else:
            ator(base, "leo_rig", 520, 1060, 880, el, t)
            t12 = self.t_de(12)
            valores = [("Mês 1", 800), ("Mês 2", 960), ("Mês 3", 1140)]
            for k, (m, v) in enumerate(valores):
                kk = back_out((t - t12 - 0.3 - k * 0.9) / 0.5)
                if kk > 0:
                    x = 1050 + k * 280
                    painel(base, (x - 120, 330 - 30 * k, x + 120, 620 - 30 * k), BRANCO, 24)
                    texto_c(base, m, x, 400 - 30 * k, 40, (100, 100, 100))
                    texto_c(base, reais(v), x, 520 - 30 * k, 50, VERMELHO if v > 1000 else PRETO)
            if i == 13:
                pass

    # 14-38
    def corredor(self, base, t, i, el, et):
        base.paste(A["corredor_predio"], (0, 0))
        t14 = self.t_de(14)
        grafico = i in (25, 26, 27, 28, 29, 30, 31, 32) or i in (20, 21)
        if i == 38:
            ator(base, "leo_rig", W / 2, 1060, 880, None, t)
            tl = t - self.t_de(38)
            for k, txt in enumerate(["15%?", "x 12?", "R$ ???", "÷ 2?"]):
                kk = back_out((tl - k * 0.45) / 0.4)
                if kk > 0:
                    a = k * 1.6 + t
                    texto_c(base, txt, W / 2 + 330 * math.cos(a), 330 + 120 * math.sin(a), 64, VERMELHO,
                            stroke=6, stroke_cor=BRANCO, alpha=clamp(kk))
            return
        if grafico:
            ator(base, "leo_rig", 1500, 1070, 640, el, t, 1.3)
            ator(base, "tati_explica" if i >= 25 else "tati_rig", 1780, 1070, 640, et, t, 0.7)
            painel(base, (70, 70, 1270, 900), BRANCO, 30)
            if i in (20, 21):
                k = back_out((t - self.t_de(20) - 3.0) / 0.6)
                texto_c(base, "rotativo do cartão", 670, 230, 54, (90, 90, 90))
                if k > 0:
                    texto_c(base, "442,4%", 670, 470, int(230 * max(0.05, k)), VERMELHO)
                    texto_c(base, "ao ano", 670, 650, 64, PRETO, alpha=clamp(k))
                    texto_c(base, "Fonte: Banco Central, junho de 2026", 670, 820, 34, (110, 110, 110), extra=False,
                            alpha=clamp(k))
            else:
                self.grafico(base, t, i)
            return
        # dois atores
        tati_x = 1300
        if t < t14 + 2.2:
            tati_x = 2200 - 900 * ease_out((t - t14 - 0.2) / 1.6)
        ator(base, "leo_rig", 620, 1060, 860, el, t, 1.3)
        ator(base, "tati_rig", tati_x, 1060, 840, et, t, 0.7)
        if i <= 16:
            cola(base, prop("prop_sacola", 260), tati_x + 210, 1000)
        if i == 37:
            tl = t - self.t_de(37)
            k1, k2 = back_out((tl - 2.2) / 0.5), back_out((tl - 4.0) / 0.5)
            if k1 > 0:
                etiqueta(base, "ROTATIVO", 900, 180, VERMELHO, 48)
            if k2 > 0:
                etiqueta(base, "DEPOIS DE 1 MÊS: PARCELAMENTO", 900, 280, MOSTARDA, 48)

    def grafico(self, base, t, i):
        d = ImageDraw.Draw(base)
        x0, y0, x1, y1 = 180, 200, 1180, 790
        d.line((x0, y1, x1, y1), fill=PRETO, width=6)
        teto = 1360
        vmax = 1500
        meses = [("hoje", 680), ("mês 1", 783), ("mês 2", 901), ("mês 3", 1038), ("mês 4", 1195), ("mês 5", 1360)]
        t25 = self.t_de(25)
        fase_teto = i >= 30
        n_vis = 1
        if i >= 26:
            t27 = self.t_de(27)
            n_vis = 1 + int(clamp((t - t27 - 0.5) / 7.5) * 3 + (1 if t > t27 + 0.5 else 0))
            n_vis = min(4, max(1, n_vis))
        if fase_teto:
            n_vis = 4 + int(clamp((t - self.t_de(31) - 0.2) / 1.6) * 2 + 0.999)
            n_vis = min(6, n_vis)
        bw = 120
        for k, (m, v) in enumerate(meses[:n_vis]):
            tk = t25 + 0.6 if k == 0 else (self.t_de(27) + 0.5 + (k - 1) * 2.6 if k <= 3 else self.t_de(31) + (k - 4) * 0.8)
            g = ease_out((t - tk) / 0.6)
            cx = x0 + 100 + k * 165
            hgt = (y1 - y0) * v / vmax * g
            cor = VERMELHO if v > 1000 else MOSTARDA
            d.rounded_rectangle((cx - bw / 2, y1 - hgt, cx + bw / 2, y1), 14, fill=cor, outline=PRETO, width=5)
            texto_c(base, m, cx, y1 + 40, 32, (90, 90, 90), extra=False)
            if g > 0.6:
                texto_c(base, reais(v), cx, y1 - hgt - 34, 32, PRETO)
        if n_vis >= 1 and i < 30:
            k = n_vis - 1
            cx = x0 + 100 + k * 165 + 90
            v = meses[k][1]
            cola_centro(base, prop("prop_bola_neve", 130), cx + 30, y1 - (y1 - y0) * v / vmax - 30, 1.0,
                        rot=-(t * 200) % 360)
        if fase_teto:
            kt = ease_out((t - self.t_de(30) - 5.0) / 0.8)
            if kt > 0:
                yt = y1 - (y1 - y0) * teto / vmax
                lay = Image.new("RGBA", base.size, (0, 0, 0, 0))
                ImageDraw.Draw(lay).rectangle((x0, yt - 10, x0 + (x1 - x0) * kt, yt + 10), fill=(61, 111, 168, 200))
                base.alpha_composite(lay)
                if kt > 0.9:
                    etiqueta(base, "TETO: R$ 1.360", 230, int(yt) - 95, (120, 170, 225), 40)
                    texto_c(base, "juros + encargos ≤ 100% da dívida original (lei, desde 2024)", 680, 140, 30,
                            (90, 90, 90), extra=False)
        else:
            texto_c(base, "Rotativo a ~15% ao mês (exemplo)", 680, 140, 34, (90, 90, 90), extra=False)

    # 39-46
    def mitos(self, base, t, i, el, et):
        fundo_creme(base, t)
        texto_c(base, "3 MITOS DO CARTÃO", 700, 110, 70, PRETO)
        ator(base, "leo_rig", 1360, 1070, 700, el, t, 1.3)
        ator(base, "tati_explica", 1690, 1070, 820, et, t, 0.7)
        cartas = [(41, "O mínimo é\ndesconto"), (42, "Sem usar, a dívida\npara de crescer"),
                  (44, "Parcelar\nresolve")]
        for k, (idx, txt) in enumerate(cartas):
            cx = 240 + k * 400
            cy = 520
            tv = self.t_de(idx) + 0.3
            vir = clamp((t - tv) / 0.5)
            sx = abs(math.cos(vir * math.pi))
            lay = Image.new("RGBA", (400, 560), (0, 0, 0, 0))
            dd = ImageDraw.Draw(lay)
            if vir < 0.5:
                dd.rounded_rectangle((8, 8, 392, 552), 30, fill=AZUL, outline=PRETO, width=7)
                tw = dd.textlength("?", font=fonte(200, True))
                dd.text((200 - tw / 2, 140), "?", font=fonte(200, True), fill=MOSTARDA)
            else:
                dd.rounded_rectangle((8, 8, 392, 552), 30, fill=BRANCO, outline=PRETO, width=7)
                y = 150
                for ln in txt.split("\n"):
                    tw = dd.textlength(ln, font=fonte(34, True))
                    dd.text((200 - tw / 2, y), ln, font=fonte(34, True), fill=PRETO)
                    y += 52
                dd.rounded_rectangle((90, 380, 310, 470), 20, fill=VERMELHO, outline=PRETO, width=5)
                tw = dd.textlength("MITO", font=fonte(52, True))
                dd.text((200 - tw / 2, 386), "MITO", font=fonte(52, True), fill=BRANCO)
            if sx > 0.02:
                lay = lay.resize((max(1, int(400 * sx)), 560))
                base.alpha_composite(lay, (int(cx - lay.size[0] / 2), cy - 280))

    # 47-56
    def passos(self, base, t, i, el, et):
        fundo_creme(base, t)
        painel(base, (60, 60, 1300, 900), BRANCO, 30)
        texto_c(base, "O QUE FAZER", 680, 140, 66, PRETO)
        itens = [(48, "Pare de usar o cartão", "até a dívida acabar"),
                 (51, "Troque por dívida mais barata", "compare o CET, não a parcela"),
                 (54, "Confira o teto de 100%", "passou? banco e consumidor.gov.br")]
        for k, (idx, a, b) in enumerate(itens):
            kk = back_out((t - self.t_de(idx) - 0.6) / 0.5)
            if kk <= 0:
                continue
            y = 280 + k * 205
            x = 130 + (1 - clamp(kk)) * -200
            d = ImageDraw.Draw(base)
            d.ellipse((x, y, x + 110, y + 110), fill=MOSTARDA, outline=PRETO, width=6)
            tw = d.textlength(str(k + 1), font=fonte(64, True))
            d.text((x + 55 - tw / 2, y + 5), str(k + 1), font=fonte(64, True), fill=PRETO)
            d.text((x + 145, y + 2), a, font=fonte(50, True), fill=PRETO)
            d.text((x + 145, y + 66), b, font=fonte(34, False), fill=(100, 100, 100))
        ator(base, "leo_rig", 1400, 1070, 700, el, t, 1.3)
        ator(base, "tati_explica", 1700, 1070, 820, et, t, 0.7)

    # 57-61
    def fecho(self, base, t, i, el, et):
        base.paste(A["ape_leo"], (0, 0))
        t57 = self.t_de(57)
        ator(base, "leo_rig", 620, 1060, 860, el, t, 1.3)
        ator(base, "tati_rig", 1330, 1060, 840, et, t, 0.7)
        tl = t - t57
        corte = clamp((tl - 1.2) / 0.3)
        cx, cy = 960, 420
        if i <= 59:
            if corte < 1:
                cola_centro(base, prop("prop_cartao", 240), cx, cy, 1.0, rot=-8)
                ang = 30 * (1 - corte)
                cola_centro(base, prop("prop_tesoura", 260), cx + 40, cy - 20, 1.0, rot=ang)
            else:
                car = prop("prop_cartao", 240)
                w2 = car.size[0] // 2
                q = ease_out((tl - 1.5) / 0.8)
                cola_centro(base, car.crop((0, 0, w2, car.size[1])), cx - 60 - 80 * q, cy + 300 * q, 1.0, rot=-8 + 30 * q)
                cola_centro(base, car.crop((w2, 0, car.size[0], car.size[1])), cx + 60 + 80 * q, cy + 300 * q, 1.0,
                            rot=-8 - 30 * q)
        if i >= 60:
            k = back_out((t - self.t_de(60) - 0.2) / 0.5)
            painel(base, (360, 60 + (1 - k) * -200, 1560, 230 + (1 - k) * -200), BRANCO, 30)
            texto_c(base, "Banco: seu novo cartão virtual está pronto para uso 💳".replace(" 💳", ""), 960,
                    145 + (1 - k) * -200, 42, PRETO)

    def final(self, base, t, i, tl):
        d = ImageDraw.Draw(base)
        d.rectangle((0, 0, W, H), fill=PRETO)
        if i == 62:
            texto_c(base, "No próximo episódio:", W / 2, 400, 60, MOSTARDA, alpha=clamp(tl / 0.4))
            texto_c(base, "o primeiro salário do Léo\nsumiu em 5 dias", W / 2, 580, 80, BRANCO, alpha=clamp((tl - 0.3) / 0.4))
        else:
            texto_c(base, "Qual foi o seu", W / 2, 400, 64, BRANCO, alpha=clamp(tl / 0.4))
            texto_c(base, "\"cresci, ferrou\"", W / 2, 520, 110, MOSTARDA, alpha=clamp(tl / 0.4))
            texto_c(base, "com cartão? Conta nos comentários.", W / 2, 660, 56, BRANCO, alpha=clamp((tl - 0.3) / 0.4))


# ---------- som ----------
def sfx_plim(dur=0.6):
    t = np.arange(int(SR * dur)) / SR
    return (0.35 * np.sin(2 * np.pi * 1760 * t) + 0.2 * np.sin(2 * np.pi * 2637 * t)) * np.exp(-t * 7)


def sfx_pop():
    t = np.arange(int(SR * 0.12)) / SR
    return 0.5 * np.sin(2 * np.pi * (300 + 900 * t / 0.12) * t) * np.exp(-t * 30)


def sfx_whoosh(dur=0.7):
    n = int(SR * dur)
    rng = np.random.default_rng(1)
    x = rng.standard_normal(n)
    k = np.linspace(0, 1, n)
    x = np.convolve(x, np.ones(12) / 12, "same")
    return 0.35 * x * np.sin(np.pi * k) ** 2


def sfx_notif():
    t = np.arange(int(SR * 0.5)) / SR
    a = np.sin(2 * np.pi * 988 * t) * (t < 0.15) + np.sin(2 * np.pi * 1319 * t) * (t >= 0.15)
    return 0.3 * a * np.exp(-((t % 0.15) * 10))


def trilha(dur):
    """Loop lo-fi sintetizado aqui (sem licença de terceiros), 84 bpm, Am7 Dm7 G7 Cmaj7.
    Notas dedilhadas que somem rápido (nota sustentada na faixa da voz soa como outra pessoa cantando por baixo)
    e baixo uma oitava abaixo. Sem chimbal de ruído branco, que virava chiado."""
    bpm = 84
    beat = 60 / bpm
    n = int(dur * SR)
    out = np.zeros(n)
    acordes = [[57, 60, 64, 67], [50, 57, 60, 65], [55, 59, 62, 65], [48, 55, 59, 64]]
    comp = 4 * beat

    def nota(m, d, decai, g):
        t = np.arange(int(d * SR)) / SR
        f = 440 * 2 ** ((m - 69) / 12)
        x = (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t)) * np.exp(-t * decai)
        return g * x * np.minimum(1, t / 0.01)

    def poe(x, t0):
        a = int(t0 * SR)
        if a < n:
            b = min(n, a + len(x))
            out[a:b] += x[:b - a]

    for c in range(int(dur / comp) + 1):
        notas = acordes[c % 4]
        t0 = c * comp
        poe(nota(notas[0] - 24, comp, 1.2, 0.10), t0)              # baixo
        for k in range(8):                                          # arpejo em colcheias, uma oitava acima
            poe(nota(notas[k % 4] + 12, 0.6, 7.0, 0.035), t0 + k * beat / 2)
    kick_t = np.arange(int(0.25 * SR)) / SR
    kick = 0.35 * np.sin(2 * np.pi * (50 + 60 * np.exp(-kick_t * 30)) * kick_t) * np.exp(-kick_t * 12)
    k = 0
    while k * beat < dur:
        if k % 2 == 0:
            poe(kick, k * beat)
        k += 1
    return out


def mixa(segs, dur, cena):
    n = int(dur * SR) + SR
    voz = np.zeros(n)
    fx = np.zeros(n)

    def poe(arr, x, t, g=1.0):
        a = int(t * SR)
        b = min(len(arr), a + len(x))
        if a < len(arr):
            arr[a:b] += g * x[:b - a]

    for s in segs:
        if "audio" in s:
            poe(voz, s["audio"], s["t0"])
    T = cena.t_de
    poe(fx, sfx_whoosh(), T(3))
    poe(fx, sfx_pop(), T(2))
    for k in range(4):
        poe(fx, sfx_plim(), T(6) + 0.35 + k * 0.75)
    poe(fx, sfx_pop(), T(4) + 0.3)
    poe(fx, sfx_pop(), T(4) + 1.3)
    poe(fx, sfx_pop(), T(8) + 0.2)
    for k in range(3):
        poe(fx, sfx_pop(), T(12) + 0.3 + k * 0.9)
    for idx in (41, 42, 44):
        poe(fx, sfx_whoosh(0.35), T(idx) + 0.3, 0.7)
    for idx in (48, 51, 54):
        poe(fx, sfx_pop(), T(idx) + 0.6)
    poe(fx, sfx_notif(), T(60) + 0.2)
    poe(fx, sfx_whoosh(0.4), T(14) + 0.2, 0.6)
    mus = trilha(dur)
    m = np.zeros(n)
    m[:len(mus)] = mus
    # trilha abaixa quando tem voz (ducking)
    envv = np.convolve(np.abs(voz), np.ones(SR // 5) / (SR // 5), "same")
    duck = 1 - 0.55 * np.clip(envv / 0.03, 0, 1)
    mix = voz + 0.9 * fx + 0.55 * m * duck
    return mix


def main():
    pasta, saida = sys.argv[1], sys.argv[2]
    ini = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
    fim = float(sys.argv[4]) if len(sys.argv) > 4 else None
    carrega(pasta)
    rot = json.loads((Path(pasta) / "cresci_ep1.json").read_text())
    rel = {r["i"]: r for r in json.loads((Path(pasta) / "cresci_ep1_rel.json").read_text())}
    voz = le_audio(Path(pasta) / "cresci_ep1.mp3")
    ouvidas = json.loads((Path(pasta) / "cresci_ep1_palavras.json").read_text())
    segs, dur = linha_do_tempo(rot["falas"], rel, voz, ouvidas)
    cena = Cena(segs)
    fim = min(dur, fim or dur)
    mix = mixa(segs, dur, cena)
    wav = Path(saida).with_suffix(".wav")
    seg = mix[int(ini * SR):int(fim * SR)]
    pcm = (np.clip(seg, -1, 1) * 32767).astype(np.int16)
    import wave
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print(f"duração total {dur:.1f} s; renderizando {ini:.1f} a {fim:.1f}", flush=True)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", str(wav),
                           "-af", "loudnorm=I=-14:TP=-1.0:LRA=11", "-ar", "48000",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                           "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", saida],
                          stdin=subprocess.PIPE)
    nf = int((fim - ini) * FPS)
    for k in range(nf):
        t = ini + k / FPS
        ff.stdin.write(cena.frame(t).tobytes())
        if k % (FPS * 10) == 0:
            print(f"  {t:.0f} s", flush=True)
    ff.stdin.close()
    ff.wait()
    (Path(saida).with_suffix(".tempos.json")).write_text(json.dumps(
        [{"i": s["i"], "p": s["p"], "t0": round(s["t0"], 2), "t1": round(s["t1"], 2)} for s in segs], ensure_ascii=False))


if __name__ == "__main__":
    main()
