"""Thin wrapper around the liblouis python bindings (3.40.0 built locally)."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("LOUIS_TABLEPATH", os.path.join(ROOT, "louis-install/share/liblouis/tables"))
import louis  # noqa: E402

G2 = ["unicode-without-blank.dis", "en-ueb-g2.ctb"]
G1 = ["unicode-without-blank.dis", "en-ueb-g1.ctb"]

def fwd(s, table=G2):
    return louis.translateString(table, s)

def back(b, table=G2):
    return louis.backTranslateString(table, b)

def version():
    return louis.version()
