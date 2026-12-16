"""Seiten aus Foliensätzen in eine kleine PDF kopieren, damit sie im Claude-Seitenpanel angezeigt werden können.

Aufruf: python folien_auszug.py <ziel.pdf> <quelle.pdf>:<von>-<bis> [<quelle.pdf>:<seite> ...]
Seiten 1-basiert wie in der PDF.
"""
import sys
from pypdf import PdfReader, PdfWriter

out = PdfWriter()
for spec in sys.argv[2:]:
    path, pages = spec.rsplit(":", 1)
    start, _, end = pages.partition("-")
    reader = PdfReader(path)
    for p in range(int(start), int(end or start) + 1):
        out.add_page(reader.pages[p - 1])
with open(sys.argv[1], "wb") as f:
    out.write(f)
print(f"{len(out.pages)} Seiten -> {sys.argv[1]}")
