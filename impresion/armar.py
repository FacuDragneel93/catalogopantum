"""Arma los PDF de la revista (A4 cerrada / A3 abierta) a partir de revista.html.

  1. PANTUM-Catalogo-2026-paginas-A4.pdf   carillas A4 en orden de lectura (para imprenta)
  2. PANTUM-Catalogo-2026-pliegos-A3.pdf   pliegos abiertos (tapa sola, 2-3, 4-5, …, contratapa sola), para ver en pantalla
  3. PANTUM-Catalogo-2026-imprimir-A3.pdf  imposición para imprimir en A3 doble faz, doblar al medio y abrochar
     (imprimir "voltear por el borde corto", tamaño real 100 %)

Necesita el servidor local corriendo en la raíz del repo: python -m http.server 8766
Uso: python impresion/armar.py
"""
import os, subprocess, sys
import pymupdf

AQUI = os.path.dirname(os.path.abspath(__file__))
URL = "http://localhost:8766/impresion/revista.html"
CHROME = next(p for p in (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                          r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe") if os.path.exists(p))
A4 = os.path.join(AQUI, "PANTUM-Catalogo-2026-paginas-A4.pdf")
PLIEGOS = os.path.join(AQUI, "PANTUM-Catalogo-2026-pliegos-A3.pdf")
IMPRIMIR = os.path.join(AQUI, "PANTUM-Catalogo-2026-imprimir-A3.pdf")

subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--virtual-time-budget=15000",
                f"--print-to-pdf={A4}", URL], check=True, capture_output=True)
src = pymupdf.open(A4)
n = src.page_count
assert n % 4 == 0, f"La cantidad de páginas ({n}) tiene que ser múltiplo de 4"
W, H = pymupdf.paper_size("a3-l")  # 1191 x 842 pt
izq, der = pymupdf.Rect(0, 0, W / 2, H), pymupdf.Rect(W / 2, 0, W, H)

def hoja(doc, l, r):
    pg = doc.new_page(width=W, height=H)
    if l: pg.show_pdf_page(izq, src, l - 1)
    if r: pg.show_pdf_page(der, src, r - 1)

# pliegos en orden de lectura
out = pymupdf.open()
hoja(out, None, 1)
for i in range(2, n, 2): hoja(out, i, i + 1)
hoja(out, n, None)
out.save(PLIEGOS, garbage=3, deflate=True)

# imposición para abrochar (cuadernillo)
out = pymupdf.open()
for i in range(n // 4):
    frente, dorso = (n - 2 * i, 2 * i + 1), (2 * i + 2, n - 2 * i - 1)
    hoja(out, *frente); hoja(out, *dorso)
    print(f"Hoja A3 {i + 1}: frente {frente}  dorso {dorso}")
out.save(IMPRIMIR, garbage=3, deflate=True)
print(f"{n} páginas A4 -> {n // 4} hojas A3 doble faz")
