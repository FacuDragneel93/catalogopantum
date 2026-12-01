"""Arma las fotos del catálogo: m/<slug>/c.webp (tarjeta 440) y s.webp (tira de n cuadros de 600)
y actualiza media.js. Fuentes: carpeta Modelos de Dropbox o, si no hay, las fotos de la ficha técnica PDF.
Uso: python herramientas/medios.py"""
import io, json, os, re
from PIL import Image
import pymupdf

PANTUM = r"E:\Dropbox\Nadia-Noel\Imagenes\Productos\Pantum"
MOD = os.path.join(PANTUM, "Modelos")
FICHAS = os.path.join(PANTUM, "FICHAS TÉCNICAS")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# fotos de consumibles bajadas de pantum.com.ar (drivers.pantum.com.ar): una carpeta por slug, fuera del repo
DESCARGAS = os.environ.get("PANTUM_DESCARGAS", r"C:\Users\NICOLA~1\AppData\Local\Temp\claude\387221a16bc34663\8b5d6dc2-e340-4ca1-a50a-1fe32ee4920c\scratchpad\descargas")
CTL = os.path.join(PANTUM, "Productos Pantum", "Vibrant 20 Series (CP2100, CM2100 series)",
                   "0 - Product Material Library (General) - Product Pictures, Videos", "Product Images", "Consumables images")

# slug -> lista de fotos (la primera es la de tarjeta). "pdf" = sacar de la ficha técnica.
FUENTES = {
    "bp5200dw":  "pdf",
    "bm5220adw": "pdf",
    "bm5300adw": [f"BM5300ADW/BM5300ADW {i}.png" for i in range(1, 6)],
    "bm5100fdw": [f"BM5100FDW/BM5100FDW {i}.jpg" for i in range(1, 6)],
    "cp2107dw":  [f"CP2107DW/CP2107DW {i}.jpg" for i in range(1, 6)],
    "cm2107adw": ["CM2107ADW/CM2100ADW 1.jpg"] + [f"CM2107ADW/CM2107ADW {i}.jpg" for i in range(2, 6)],
    # consumibles y accesorios ("web" = carpeta DESCARGAS/<slug>)
    "ctlb2107":  [os.path.join(CTL, f"{i}.png") for i in (1, 2, 4, 5)],  # la 3 tiene fondo gris
    "tl5120": "web", "tlb5220": "web", "dl5120": "web", "dlb5220": "web", "pt511h": "web",
}

def fotos_web(slug):
    d = os.path.join(DESCARGAS, slug)
    return [Image.open(os.path.join(d, f)) for f in sorted(os.listdir(d))]

def fotos_pdf(slug):
    d = pymupdf.open(os.path.join(FICHAS, f"Ficha tecnica - Pantum {slug.upper()}.pdf"))
    out = []
    for im in d[0].get_images(full=True):
        img = con_alfa(d, im)
        if img.width >= 400 and img.height >= 300 and not (img.width > 900 and img.height < 500):  # saltea logos
            out.append(img)
    return out

def con_alfa(d, im):
    """Imagen del PDF con su máscara de transparencia (SMask) aplicada."""
    pix = pymupdf.Pixmap(d, im[0])
    if im[1]: pix = pymupdf.Pixmap(pix, pymupdf.Pixmap(d, im[1]))
    if pix.n - pix.alpha != 3: pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
    return Image.open(io.BytesIO(pix.tobytes("png")))

def cuadro(img, lado, margen=0.06):
    img = img.convert("RGBA")
    bb = img.getchannel("A").getbbox()
    if bb: img = img.crop(bb)
    # recorta el blanco sobrante
    gris = Image.new("RGB", img.size, (255, 255, 255)); gris.paste(img, mask=img.getchannel("A"))
    inv = Image.eval(gris.convert("L"), lambda v: 255 if v < 245 else 0)
    bb = inv.getbbox()
    if bb: gris = gris.crop(bb)
    útil = int(lado * (1 - 2 * margen))
    gris.thumbnail((útil, útil), Image.LANCZOS)
    lienzo = Image.new("RGB", (lado, lado), (255, 255, 255))
    lienzo.paste(gris, ((lado - gris.width) // 2, (lado - gris.height) // 2))
    return lienzo

def main():
    gm = {}
    for slug, src in FUENTES.items():
        imgs = fotos_pdf(slug) if src == "pdf" else fotos_web(slug) if src == "web" else [Image.open(os.path.join(MOD, f)) for f in src]
        dst = os.path.join(ROOT, "m", slug); os.makedirs(dst, exist_ok=True)
        cuadro(imgs[0], 440).save(os.path.join(dst, "c.webp"), quality=86)
        tira = Image.new("RGB", (600 * len(imgs), 600), (255, 255, 255))
        for i, im in enumerate(imgs): tira.paste(cuadro(im, 600), (600 * i, 0))
        tira.save(os.path.join(dst, "s.webp"), quality=84)
        gm[slug] = {"n": len(imgs), "v": False, "var": {}}
        print(slug, len(imgs), "fotos")
    with open(os.path.join(ROOT, "media.js"), "w", encoding="utf-8") as f:
        f.write("/* Generado por herramientas/medios.py. n = fotos en la tira s.webp, v = tiene video (p.jpg + v.mp4), var = fotos por variante. */\n")
        f.write("window.GM=" + json.dumps(gm, ensure_ascii=False, separators=(",", ":")) + ";\n")
    # logo PANTUM desde la ficha
    d = pymupdf.open(os.path.join(FICHAS, "Ficha tecnica - Pantum BP5200DW.pdf"))
    for im in d[0].get_images(full=True):
        if (im[2], im[3]) == (684, 81):
            con_alfa(d, im).save(os.path.join(ROOT, "pantum-logo.png")); print("logo ok"); break

def portada():
    """hero.webp: recortes con transparencia (de las fichas PDF) agrupados para la portada."""
    def recorte(slug, i):
        im = fotos_pdf(slug)[i].convert("RGBA"); return im.crop(im.getchannel("A").getbbox())
    # solo fotos de la ficha que traen fondo transparente: (slug, foto, alto, x, y)
    piezas = [("bm5220adw", 1, 440, 0, 0), ("bp5200dw", 0, 250, 520, 200)]
    lienzo = Image.new("RGBA", (1000, 480), (0, 0, 0, 0))
    for slug, i, alto, x, y in piezas:
        im = recorte(slug, i); im = im.resize((int(im.width * alto / im.height), alto), Image.LANCZOS)
        lienzo.alpha_composite(im, (min(x, 1000 - im.width), y))
    lienzo.crop(lienzo.getchannel("A").getbbox()).save(os.path.join(ROOT, "hero.webp"), quality=88)
    print("portada ok")

if __name__ == "__main__":
    portada()
    main()
