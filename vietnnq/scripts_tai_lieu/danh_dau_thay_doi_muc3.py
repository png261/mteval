# Mark what changed in Section III between the group's PDF (old) and the revised PDF (new).
# Run from C:\IT5440\NewProject (needs PyMuPDF: pip install pymupdf), after rebuilding the revised PDF:
#   python -I docs\danh_dau_thay_doi_muc3.py main.pdf MTEval_main_sua_Muc_III_06-12-2026.pdf
#       MTEval_main_sua_Muc_III_06-12-2026_TO_VANG_CHO_SUA.pdf main_06-12-2026_GACH_DO_CHO_BO.pdf
#       docs\danh_dau_thay_doi_muc3.json
# New PDF: changed or new words highlighted (popup = the old words), a thin red bar where letters were removed.
# Old PDF: removed or replaced words struck out in red (popup = the new words), a thin blue bar where letters were added.
# Section III is split into three streams compared separately: body text (with headings and TODOs), Table III (caption,
# cells, note) and Figure 1 (labels and caption). The comparison is per character with all spaces left out (the two
# PDFs come from pdfLaTeX and XeTeX and space letters differently), then a whole word is marked when any of its
# characters changed.
import sys, re, json, difflib, unicodedata, collections, pymupdf

OLD, NEW, OUT_NEW, OUT_OLD, REPORT = sys.argv[1:6]
FONT = "C:/Windows/Fonts/arial.ttf"
GREY = 0x4C4D4C
WHO = "Bản sửa Mục III (06/12)"
QUOTES = str.maketrans({"“": '"', "”": '"', "„": '"', "‘": "'", "’": "'"})
RED, BLUE = (0.85, 0, 0), (0, 0.35, 0.85)


def words(doc):
    """Words of the whole document; a word ends at a space, at a gap wider than 0.25 em, at a font-size jump or a line end."""
    out = []
    for pno, page in enumerate(doc):
        for bi, b in enumerate(page.get_text("rawdict")["blocks"]):
            if b["type"] != 0:
                continue
            for li, l in enumerate(b["lines"]):
                cur, prev_x1, prev_size, prev_color = None, None, None, None
                for s in l["spans"]:
                    for ch in s["chars"]:
                        c = ch["c"]
                        x0, y0, x1, y1 = ch["bbox"]
                        if c.isspace():
                            cur, prev_x1 = None, x1
                            continue
                        if (cur is None or (prev_x1 is not None and x0 - prev_x1 > 0.25 * s["size"])
                                or (prev_size and abs(s["size"] - prev_size) > 0.2 * prev_size)
                                or (prev_color is not None and s["color"] != prev_color)):   # e.g. "riêng" + red TODO
                            cur = dict(t="", page=pno, block=(pno, bi), line=(pno, bi, li), size=s["size"],
                                       color=s["color"], rects=[])
                            out.append(cur)
                        cur["t"] += c
                        cur["rects"].append(pymupdf.Rect(ch["bbox"]))
                        prev_x1, prev_size, prev_color = x1, s["size"], s["color"]
    for w in out:
        w["t"] = unicodedata.normalize("NFKC", w["t"])
        r = pymupdf.Rect(w["rects"][0])
        for q in w["rects"][1:]:
            r |= q
        w["r"] = r
    return out


def blocks_of(ws, width):
    B = collections.OrderedDict()
    for w in ws:
        b = B.setdefault(w["block"], dict(id=w["block"], page=w["page"], words=[], r=pymupdf.Rect(w["r"]),
                                          size=collections.Counter(), color=collections.Counter()))
        b["words"].append(w)
        b["r"] |= w["r"]
        b["size"][round(w["size"], 1)] += len(w["t"])
        b["color"][w["color"]] += len(w["t"])
    for b in B.values():
        b["text"] = " ".join(w["t"] for w in b["words"])
        b["col"] = 0 if b["r"].x0 < width / 2 - 10 else 1
        b["key"] = (b["page"], b["col"], b["r"].y0, b["r"].x0)
        b["bodysize"] = b["size"].most_common(1)[0][0] >= 9.5
    return list(B.values())


def one(blocks, pred, what):
    hit = [b for b in blocks if pred(b)]
    assert len(hit) == 1, f"{what}: {len(hit)} blocks: {[b['text'][:40] for b in hit]}"
    return hit[0]


def streams(doc):
    ws = words(doc)
    B = blocks_of(ws, doc[0].rect.width)
    h3 = one(B, lambda b: re.match(r"^III\. ", b["text"]) and "MTE" in b["text"], "heading III")
    h4 = one(B, lambda b: re.match(r"^IV\. ", b["text"]), "heading IV")
    figcap = one(B, lambda b: re.match(r"^Hình 1\.", b["text"]), "caption of Figure 1")
    t2cap = one(B, lambda b: re.match(r"^Bảng II\s", b["text"]), "caption of Table II")
    t2end = min([b for b in B if "Test Set Diameter" in b["text"] and b["page"] == t2cap["page"]
                 and b["r"].y0 > t2cap["r"].y0], key=lambda b: b["r"].y0)
    t3cap = one(B, lambda b: re.match(r"^Bảng III\s", b["text"]), "caption of Table III")
    insec = lambda b: h3["key"] <= b["key"] < h4["key"]
    fig = [b for b in B if b["page"] == figcap["page"] and b["col"] == 1 and b["r"].y1 <= figcap["r"].y1 + 1]
    tab2 = [b for b in B if b["page"] == t2end["page"] and b["r"].y0 >= t2cap["r"].y0 - 1
            and b["r"].y1 <= t2end["r"].y1 + 1]
    col3 = sorted([b for b in B if b["page"] == t3cap["page"] and b["col"] == t3cap["col"]
                   and b["r"].y0 >= t3cap["r"].y0 - 1], key=lambda b: b["r"].y0)
    tab3 = []
    for b in col3:
        if b["bodysize"]:
            break
        tab3.append(b)
    skip = {id(b) for b in fig + tab2 + tab3}
    body = sorted([b for b in B if insec(b) and id(b) not in skip and b["color"].most_common(1)[0][0] != GREY],
                  key=lambda b: b["key"])
    rows = []   # Figure 1: rows of boxes (centres within 10 pt), left to right
    for b in sorted(fig, key=lambda b: (b["r"].y0 + b["r"].y1) / 2):
        yc = (b["r"].y0 + b["r"].y1) / 2
        if rows and yc - rows[-1][0] <= 10:
            rows[-1][1].append(b)
        else:
            rows.append([yc, [b]])
    fig = [b for _, bs in rows for b in sorted(bs, key=lambda b: b["r"].x0)]
    tab3 = sorted(tab3, key=lambda b: b["r"].y0)
    flat = lambda bs: [w for b in bs for w in b["words"]]
    tab2ids = {id(x) for x in tab2}
    outside = [b for b in B if not insec(b) or id(b) in tab2ids]
    outside.sort(key=lambda b: b["key"])
    order = {k: [b["text"][:60] for b in v] for k, v in dict(body=body, tab3=tab3, fig=fig).items()}
    return dict(body=flat(body), tab3=flat(tab3), fig=flat(fig)), outside, order


def chars(ws):
    s, idx = [], []
    for k, w in enumerate(ws):
        for c in w["t"].translate(QUOTES):
            s.append(c)
            idx.append(k)
    return s, idx


def slide(segs, A, B, Ai, Bi):
    """Move every pure removal or addition along the text, where the letters allow, so that it starts and ends at word
    boundaries ("dạ|ngtươngđươ|ng" and "dạng|tươngđương|" remove the same letters)."""
    bound = lambda idx, p: p <= 0 or p >= len(idx) or idx[p - 1] != idx[p]
    for k in range(1, len(segs) - 1):
        kind, i1, i2, j1, j2 = segs[k]
        P, N = segs[k - 1], segs[k + 1]
        if kind != "ch" or P[0] != "eq" or N[0] != "eq":
            continue
        if j1 == j2 and i2 > i1:
            X, idx, oidx, a, b, pos, lo, hi = A, Ai, Bi, i1, i2, j1, P[1], N[2]
        elif i1 == i2 and j2 > j1:
            X, idx, oidx, a, b, pos, lo, hi = B, Bi, Ai, j1, j2, i1, P[3], N[4]
        else:
            continue
        cands, s = [0], 0
        while a + s - 1 >= lo and X[a + s - 1] == X[b + s - 1]:
            s -= 1
            cands.append(s)
        s = 0
        while b + s < hi and X[a + s] == X[b + s]:
            s += 1
            cands.append(s)
        score = lambda s: 2 * bound(idx, a + s) + 2 * bound(idx, b + s) + bound(oidx, pos + s)
        s = max(cands, key=lambda s: (score(s), -abs(s)))
        if s:
            segs[k] = ["ch", i1 + s, i2 + s, j1 + s, j2 + s]
            P[2] += s
            P[4] += s
            N[1] += s
            N[3] += s
    return [x for x in segs if x[0] == "ch" or x[2] > x[1]]


def diff(A, B, Ai, Bi, cap=6):
    segs = [["eq" if op == "equal" else "ch", i1, i2, j1, j2]
            for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes()]

    def merge(ss):
        out = []
        for s in ss:
            if out and out[-1][0] == "ch" and s[0] == "ch":
                out[-1][2], out[-1][4] = s[2], s[4]
            else:
                out.append(list(s))
        return out

    segs = merge(slide(merge(segs), A, B, Ai, Bi))
    changed = True
    while changed:   # clean-up: a short equal run (<= cap letters, e.g. "và") between two longer edits joins them
        changed = False
        for k in range(1, len(segs) - 1):
            e, p, n = segs[k], segs[k - 1], segs[k + 1]
            if e[0] == "eq" and p[0] == "ch" and n[0] == "ch":
                le = e[2] - e[1]
                if le <= cap and le <= max(p[2] - p[1], p[4] - p[3]) and le <= max(n[2] - n[1], n[4] - n[3]):
                    e[0] = "ch"
                    segs = merge(segs)
                    changed = True
                    break
    return merge(slide(segs, A, B, Ai, Bi))


def counterpart(segs, s, e, side):
    """Character range on the other side that lines up with [s, e) on this side (side 1 = old, 2 = new)."""
    lo = hi = None
    for kind, i1, i2, j1, j2 in segs:
        x1, x2, y1, y2 = (i1, i2, j1, j2) if side == 1 else (j1, j2, i1, i2)
        if kind == "eq":
            a, b = max(s, x1), min(e, x2)
            if a >= b:
                continue
            r = (y1 + a - x1, y1 + b - x1)
        elif (x1 < e and x2 > s) or (x1 == x2 and s <= x1 <= e):
            r = (y1, y2)
        else:
            continue
        if r[0] < r[1]:
            lo = r[0] if lo is None else min(lo, r[0])
            hi = r[1] if hi is None else max(hi, r[1])
    return lo, hi


def runs(marked):
    out = []
    for k in sorted(marked):
        if out and k == out[-1][1] + 1:
            out[-1][1] = k
        else:
            out.append([k, k])
    return out


def line_rects(ws):
    per_page, run = collections.defaultdict(list), None
    for w in ws:
        if run and run["line"] == w["line"]:
            run["r"] |= w["r"]
        else:
            run = dict(line=w["line"], r=pymupdf.Rect(w["r"]))
            per_page[w["page"]].append(run)
    return {p: [x["r"] for x in rs] for p, rs in per_page.items()}


def text(ws, n=700):
    s = " ".join(w["t"] for w in ws)
    return s if len(s) <= n else s[:n] + " …"


def words_in(ws, idx, lo, hi):
    if lo is None:
        return []
    keep = sorted(set(idx[lo:hi]))
    return [ws[k] for k in keep]


def gap_at(ws, idx, first, p):
    """The word and x position of the point between characters p-1 and p of a stream (inside a word or between two)."""
    if 0 < p < len(idx) and idx[p - 1] == idx[p]:          # inside a word, e.g. "riêng|." or "0.34|)"
        w = ws[idx[p]]
        off, t = p - first[idx[p]], w["t"].translate(QUOTES)
        x = w["rects"][off].x0 if len(w["rects"]) == len(t) else w["r"].x0 + w["r"].width * off / len(t)
        return w, x
    if p > 0:
        w = ws[idx[p - 1]]
        nxt = ws[idx[p]] if p < len(idx) else None
        if nxt is not None and nxt["line"] == w["line"]:
            return w, (w["r"].x1 + nxt["r"].x0) / 2
        return w, w["r"].x1 + 1.3
    return ws[idx[0]], ws[idx[0]]["r"].x0 - 1.3


def exact(ws, idx, first, i1, i2):
    """The characters i1..i2 of a stream as text: whole words joined by spaces, partial words cut to the changed part."""
    parts = []
    for k in sorted(set(idx[i1:i2])):
        t = ws[k]["t"].translate(QUOTES)
        a, b = max(i1, first[k]), min(i2, first[k] + len(t))
        parts.append(t[a - first[k]:b - first[k]])
    return " ".join(parts)


def caret(page, w, x, content, color):
    """A thin vertical bar at x on the line of word w (like a text cursor), with the words as its popup."""
    r = w["r"]
    a = page.add_rect_annot(pymupdf.Rect(x - 0.6, r.y0 - 0.3, x + 0.6, r.y1 + 0.3))
    a.set_border(width=0)
    a.set_info(title=WHO, content=content)
    a.set_colors(stroke=color, fill=color)
    a.update()


def legend(page, lines, size=7.0):
    font = pymupdf.Font(fontfile=FONT)
    width = 563 - 49 - 8
    n = sum(int(font.text_length(s, fontsize=size) // width) + 1 for s in lines)
    rect = pymupdf.Rect(49, 8, 563, 8 + n * size * 1.2 + 6)
    assert rect.y1 < 48, f"legend too tall: {rect}"
    page.draw_rect(rect, color=(0.55, 0.55, 0.55), fill=(1, 1, 0.9), width=0.4)
    rc = page.insert_textbox(rect + (4, 2.5, -4, 0), "\n".join(lines), fontsize=size, fontname="arialvn",
                             fontfile=FONT, color=(0, 0, 0))
    assert rc >= 0, f"legend does not fit ({rc})"


def references(doc):
    """[n] -> first words of the entry, from the reference list at the end."""
    ws = words(doc)
    B = sorted(blocks_of(ws, doc[0].rect.width), key=lambda b: b["key"])
    start = [i for i, b in enumerate(B) if "THAMKHẢO" in b["text"].replace(" ", "").upper()]
    assert start, "no reference heading"
    refs = {}
    for b in B[start[-1] + 1:]:
        lines = collections.OrderedDict()
        for w in b["words"]:
            lines.setdefault(w["line"], []).append(w["t"])
        for ts in lines.values():
            m = re.match(r"^\[(\d+)\]$", ts[0])
            if m:
                refs[int(m.group(1))] = " ".join(ts[1:5])
    return refs


old, new = pymupdf.open(OLD), pymupdf.open(NEW)
PO, PN = list(old), list(new)   # one page object per page, kept alive while annotating
SO, outside_old, order_old = streams(old)
SN, outside_new, order_new = streams(new)
report = dict(order_old=order_old, order_new=order_new, streams={})
for name in ("body", "tab3", "fig"):
    a, b = SO[name], SN[name]
    A, Ai = chars(a)
    Bc, Bi = chars(b)
    segs = diff(A, Bc, Ai, Bi)
    mark_a, mark_b, gaps_a, gaps_b = set(), set(), [], []
    for kind, i1, i2, j1, j2 in segs:
        if kind != "ch":
            continue
        mark_a.update(Ai[i1:i2])
        mark_b.update(Bi[j1:j2])
        if j1 == j2:       # removed only: a bar in the new PDF, also inside a word
            gaps_b.append((i1, i2, j1))
        if i1 == i2:       # added only: a bar in the old PDF, also inside a word
            gaps_a.append((j1, j2, i1))
    firstA, firstB = {}, {}
    for k, wi in enumerate(Ai):
        firstA.setdefault(wi, k)
    for k, wi in enumerate(Bi):
        firstB.setdefault(wi, k)
    first_char = lambda idx, k: (firstA if idx is Ai else firstB)[k]
    last_char = lambda idx, k: len(idx) - 1 - idx[::-1].index(k)
    rep = dict(old_words=len(a), new_words=len(b), old_marked=len(mark_a), new_marked=len(mark_b), new=[], old=[])
    for k0, k1 in runs(mark_b):
        s, e = first_char(Bi, k0), last_char(Bi, k1) + 1
        ow = words_in(a, Ai, *counterpart(segs, s, e, 2))
        nw = b[k0:k1 + 1]
        rep["new"].append(dict(new=text(nw, 10_000), old=text(ow, 10_000)))
        for p, rs in line_rects(nw).items():
            h = PN[p].add_highlight_annot(quads=[r.quad for r in rs])
            h.set_info(title=WHO, content=("Thay cho: " + text(ow)) if ow else "Thêm mới.")
            h.update()
    for i1, i2, j1 in gaps_b:
        if (j1 > 0 and Bi[j1 - 1] in mark_b) or (j1 < len(Bi) and Bi[j1] in mark_b):
            continue       # next to a highlighted word: its popup already shows the removed words
        gone = exact(a, Ai, firstA, i1, i2)
        w, x = gap_at(b, Bi, firstB, j1)
        caret(PN[w["page"]], w, x, "Đã bỏ: " + gone, RED)
        rep["new"].append(dict(new="", old=gone))
    for k0, k1 in runs(mark_a):
        s, e = first_char(Ai, k0), last_char(Ai, k1) + 1
        nw = words_in(b, Bi, *counterpart(segs, s, e, 1))
        ow = a[k0:k1 + 1]
        rep["old"].append(dict(old=text(ow, 10_000), new=text(nw, 10_000)))
        for p, rs in line_rects(ow).items():
            st = PO[p].add_strikeout_annot(quads=[r.quad for r in rs])
            st.set_info(title=WHO, content=("Thay bằng: " + text(nw)) if nw else "Đã bỏ.")
            st.set_colors(stroke=RED)
            st.update()
    for j1, j2, i1 in gaps_a:
        if (i1 > 0 and Ai[i1 - 1] in mark_a) or (i1 < len(Ai) and Ai[i1] in mark_a):
            continue
        added = exact(b, Bi, firstB, j1, j2)
        w, x = gap_at(a, Ai, firstA, i1)
        caret(PO[w["page"]], w, x, "Thêm: " + added, BLUE)
        rep["old"].append(dict(old="", new=added))
    report["streams"][name] = rep

# outside Section III (Table II counted as outside): the same characters, and the same reference list
co = collections.Counter(c for b in outside_old for w in b["words"] for c in w["t"].translate(QUOTES))
cn = collections.Counter(c for b in outside_new for w in b["words"] for c in w["t"].translate(QUOTES))
report["outside_chars_only_old"] = sorted((co - cn).items())
report["outside_chars_only_new"] = sorted((cn - co).items())
ro, rn = references(old), references(new)
report["references_differ"] = {k: [ro.get(k), rn.get(k)] for k in sorted(set(ro) | set(rn)) if ro.get(k) != rn.get(k)}
report["references_count"] = [len(ro), len(rn)]

legend(PN[SN["body"][0]["page"]], [
    "Đánh dấu so với main.pdf ngày 06/12: chỉ Mục III thay đổi (kể cả Bảng III và Hình 1), các mục khác giữ nguyên.",
    "Tô vàng: chữ mới hoặc đã sửa (rê chuột vào để xem chữ cũ). Vạch đỏ đứng giữa hai chữ: chỗ đã bỏ chữ (rê chuột vào để xem).",
    "Số màu đỏ không tô vàng: số cũ giữ nguyên, chỉ đánh dấu là chưa xác nhận. Bản không đánh dấu: MTEval_main_sua_Muc_III_06-12-2026.pdf.",
])
legend(PO[SO["body"][0]["page"]], [
    "Bản 06/12 của nhóm (main.pdf), đánh dấu những gì bản sửa đã đổi trong Mục III.",
    "Gạch đỏ: chữ đã bỏ hoặc đã thay (rê chuột vào để xem chữ mới). Vạch xanh đứng giữa hai chữ: chỗ bản sửa thêm chữ (rê chuột vào để xem).",
])
for doc in (new, old):
    doc.subset_fonts()   # only the letters of the legend, not the whole Arial font
new.save(OUT_NEW, garbage=3, deflate=True)
old.save(OUT_OLD, garbage=3, deflate=True)
json.dump(report, open(REPORT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for name, rep in report["streams"].items():
    print(f"{name}: old {rep['old_marked']}/{rep['old_words']} words marked, new {rep['new_marked']}/{rep['new_words']}; "
          f"{len(rep['new'])} marks in new, {len(rep['old'])} in old")
print("outside Section III, characters only in old:", report["outside_chars_only_old"])
print("outside Section III, characters only in new:", report["outside_chars_only_new"])
print("references:", report["references_count"], "differ:", report["references_differ"])
