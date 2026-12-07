#!/usr/bin/env python3
"""Check PowerPoint files and font files for portability. Standard library only.

    python check_pptx.py deck.pptx [more.pptx ...]   # review a template or a generated deck
    python check_pptx.py font.ttf [more.otf ...]     # can the font be embedded?
    python check_pptx.py --self-test

Exit code 1 when a deck has an issue to fix (see "ISSUE" lines).
"""
import io
import re
import struct
import sys
import tempfile
import zipfile
from collections import Counter
from pathlib import Path

# Fonts checked by hand against Microsoft's "Cloud fonts in Office" page. Anything else must be embedded.
OFFICE_CLOUD = {"Aptos", "Aptos Display", "Segoe UI", "Calibri", "Calibri Light", "Arial", "Cambria", "Wingdings"}
FONT_RE = re.compile(r'<a:(?:latin|sym|buFont) typeface="([^"]+)"')
PLACEHOLDER_RE = re.compile(r"lorem|ipsum|click to (?:add|edit)|haga clic para", re.I)


def check_deck(path):
    issues = []
    z = zipfile.ZipFile(path)
    names = z.namelist()
    read = lambda n: z.read(n).decode("utf-8", "replace")

    dirs = [n for n in names if n.endswith("/")]
    if dirs:
        issues.append(f"{len(dirs)} folder entries in the ZIP: cloud services may fail to open or co-edit it. "
                      "Save again from PowerPoint.")

    fonts = Counter()
    for n in names:
        if re.match(r"ppt/(slides/slide|slideLayouts/slideLayout|slideMasters/slideMaster|theme/theme)\d+\.xml$", n):
            fonts.update(f for f in FONT_RE.findall(read(n)) if not f.startswith("+"))

    pres = read("ppt/presentation.xml")
    embedded = set(re.findall(r'<p:embeddedFont>\s*<p:font typeface="([^"]+)"', pres))
    subset = re.search(r'saveSubsetFonts="(1|true)"', pres) is not None

    slides = sorted((n for n in names if re.match(r"ppt/slides/slide\d+\.xml$", n)),
                    key=lambda n: int(re.search(r"(\d+)\.xml$", n).group(1)))
    layouts_used = set()
    print(f"\n== {path}\n{len(slides)} slides")
    for n in slides:
        xml = read(n)
        text = "".join(re.findall(r"<a:t>([^<]*)</a:t>", xml))
        pics, tables, charts = xml.count("<p:pic>"), xml.count("<a:tbl>"), xml.count("/chart\"")
        rels = n.replace("slides/", "slides/_rels/") + ".rels"
        if rels in names:
            layouts_used.update(re.findall(r'Target="\.\./slideLayouts/(slideLayout\d+\.xml)"', read(rels)))
        num = re.search(r"(\d+)\.xml$", n).group(1)
        print(f"  slide {num}: {len(text)} chars, {pics} pictures, {tables} tables, {charts} charts")
        if pics and len(text) < 20:
            issues.append(f"slide {num}: pictures and almost no text. Is the text inside an image?")
        if PLACEHOLDER_RE.search(text):
            issues.append(f"slide {num}: template placeholder text left")

    n_layouts = sum(1 for n in names if re.match(r"ppt/slideLayouts/slideLayout\d+\.xml$", n))
    print(f"layouts: {len(layouts_used)} used of {n_layouts} in the file")
    print(f"embedded fonts: {', '.join(sorted(embedded)) or 'none'}"
          f"{' (subset: only the characters in use)' if embedded and subset else ''}")
    print("fonts in use:")
    for f, c in fonts.most_common():
        if f in OFFICE_CLOUD:
            status = "Microsoft 365 cloud font"
        elif f in embedded:
            status = "embedded" + (", SUBSET" if subset else ", all characters")
        else:
            status = "NOT in the Microsoft 365 list and NOT embedded"
        print(f"  {f} ({c}): {status}")
        if f not in OFFICE_CLOUD and (f not in embedded or subset):
            issues.append(f"font {f!r}: install it and save from PowerPoint with 'Embed fonts in the file' "
                          "and 'Embed all characters'")

    for i in issues:
        print("ISSUE:", i)
    return issues


def fstype(path):
    """Return the OS/2 fsType of a TrueType/OpenType font, or None if missing."""
    data = Path(path).read_bytes()
    (num_tables,) = struct.unpack(">H", data[4:6])
    for i in range(num_tables):
        tag, _, offset, _ = struct.unpack(">4sIII", data[12 + 16 * i: 28 + 16 * i])
        if tag == b"OS/2":
            return struct.unpack(">H", data[offset + 8: offset + 10])[0]
    return None


def check_font(path):
    fs = fstype(path)
    if fs is None:
        verdict = "no OS/2 table: unknown"
    elif fs & 0x0002 and not fs & 0x000C:
        verdict = "RESTRICTED: cannot be embedded"
    elif fs & 0x0004 and not fs & 0x0008:
        verdict = "preview and print only: embedded copy is read-only"
    else:
        verdict = "installable or editable: can be embedded"
    print(f"{path}: fsType={fs} ({verdict})")


def self_test():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("ppt/", "")
        z.writestr("ppt/presentation.xml", '<p:presentation saveSubsetFonts="1"><p:embeddedFontLst><p:embeddedFont>'
                   '<p:font typeface="DM Sans"/></p:embeddedFont></p:embeddedFontLst></p:presentation>')
        z.writestr("ppt/slides/slide1.xml", '<a:latin typeface="DM Sans"/><a:latin typeface="Arial"/>'
                   '<a:latin typeface="+mn-lt"/><a:t>Lorem ipsum</a:t>')
        z.writestr("ppt/slides/slide2.xml", "<p:pic></p:pic>")
    with tempfile.NamedTemporaryFile(suffix=".pptx") as f:
        f.write(buf.getvalue())
        f.flush()
        issues = " | ".join(check_deck(f.name))
    assert "folder entries" in issues
    assert "'DM Sans'" in issues and "Arial" not in issues and "+mn-lt" not in issues
    assert "slide 1: template placeholder" in issues
    assert "slide 2: pictures" in issues
    font = struct.pack(">IHHHH", 0x10000, 1, 0, 0, 0) + struct.pack(">4sIII", b"OS/2", 0, 28, 10) + bytes(8) + b"\x00\x02"
    with tempfile.NamedTemporaryFile(suffix=".ttf") as f:
        f.write(font)
        f.flush()
        assert fstype(f.name) == 2
    print("\nself-test passed")


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)
    if args == ["--self-test"]:
        sys.exit(self_test())
    failed = False
    for a in args:
        if a.lower().endswith((".pptx", ".potx")):
            failed |= bool(check_deck(a))
        else:
            check_font(a)
    sys.exit(1 if failed else 0)
