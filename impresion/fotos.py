"""Fotos en alta para la revista impresa: impresion/img/<slug>-<i>.jpg (cuadro blanco).
La 0 es la principal (más grande); el resto se usan como miniaturas.
Usa las mismas fuentes que herramientas/medios.py.
Uso: python impresion/fotos.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "herramientas"))
from PIL import Image
import medios

DST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "img")
os.makedirs(DST, exist_ok=True)

# originales de 6000 px del material oficial (mejor resolución que la carpeta Modelos)
V20 = os.path.join(medios.PANTUM, "Productos Pantum", "Vibrant 20 Series (CP2100, CM2100 series)",
                   "0 - Product Material Library (General) - Product Pictures, Videos", "Product Images", "Product images only")
ALTA = {
    "cp2107dw":  [os.path.join(V20, "CP2100 Series LCD", f"{i}.png") for i in range(1, 6)],
    "cm2107adw": [os.path.join(V20, "CM2100 Series ADF", f"{i}.png") for i in range(1, 6)],
}

def recortar(im, lado):
    """Saca el blanco sobrante (y bordes finos de 1-2 px que traen algunas fotos) y deja la foto
    sin cuadrar, con lado mayor = lado (la principal se adapta al recuadro de la página)."""
    im = im.convert("RGBA")
    bb = im.getchannel("A").getbbox()
    if bb: im = im.crop(bb)
    fondo = Image.new("RGB", im.size, (255, 255, 255)); fondo.paste(im, mask=im.getchannel("A"))
    b = max(3, min(fondo.size) // 100); fondo = fondo.crop((b, b, fondo.width - b, fondo.height - b))
    bb = Image.eval(fondo.convert("L"), lambda v: 255 if v < 240 else 0).getbbox()
    if bb: fondo = fondo.crop(bb)
    fondo.thumbnail((lado, lado), Image.LANCZOS)
    m = lado // 40
    out = Image.new("RGB", (fondo.width + 2 * m, fondo.height + 2 * m), (255, 255, 255)); out.paste(fondo, (m, m))
    return out

def abrir(f):
    im = Image.open(f); im.draft("RGB", (2400, 2400)); im.thumbnail((2400, 2400), Image.LANCZOS); return im

for slug, src in medios.FUENTES.items():
    if slug in ALTA: imgs = [abrir(f) for f in ALTA[slug]]
    else:
        imgs = (medios.fotos_pdf(slug) if src == "pdf" else medios.fotos_web(slug) if src == "web"
                else [Image.open(os.path.join(medios.MOD, f)) for f in src])
    for i, im in enumerate(imgs):
        (recortar(im, 1600) if i == 0 else medios.cuadro(recortar(im, 800), 800, margen=0.04)).save(os.path.join(DST, f"{slug}-{i}.jpg"), quality=86)
    print(slug, len(imgs), "fotos", imgs[0].size)

# tapa: foto de ambiente oficial (CM2107ADW en oficina), recortada a A4 vertical a 300 ppp
TAPA = os.path.join(os.path.dirname(V20), "Using scenario images", "CM2100 Series ADF", "Printer 1.jpg")
im = Image.open(TAPA).convert("RGB")
w = round(im.height * 210 / 297); cx = round(im.width * 0.52)
x0 = max(0, min(im.width - w, cx - w // 2))
im = im.crop((x0, 0, x0 + w, im.height)).resize((2480, 3508), Image.LANCZOS)
im.save(os.path.join(DST, "tapa.jpg"), quality=84)
print("tapa ok")
