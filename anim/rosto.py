"""Boca e piscada desenhadas por cima do recorte do personagem."""
from PIL import Image, ImageDraw, ImageFilter

ROSTOS = {
    # boca: centro (x, y) e largura no recorte original; olhos: centros e tamanho; pele: cor
    "leo":  {"boca": (232, 179, 38), "olhos": [(199, 127), (264, 127)], "olho": (34, 18), "pele": (214, 160, 126),
             "labio": (120, 60, 45)},
    "tati": {"boca": (199, 196, 48), "olhos": [(162, 143), (237, 143)], "olho": (34, 18), "pele": (140, 84, 58),
             "labio": (70, 30, 25)},
    "dico": {"boca": (221, 331, 90), "olhos": [(148, 252), (292, 252)], "olho": (62, 50), "pele": (197, 120, 78),
             "labio": (110, 50, 35)},
    "tati_explica": {"boca": (207, 167, 46), "olhos": [(179, 117), (237, 117)], "olho": (32, 17), "pele": (139, 83, 57),
                     "labio": (70, 30, 25)},
}


def rosto(img, nome, abertura=0.0, piscando=False, escala=1.0):
    """img: recorte RGBA já na escala final. abertura 0..1."""
    r = ROSTOS[nome]
    s = escala
    im = img.copy()
    over = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(over)
    cx, cy, w = r["boca"]
    cx, cy, w = cx * s, cy * s, w * s
    pele = r["pele"] + (255,)
    # cobre a boca original com pele (borda suave)
    def _cobre(boxes, blur):
        mask = Image.new("L", im.size, 0)
        md = ImageDraw.Draw(mask)
        for b in boxes:
            md.ellipse(b, fill=255)
        mask = mask.filter(ImageFilter.GaussianBlur(blur))
        cor = Image.new("RGBA", im.size, pele)
        cor.putalpha(Image.composite(mask, Image.new("L", im.size, 0), im.getchannel("A")))
        return Image.alpha_composite(im, cor)
    im = _cobre([[cx - w * 0.62, cy - w * 0.2, cx + w * 0.62, cy + w * 0.28]], 2 * s)
    lw = max(2, int(3 * s))
    if abertura < 0.08:
        d.arc([cx - w / 2, cy - w * 0.35, cx + w / 2, cy + w * 0.15], 20, 160, fill=r["labio"] + (255,), width=lw)
    else:
        h = w * (0.12 + 0.48 * abertura)
        ww = w * (0.8 - 0.15 * abertura)
        box = [cx - ww / 2, cy - h * 0.35, cx + ww / 2, cy + h * 0.65]
        d.ellipse(box, fill=(60, 18, 22, 255), outline=r["labio"] + (255,), width=lw)
        # dentes de cima e língua
        d.chord([box[0] + ww * 0.12, box[1] - h * 0.1, box[2] - ww * 0.12, box[1] + h * 0.45], 0, 180,
                fill=(250, 248, 240, 255))
        if abertura > 0.35:
            d.chord([cx - ww * 0.28, cy + h * 0.15, cx + ww * 0.28, box[3] + h * 0.15], 180, 360,
                    fill=(205, 85, 90, 255))
    if piscando:
        ew, eh = r["olho"]
        im = _cobre([[ex * s - ew * 0.65 * s, ey * s - eh * 0.85 * s, ex * s + ew * 0.65 * s, ey * s + eh * 0.85 * s]
                     for ex, ey in r["olhos"]], 1.2 * s)
        for ex, ey in r["olhos"]:
            ex, ey = ex * s, ey * s
            d.line([ex - ew / 2 * s, ey + 2 * s, ex + ew / 2 * s, ey + 2 * s], fill=(40, 25, 20, 255), width=lw)
    return Image.alpha_composite(im, over)
