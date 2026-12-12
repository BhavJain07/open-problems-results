"""Confirmed findings (hand-read in both/all versions; see work/readings.md). For each:
emit EN dotted label, EN and L text (2026/2288), and whether the L passage already existed in
the 2026-09-21 consolidation (2025/2003 as corrected). Writes work/findings.json."""
import json, re
F = [
 # id, class, lang(s), pos, L snippet that evidences the error (must occur in the L text), short effect
 ("N1","number","BG","0B001/3/4","1 сm","leak-rate threshold 1 cm3/min instead of 1 000 cm3/min"),
 ("N2","number","BG","1C001/3","2 nm","upper wavelength bound 2 nm instead of 2 000 nm (empty range)"),
 ("N3","number","BG","8E002/3/4/2","над 500 t","displacement threshold 500 t instead of 1 500 t"),
 ("N4","number","CS","2B201/8/1","6 μm","positioning accuracy 6 um instead of 4 um"),
 ("N5","number","CS","5A002/2/8/7","16 nebo méně","decontrol limited to 16 users instead of 32"),
 ("N6","number/isotope","ES","3C507/2","germanio72","Ge-74 replaced by duplicate Ge-72 (also 3C508.b, 3C509.b)"),
 ("N7","omitted item","LV","1C350/95","1C350.2.,.6.,.7.,.8.,.10.","Note 3 omits 1C350.9 and 1C350.51"),
 ("N8","omitted item","BG","1C107/1/1","При машинна обработка","cylinder product (a.1) dropped"),
 ("C1","comparator","NL","2B510/2/2","groter dan 100 Pa",">= 100 Pa instead of <= 100 Pa (regression of 2026/1405 fix)"),
 ("C2","comparator","EL","2B510/2/2","μεγαλύτερου από 100 Pa","same"),
 ("C3","comparator","SL","2B510/2/2","100 Pa ali več","same"),
 ("C4","comparator","DA","1C001/4","mere end 100 ohm","sheet resistivity more than 100 instead of less than 100"),
 ("C5","comparator","EL","1C003/1","0,05 mm και άνω","thickness 0,05 mm and above instead of or less"),
 ("C6","comparator","ET","2B230/2","kuni 60 %","nickel up to 60 % instead of more than 60 %"),
 ("C7","comparator","GA","5A001/1/4","faoi bhun 397 K","below 397 K instead of above"),
 ("C8","comparator","SK","6A004/3/1","viac ako 20 %","more than 20 % instead of less than 20 %"),
 ("C9","comparator","DA","6A005/10/1/6/1","mindst 1 570 nm","at least 1 570 nm instead of at most"),
 ("C10","comparator","NL","1B001/3","ten hoogste 25,4 mm","tape width at most 25,4 mm instead of greater than 25,4 mm"),
 ("C11","comparator","MT","6A005/7/10","inqas minn 2 100 nm","wavelength less than 2 100 nm instead of exceeding"),
 ("C12","comparator","SK","1C010/6/3/4","nad 2 043 K","decontrol: above 2 043 K instead of lower than"),
 ("C13","comparator","SK","6A001/1/1/2/2/2/3/1","nad 350 kHz","above 350 kHz instead of below"),
 ("C14","comparator","SK","6A001/1/2/8/4","nad 20 kHz","above 20 kHz instead of below"),
 ("C15","comparator","FI","6A001/1/1/4/4","yli 10 kHz","above 10 kHz instead of below"),
 ("C16","comparator","HR","6A004/6/1","1 kHz ili manja","frame rate <= 1 kHz instead of >= 1 kHz"),
 ("C17","comparator","MT","6A004/6/1","1 kHz jew inqas","same"),
 ("C18","comparator","GA","6A005/7/1","ar lú í ná 1 W","output power less than 1 W instead of exceeding"),
 ("C19","comparator","DA","6A005/10/1/9/3/2","mindre end 10 W","power less than 10 W instead of greater"),
 ("C20","comparator","MT","6A005/10/1/9/3/2","inqas minn 10 W","same"),
 ("C21","comparator","GA","6A008/13/2/1/2","ar lú é ná 30 ns","pulse width less than 30 ns instead of greater (decontrol note)"),
 ("C22","comparator","ET","6A005/9/1/3/1","üle 20 W","peak power above 20 W instead of less (decontrol note)"),
 ("C23","range","CS","9B106/1/1/2","od 223 K","'from below 223 K to above 398 K' reduced to 'from 223 K to 398 K'"),
 ("R1","xref","PL","4D004/1","Pozycja 4A004 nie obejmuje","4D004 decontrol note attached to 4A004"),
 ("R2","xref","GA","6A005/6","Ní rialaítear le 6A001","6A005 decontrol note attached to 6A001"),
 ("R3","xref","IT","7D004/8","7E004 non sottopone","7D004 note attached to 7E004"),
 ("R4","xref","LT","7D004/8","7E004 netaikomas","same"),
 ("R5","xref","ET","7E004/2/9","Punkt 7D004.b. ei hõlma","7E004.b note attached to 7D004.b"),
 ("R6","xref","GA","7E004/2/9","Ní rialaítear le 7D004","same (to 7D004)"),
 ("R7","xref","HU","5E002/1/2","5D002.c.3.b. vagy 5D002.c.3.b.","5D002.a.3.b dropped (duplicate c.3.b)"),
 ("R8","xref","LV","6A002/2/2/4/3/1","6A002.a.2.b.3.","note for a.2.c.3 points to a.2.b.3"),
 ("R9","xref","LV","6A003/3/2/2/2","6A004.a. pozīcijā","6A004.d replaced by 6A004.a"),
 ("R10","xref","PT","3B001/8","ou 3A001.a.16","3A501.a.16 replaced by nonexistent 3A001.a.16 (also 3B001.j)"),
 ("R11","xref","EL","9B002/2","9A003.θ","9E003.i replaced by nonexistent 9A003.i (also 9D004)"),
 ("R12","xref","EL","9A004/5","6A008.κβ","6A008.l replaced by nonexistent 6A008.v"),
 ("R13","xref","ET","1C010/7/1/2","1C008.b","1C008.d-f widened to 1C008.b-f"),
 ("R14","xref","FR","1C010/7/1/2","1C008.b à","same"),
 ("R15","xref","GA","6A005/8/2/2/1","6A005.a.2.","6A005.b.2.b note attached to 6A005.a.2"),
 ("R16","xref","SL","2B201/7/4","2B201.b","2B201.a note attached to 2B201.b"),
 ("R17","xref","FR","2B201/7/4","2B201.b","same"),
]
def load(tag, L):
    return {json.loads(l)["pos"]: json.loads(l) for l in open("work/%s_%s.jsonl" % (tag, L), encoding="utf-8")}
def dotted(u):
    labs = [re.sub(r"[.)(\s]", "", x) for x in u["labels"]]
    keep = [x for x in labs if re.fullmatch(r"[a-z]{1,2}|[0-9]{1,2}", x)]
    note = [x for x in u["labels"] if not re.fullmatch(r"[a-z]{1,2}|[0-9]{1,2}", re.sub(r"[.)(\s]", "", x))]
    s = ".".join([u["entry"]] + keep)
    return s + ((" [" + ", ".join(note) + "]") if note else "")
EN = load("r2288", "EN")
cache = {}
out = []
for fid, cls, L, pos, snip, eff in F:
    for T in ("r2288", "cons"):
        if (T, L) not in cache:
            cache[(T, L)] = load(T, L)
    new = cache[("r2288", L)].get(pos, {}).get("text", "")
    ok = snip in new
    if ("cons", "EN") not in cache:
        cache[("cons", "EN")] = load("cons", "EN")
    oe = [p for p, u in cache[("cons", "EN")].items() if u["entry"] == EN[pos]["entry"] and u["text"] == EN[pos]["text"]]
    opos = oe[0] if oe else pos
    oldt = cache[("cons", L)].get(opos, {}).get("text", "")
    old_hit = snip in oldt
    if not oe:
        old_hit = any(snip in u["text"] for u in cache[("cons", L)].values() if u["entry"] == EN[pos]["entry"])
    if not old_hit:
        print("   old %s [%s]: %s" % (L, opos, oldt[:160]))
    out.append({"id": fid, "class": cls, "lang": L, "pos": pos, "label": dotted(EN[pos]),
                "en": EN[pos]["text"], "l": new, "snippet": snip, "snippet_in_2026_2288": ok,
                "in_2025_2003_consolidated": bool(old_hit), "effect": eff})
    print(fid, L, dotted(EN[pos]), "OK" if ok else "SNIPPET-MISSING", "pre-existing" if old_hit else "NEW-in-2026/2288")
json.dump(out, open("work/findings.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
