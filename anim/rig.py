"""Boneco articulado a partir de um desenho parado: corta cabeça, braços e pernas e gira cada um no seu pivô.

As coordenadas estão no desenho original (recorte sem fundo, *_rig_rgba.png).
"""
import math
from functools import lru_cache

from PIL import Image, ImageDraw

# polígonos e pivôs por personagem (px do desenho original)
RIGS = {
    "juca": {
        "braco_e": {"poly": [(40, 582), (125, 600), (130, 880), (0, 880), (0, 600)], "pivo": (82, 590)},
        "braco_d": {"poly": [(400, 582), (315, 600), (310, 880), (440, 880), (440, 600)], "pivo": (358, 590)},
        "perna_e": {"poly": [(60, 740), (218, 740), (212, 1201), (0, 1201), (0, 1040), (60, 1000)], "pivo": (150, 770),
                    "corta_y": 808, "corta_x": (0, 216)},
        "perna_d": {"poly": [(222, 740), (380, 740), (440, 1000), (440, 1201), (228, 1201)], "pivo": (290, 770),
                    "corta_y": 808, "corta_x": (224, 440)},
        "cabeca": {"y": 408, "pivo": (220, 425)},
        "rosto": "dico",
    },
    "vovo": {"mao": (32, 740), "braco_e": {"poly": [(0, 470), (120, 470), (120, 800), (0, 800)], "pivo": (78, 495)},
             "braco_d": {"poly": [(444, 470), (564, 470), (564, 800), (444, 800)], "pivo": (486, 495)}, "pele": True},
    "avo": {"mao": (40, 790), "braco_e": {"poly": [(0, 590), (82, 590), (82, 860), (0, 860)], "pivo": (45, 605)},
            "braco_d": {"poly": [(328, 590), (410, 590), (410, 860), (328, 860)], "pivo": (365, 605)}, "pele": True},
    "mae": {"mao": (35, 760), "braco_e": {"poly": [(0, 455), (92, 455), (92, 820), (0, 820)], "pivo": (68, 470)},
            "braco_d": {"poly": [(313, 455), (405, 455), (405, 820), (313, 820)], "pivo": (337, 470)}, "pele": True},
    "pai": {"mao": (40, 800), "braco_e": {"poly": [(0, 480), (100, 480), (100, 870), (0, 870)], "pivo": (55, 500)},
            "braco_d": {"poly": [(426, 480), (526, 480), (526, 870), (426, 870)], "pivo": (471, 500)}, "pele": True},
    "lili": {"mao": (100, 780), "braco_e": {"poly": [(50, 545), (150, 545), (150, 830), (50, 830)], "pivo": (128, 562)},
             "braco_d": {"poly": [(496, 545), (596, 545), (596, 830), (496, 830)], "pivo": (518, 562)}, "pele": True},
}


def _mascara(size, poly):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).polygon(poly, fill=255)
    return m


@lru_cache(16)
def partes(nome, caminho):
    """Devolve dict de camadas (RGBA no tamanho do desenho) e pivôs."""
    im = Image.open(caminho).convert("RGBA")
    r = RIGS[nome]
    W, H = im.size
    vazio = Image.new("RGBA", im.size, (0, 0, 0, 0))
    out = {}
    tronco_m = Image.new("L", im.size, 255)
    import numpy as np
    from PIL import ImageFilter, ImageChops
    a = np.array(im).astype(int)
    azul = (a[..., 2] > a[..., 0] + 10)
    amarelo = (a[..., 0] > 150) & (a[..., 1] > 125) & (a[..., 2] < 120) & (a[..., 1] > a[..., 2] + 50)
    bracos = Image.new("L", im.size, 0)
    if r.get("pele"):
        # cor de pele: mediana dos pixels do meio da zona do braço esquerdo
        x0, y0 = r["mao"]
        amostra = a[y0 - 15:y0 + 15, x0 - 15:x0 + 15, :3].reshape(-1, 3)
        amostra = amostra[(amostra.sum(1) > 200) & (amostra.sum(1) < 600)]
        pele = np.median(amostra, 0)
        dist = np.sqrt(((a[..., :3] - pele) ** 2).sum(-1))
        escuro = a[..., :3].sum(-1) < 260
        ok_cor = (dist < 55) | escuro
    else:
        ok_cor = ~azul & ~amarelo
    for lado in ("braco_e", "braco_d"):
        zona = np.array(_mascara(im.size, r[lado].get("zona", r[lado]["poly"]))) > 0
        braco = zona & (a[..., 3] > 0) & ok_cor
        # só a maior peça ligada: tira poeira da borda e restos da manga
        from scipy import ndimage
        lab, n = ndimage.label(ndimage.binary_opening(braco & (a[..., 3] > 100), iterations=4))
        if n >= 1:
            maior = np.argmax(np.bincount(lab.ravel())[1:]) + 1
            braco = ndimage.binary_dilation(lab == maior, iterations=5) & braco
        m = Image.fromarray((braco * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))
        out[lado] = Image.composite(im, vazio, m)
        tronco_m.paste(0, (0, 0), m)
        bracos = ImageChops.lighter(bracos, m)
    sem_braco = ImageChops.invert(bracos)
    for lado in ("perna_e", "perna_d"):
        if lado not in r:
            out[lado] = vazio
            continue
        p = r[lado]
        m = ImageChops.multiply(_mascara(im.size, p["poly"]), sem_braco)
        out[lado] = Image.composite(im, vazio, m)
        x0, x1 = p["corta_x"]
        ImageDraw.Draw(tronco_m).rectangle((x0, p["corta_y"], x1, H), fill=0)
    if "cabeca" in r:
        cab_m = Image.new("L", im.size, 0)
        ImageDraw.Draw(cab_m).rectangle((0, 0, W, r["cabeca"]["y"]), fill=255)
        out["cabeca"] = Image.composite(im, vazio, cab_m)
        ImageDraw.Draw(tronco_m).rectangle((0, 0, W, r["cabeca"]["y"] - 14), fill=0)
    else:
        out["cabeca"] = vazio
    out["tronco"] = Image.composite(im, vazio, tronco_m)
    # mangas: parte da camisa em volta dos ombros, redesenhada por cima dos braços
    mg = Image.new("L", im.size, 0)
    if not r.get("pele"):
        for lado in ("braco_e", "braco_d"):
            px, py = r[lado]["pivo"]
            ImageDraw.Draw(mg).rectangle((px - 90, py - 140, px + 90, py + 12), fill=255)
        manga = (amarelo | (a[..., :3].sum(-1) < 260)) & (a[..., 3] > 0)
        mg = ImageChops.multiply(mg, Image.fromarray((manga * 255).astype(np.uint8)))
        mg = ImageChops.multiply(mg, tronco_m)
    out["mangas"] = Image.composite(im, vazio, mg)
    return out


def _gira(camada, pivo, ang, esc):
    if abs(ang) < 0.01:
        return camada
    return camada.rotate(ang, center=(pivo[0] * esc, pivo[1] * esc), resample=Image.BICUBIC)


@lru_cache(64)
def partes_esc(nome, caminho, alt):
    p = partes(nome, caminho)
    h0 = p["tronco"].size[1]
    esc = alt / h0
    tam = (int(p["tronco"].size[0] * esc), int(alt))
    return {k: v.resize(tam, Image.LANCZOS) for k, v in p.items()}, esc


def pose(nome, caminho, alt, braco_e=0, braco_d=0, perna_e=0, perna_d=0, cabeca=0, rosto_fn=None, folga=0.45):
    """Ângulos em graus (positivo = anti-horário na tela). Braço para cima: braco_e negativo? ver demo.
    Devolve imagem RGBA com folga em volta para os membros girarem."""
    p, esc = partes_esc(nome, caminho, alt)
    r = RIGS[nome]
    w, h = p["tronco"].size
    fx, fy = int(w * folga), int(h * 0.25)
    tela = Image.new("RGBA", (w + 2 * fx, h + fy), (0, 0, 0, 0))

    def poe(camada, piv, ang):
        # gira já dentro da tela com folga, senão o membro é cortado na borda do desenho
        c = Image.new("RGBA", tela.size, (0, 0, 0, 0))
        c.alpha_composite(camada, (fx, fy))
        if abs(ang) >= 0.01:
            c = c.rotate(ang, center=(fx + piv[0] * esc, fy + piv[1] * esc), resample=Image.BICUBIC)
        tela.alpha_composite(c)

    if "perna_e" in r:
        poe(p["perna_e"], r["perna_e"]["pivo"], perna_e)
        poe(p["perna_d"], r["perna_d"]["pivo"], perna_d)
    if r.get("pele"):
        poe(p["braco_e"], r["braco_e"]["pivo"], braco_e)
        poe(p["braco_d"], r["braco_d"]["pivo"], braco_d)
        tela.alpha_composite(p["tronco"], (fx, fy))
    else:
        # braços na frente do corpo (bater palma não some atrás do macacão); mangas por cima
        tela.alpha_composite(p["tronco"], (fx, fy))
        poe(p["braco_e"], r["braco_e"]["pivo"], braco_e)
        poe(p["braco_d"], r["braco_d"]["pivo"], braco_d)
        tela.alpha_composite(p["mangas"], (fx, fy))
    cab = p["cabeca"]
    if rosto_fn:
        cab = rosto_fn(cab, esc)
    if "cabeca" in r:
        poe(cab, r["cabeca"]["pivo"], cabeca)
    return tela, (fx, fy)
