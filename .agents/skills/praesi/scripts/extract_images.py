"""Pull every embedded image (charts drawn as pictures, diagrams) out of a .docx or .pptx so they can be read visually.

    python extract_images.py <worksheet.docx|deck.pptx> <out_folder>

Prints one line per image: path, and for .pptx the slide number it sits on. Images keep document order where possible.
"""
import os
import re
import sys
import zipfile


def main(src, out):
    os.makedirs(out, exist_ok=True)
    z = zipfile.ZipFile(src)
    names = z.namelist()
    if src.lower().endswith(".pptx"):
        slides = sorted((n for n in names if re.match(r"ppt/slides/slide\d+\.xml$", n)), key=lambda n: int(re.findall(r"\d+", n)[-1]))
        k = 0
        for sn in slides:
            num = int(re.findall(r"\d+", sn)[-1])
            rels = f"ppt/slides/_rels/slide{num}.xml.rels"
            if rels not in names:
                continue
            for target in re.findall(r'Target="\.\./media/([^"]+)"', z.read(rels).decode("utf8", "replace")):
                k += 1
                p = os.path.join(out, f"slide{num:02d}_{k:02d}{os.path.splitext(target)[1]}")
                open(p, "wb").write(z.read("ppt/media/" + target))
                print(f"{p}\tslide {num}")
    else:
        doc = z.read("word/document.xml").decode("utf8", "replace")
        rels = "word/_rels/document.xml.rels"
        rels = z.read(rels).decode("utf8", "replace") if rels in names else ""
        rid2t = dict(re.findall(r'Id="(rId\d+)"[^>]*Target="(media/[^"]+)"', rels))
        rid2t.update({a: b for b, a in re.findall(r'Target="(media/[^"]+)"[^>]*Id="(rId\d+)"', rels)})
        seen, k = set(), 0
        for rid in re.findall(r'r:embed="(rId\d+)"', doc):
            t = rid2t.get(rid)
            if not t or t in seen:
                continue
            seen.add(t)
            k += 1
            p = os.path.join(out, f"img{k:02d}{os.path.splitext(t)[1]}")
            open(p, "wb").write(z.read("word/" + t))
            print(p)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
