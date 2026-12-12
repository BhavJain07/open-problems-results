"""Parse the Official Journal (CONVEX) XHTML of a delegated regulation replacing Annex I of
Regulation (EU) 2021/821 (e.g. 2026/2288, 2025/2003) and emit the Annex I units as JSON lines.

In this format every list item (and every Note) is a borderless <table> whose row has a label
cell and a body cell; entry headers are rows whose label cell is a control code ("3A001").
Data tables carry class "oj-table" and are kept as text.

Output records: {"entry", "pos", "labels", "text"}; pos is positional (language independent):
"3A001/1/10" = 10th list item (notes included) of the 1st list item of 3A001.

Usage: python3 -I parse_oj.py IN.html OUT.jsonl      (standard library only)
"""
import sys, re, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parse_eurlex import TreeBuilder, ENTRY_RE, CAT_RE
from facts import HOMO

BLOCK = {"p", "div", "td", "tr", "li", "table", "br"}


def plain(n):
    out = []

    def rec(x):
        if isinstance(x, str):
            out.append(x)
            return
        if x.tag in ("script", "style"):
            return
        if x.tag == "sup" or "oj-super" in x.attrs.get("class", ""):
            out.append("^(")
        elif x.tag == "sub" or "oj-sub" in x.attrs.get("class", ""):
            out.append("_(")
        for c in x.children:
            rec(c)
        if x.tag in ("sup", "sub") or "oj-super" in x.attrs.get("class", "") or "oj-sub" in x.attrs.get("class", ""):
            out.append(")")
        elif x.tag in BLOCK:
            out.append(" ")

    rec(n)
    return re.sub(r"\s+", " ", "".join(out)).strip()


def rows(table):
    res = []
    for ch in table.children:
        if isinstance(ch, str):
            continue
        if ch.tag == "tbody":
            res += [r for r in ch.children if not isinstance(r, str) and r.tag == "tr"]
        elif ch.tag == "tr":
            res.append(ch)
    return res


def main(inp, outp):
    tb = TreeBuilder()
    tb.feed(open(inp, encoding="utf-8").read())
    root = tb.root
    st = {"on": False, "entry": "PART_I", "stop": False}
    pieces = {}
    meta = {}
    order = []

    def emit(pos, labels, s):
        key = "/".join([st["entry"]] + pos)
        if key not in pieces:
            pieces[key] = []
            meta[key] = (st["entry"], labels)
            order.append(key)
        pieces[key].append(s)

    def walk(node, pos, labels, counter):
        for ch in node.children:
            if st["stop"]:
                return
            if isinstance(ch, str):
                if st["on"]:
                    emit(pos, labels, ch)
                continue
            c = ch.attrs.get("class", "") or ""
            if ch.tag == "p" and "oj-ti-grseq-1" in c:
                t = plain(ch)
                if not st["on"] and t.strip().upper().startswith(("PART I", "ČÁST I", "TEIL I")) is False and not st["on"]:
                    pass
                if not st["on"]:
                    st["on"] = True
                m = CAT_RE.search(t)
                m2 = re.match(r"^([0-9]) ?([A-EΑΒΕАВСЕ])([12])?(?![0-9A-Za-z])", t.strip())
                if m2:
                    st["entry"] = "%s%s_HEAD" % (m2.group(1), m2.group(2).translate(HOMO))
                    counter["k"] = 0
                    pos, labels = [], []
                elif m and int(m.group(1)) in (st.get("cat", -1), st.get("cat", -1) + 1):
                    st["cat"] = int(m.group(1))
                    st["entry"] = "CAT%s_HEAD" % m.group(1)
                    counter["k"] = 0
                    pos, labels = [], []
                emit(pos, labels, " " + t + " ")
                continue
            if not st["on"]:
                walk(ch, pos, labels, counter)
                continue
            if ch.tag in ("sup", "sub") or "oj-super" in c or "oj-sub" in c:
                emit(pos, labels, plain_inline(ch))
                continue
            if ch.tag == "table" and "oj-table" not in c:
                rs = rows(ch)
                handled = False
                for r in rs:
                    tds = [x for x in r.children if not isinstance(x, str) and x.tag == "td"]
                    if len(tds) >= 2:
                        lab = plain(tds[-2]).replace(" ", " ").strip()
                        body = tds[-1]
                        if len(lab) <= 40:
                            handled = True
                            m = ENTRY_RE.match(lab + " ")
                            if m and lab.rstrip(".") == m.group(1):
                                st["entry"] = m.group(1)
                                counter["k"] = 0
                                pos, labels = [], []
                                emit([], [], m.group(1) + " ")
                                walk(body, [], [], counter)
                                emit([], [], " ")
                            else:
                                counter["k"] += 1
                                npos = pos + [str(counter["k"])]
                                nlab = labels + [lab]
                                emit(npos, nlab, " ")
                                walk(body, npos, nlab, {"k": 0})
                                emit(npos, nlab, " ")
                            continue
                    walk(r, pos, labels, counter)
                continue
            if ch.tag == "table":
                emit(pos, labels, " " + plain(ch) + " ")
                continue
            walk(ch, pos, labels, counter)
            if ch.tag in BLOCK:
                emit(pos, labels, " ")

    def plain_inline(x):
        return plain(x)

    # Start: first oj-ti-grseq-1 title (PART I of Annex I).
    walk(root, [], [], {"k": 0})
    with open(outp, "w", encoding="utf-8") as f:
        for i, k in enumerate(order):
            txt = re.sub(r"\s+", " ", "".join(pieces[k])).strip()
            if not txt:
                continue
            e, labels = meta[k]
            f.write(json.dumps({"i": i, "entry": e, "pos": k, "labels": labels, "text": txt},
                               ensure_ascii=False) + "\n")
    print(inp, "units", len(order), "entries", len({meta[k][0] for k in order}), file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
