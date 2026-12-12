"""Parse an EUR-Lex HTML rendering of Regulation (EU) 2021/821 (consolidated) or of
Delegated Regulation 2025/2003 (OJ) and emit the units of Annex I as JSON lines.

A unit = (entry, positional path, label path, own text).
  entry      control code of the enclosing entry ("3A001"), or "CAT3_HEAD" for text that
             precedes the first entry of a category, or "PART_I" for Part I.
  pos        positional path: index of each nested list item among its siblings
             (language independent), e.g. "3A001/1/2" = 3A001.a.2.
  labels     the printed labels ("a.", "2.") in this language.
  text       own text (excluding nested list items). <sup>x</sup> -> ^(x), <sub>x</sub> -> _(x).

Usage: python3 -I parse_eurlex.py IN.html OUT.jsonl
Python standard library only.
"""
import sys, re, json
from html.parser import HTMLParser

VOID = {"br", "img", "meta", "link", "hr", "col", "input", "area", "base", "wbr", "source"}


class Node:
    __slots__ = ("tag", "attrs", "children", "parent")

    def __init__(self, tag, attrs, parent):
        self.tag = tag
        self.attrs = dict(attrs)
        self.children = []
        self.parent = parent

    def cls(self):
        return self.attrs.get("class", "") or ""


class TreeBuilder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("root", [], None)
        self.cur = self.root

    def handle_starttag(self, tag, attrs):
        n = Node(tag, attrs, self.cur)
        self.cur.children.append(n)
        if tag not in VOID:
            self.cur = n

    def handle_startendtag(self, tag, attrs):
        self.cur.children.append(Node(tag, attrs, self.cur))

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        n = self.cur
        while n is not None and n.tag != tag:
            n = n.parent
        if n is not None and n.parent is not None:
            self.cur = n.parent

    def handle_data(self, data):
        self.cur.children.append(data)


def text_of(node, skip_grid=False):
    out = []

    def rec(n):
        if isinstance(n, str):
            out.append(n)
            return
        if n.tag in ("script", "style"):
            return
        c = n.cls()
        if skip_grid and "grid-container" in c:
            return
        if n.tag == "sup":
            out.append("^(")
        elif n.tag == "sub":
            out.append("_(")
        elif n.tag in ("p", "div", "td", "tr", "br", "li"):
            out.append(" ")
        for ch in n.children:
            rec(ch)
        if n.tag in ("sup", "sub"):
            out.append(")")
        elif n.tag in ("p", "div", "td", "tr", "li"):
            out.append(" ")

    for ch in node.children:
        rec(ch)
    return re.sub(r"\s+", " ", "".join(out)).strip()


ENTRY_RE = re.compile(r"^([0-9][A-E][0-9]{3})\.?(?=[\s\u00a0])")
CAT_RE = re.compile(r"(?:^|\s)([0-9])\.?(?:\s|$)")


def find_all(n, pred, acc):
    if isinstance(n, str):
        return
    if pred(n):
        acc.append(n)
    for ch in n.children:
        find_all(ch, pred, acc)


def main(inp, outp):
    tb = TreeBuilder()
    tb.feed(open(inp, encoding="utf-8").read())
    root = tb.root
    # Document order list of level-1 titles: Annex I = from 1st to 23rd.
    titles = []
    find_all(root, lambda n: n.tag == "p" and "title-gr-seq-level-1" in n.cls(), titles)
    if len(titles) < 23:
        print("WARNING: only", len(titles), "level-1 titles", file=sys.stderr)
    start_node, end_node = titles[0], titles[22] if len(titles) > 22 else None

    state = {"on": False, "done": False, "entry": "PART_I"}
    units = []  # dicts
    seq = [0]

    def emit(pos, labels, text, kind):
        if text:
            units.append({"i": seq[0], "entry": state["entry"], "pos": pos, "labels": labels,
                          "kind": kind, "text": text})
            seq[0] += 1

    # Walk: own-text gathering. ctx = (pos list, labels list) of the enclosing list item.
    def walk(node, pos, labels, counter):
        """counter: dict holding sibling index for list items at this level."""
        for ch in node.children:
            if state["done"]:
                return
            if isinstance(ch, str):
                if state["on"] and ch.strip():
                    emit("/".join([state["entry"]] + pos), labels, re.sub(r"\s+", " ", ch).strip(), "txt")
                continue
            if ch is end_node:
                state["done"] = True
                return
            if ch is start_node:
                state["on"] = True
            c = ch.cls()
            if not state["on"]:
                walk(ch, pos, labels, counter)
                continue
            if ch.tag == "p" and "title-gr-seq-level-1" in c:
                t = text_of(ch)
                m = CAT_RE.search(t)
                if m and t.strip() != "":
                    state["entry"] = "CAT%s_HEAD" % m.group(1)
                    counter["k"] = 0
                emit("/".join([state["entry"]]), [], t, "title")
                continue
            if "grid-container" in c and "grid-list" in c:
                cols = [x for x in ch.children if not isinstance(x, str)]
                lab = ""
                body = None
                for x in cols:
                    if "grid-list-column-1" in x.cls():
                        lab = text_of(x).replace(" ", " ").strip()
                    elif "grid-list-column-2" in x.cls():
                        body = x
                counter["k"] += 1
                npos = pos + [str(counter["k"])]
                nlab = labels + [lab]
                if body is not None:
                    sub = {"k": 0}
                    own = text_of(body, skip_grid=True)
                    emit("/".join([state["entry"]] + npos), nlab, own, "item")
                    walk_items(body, npos, nlab, sub)
                continue
            # entry header?
            if ch.tag in ("p", "div"):
                t = text_of(ch, skip_grid=True)
                m = ENTRY_RE.match(t.replace(" ", " ") + " ")
                if m and not any((not isinstance(x, str)) and "grid-container" in x.cls() for x in ch.children):
                    state["entry"] = m.group(1)
                    counter["k"] = 0
                    emit(state["entry"], [], t, "head")
                    continue
                if ch.tag == "p" or not any((not isinstance(x, str)) and
                                            ("grid-container" in x.cls() or x.tag in ("div", "table"))
                                            for x in ch.children):
                    emit("/".join([state["entry"]] + pos), labels, t, "txt")
                    continue
            if ch.tag == "table":
                emit("/".join([state["entry"]] + pos), labels, text_of(ch), "table")
                continue
            walk(ch, pos, labels, counter)

    def walk_items(body, pos, labels, counter):
        # only descend into nested list items (own text already emitted)
        for ch in body.children:
            if isinstance(ch, str):
                continue
            c = ch.cls()
            if "grid-container" in c and "grid-list" in c:
                walk_one(ch, pos, labels, counter)
            elif ch.tag in ("div",) and any((not isinstance(x, str)) and "grid-container" in x.cls()
                                             for x in iter_desc(ch)):
                walk_items(ch, pos, labels, counter)

    def walk_one(ch, pos, labels, counter):
        cols = [x for x in ch.children if not isinstance(x, str)]
        lab, body = "", None
        for x in cols:
            if "grid-list-column-1" in x.cls():
                lab = text_of(x).replace(" ", " ").strip()
            elif "grid-list-column-2" in x.cls():
                body = x
        counter["k"] += 1
        npos = pos + [str(counter["k"])]
        nlab = labels + [lab]
        if body is not None:
            emit("/".join([state["entry"]] + npos), nlab, text_of(body, skip_grid=True), "item")
            walk_items(body, npos, nlab, {"k": 0})

    def iter_desc(n):
        for ch in n.children:
            if isinstance(ch, str):
                continue
            yield ch
            yield from iter_desc(ch)

    walk(root, [], [], {"k": 0})
    # merge units with identical pos (consecutive text fragments) preserving order
    merged = {}
    order = []
    for u in units:
        key = u["pos"]
        if key not in merged:
            merged[key] = {"entry": u["entry"], "pos": key, "labels": u["labels"], "text": u["text"],
                           "i": u["i"]}
            order.append(key)
        else:
            merged[key]["text"] += " " + u["text"]
    with open(outp, "w", encoding="utf-8") as f:
        for k in order:
            f.write(json.dumps(merged[k], ensure_ascii=False) + "\n")
    ents = {merged[k]["entry"] for k in order}
    print(inp, "units", len(order), "entries", len(ents), file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
