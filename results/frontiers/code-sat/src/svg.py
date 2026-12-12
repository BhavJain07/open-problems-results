"""Dimensioned SVG drawings of the witnesses (1 in = 4 px; y axis drawn upward)."""
import os
S = 4
OUT = os.path.join(os.path.dirname(__file__), "..", "figs")

def _rgb(h):
    h = h.lstrip("#")
    if len(h) == 3: h = "".join(c * 2 for c in h)
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return "{rgb,255:red,%d;green,%d;blue,%d}" % (r, g, b)

class Fig:
    def __init__(self, W, D, title, pad=60):
        self.W, self.D, self.pad, self.items = W, D, pad, []
        self.title = title
        self.tk = []
    def X(self, x): return self.pad + x * S
    def Y(self, y): return self.pad + (self.D - y) * S
    def rect(self, x0, x1, y0, y1, fill="none", stroke="#000", sw=1.5, dash=None, op=1.0, label=None, lpos=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.items.append(f'<rect x="{self.X(x0)}" y="{self.Y(y1)}" width="{(x1-x0)*S}" height="{(y1-y0)*S}" '
                          f'fill="{fill}" fill-opacity="{op}" stroke="{stroke}" stroke-width="{sw}"{d}/>')
        opts = [f"draw={_rgb(stroke)}" if stroke != "none" and sw > 0 else "draw=none", f"line width={sw*0.4}pt"]
        if fill != "none": opts += [f"fill={_rgb(fill)}", f"fill opacity={op}"]
        if dash: opts.append("dashed")
        self.tk.append(f"\\path[{','.join(opts)}] ({x0},{y0}) rectangle ({x1},{y1});")
        if label:
            lx, ly = lpos if lpos else ((x0 + x1) / 2, (y0 + y1) / 2)
            self.text(lx, ly, label)
    def circle(self, cx, cy, r, **kw):
        self.items.append(f'<circle cx="{self.X(cx)}" cy="{self.Y(cy)}" r="{r*S}" fill="none" stroke="{kw.get("stroke","#2a6")}" stroke-width="1.5" stroke-dasharray="6 3"/>')
        self.tk.append(f"\\draw[draw={_rgb(kw.get('stroke','#2a6'))},dashed,line width=0.6pt] ({cx},{cy}) circle ({r});")
    def arc(self, hx, hy, L, a0, a1, stroke="#555"):
        import math
        p0 = (self.X(hx + L * math.cos(a0)), self.Y(hy + L * math.sin(a0)))
        p1 = (self.X(hx + L * math.cos(a1)), self.Y(hy + L * math.sin(a1)))
        sweep = 0 if a1 > a0 else 1
        self.items.append(f'<path d="M {self.X(hx)} {self.Y(hy)} L {p0[0]} {p0[1]} A {L*S} {L*S} 0 0 {sweep} {p1[0]} {p1[1]} Z" fill="none" stroke="{stroke}" stroke-width="1"/>')
        self.tk.append(f"\\draw[draw={_rgb(stroke)},line width=0.4pt] ({hx},{hy}) -- ({hx + L*math.cos(a0)},{hy + L*math.sin(a0)}) arc ({math.degrees(a0)}:{math.degrees(a1)}:{L}) -- cycle;")
    def line(self, x0, y0, x1, y1, stroke="#000", sw=1.5, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.items.append(f'<line x1="{self.X(x0)}" y1="{self.Y(y0)}" x2="{self.X(x1)}" y2="{self.Y(y1)}" stroke="{stroke}" stroke-width="{sw}"{d}/>')
        self.tk.append(f"\\draw[draw={_rgb(stroke)},line width={sw*0.4}pt{',dashed' if dash else ''}] ({x0},{y0}) -- ({x1},{y1});")
    def text(self, x, y, s, size=11, anchor="middle", color="#000"):
        self.items.append(f'<text x="{self.X(x)}" y="{self.Y(y)+4}" font-family="Helvetica" font-size="{size}" text-anchor="{anchor}" fill="{color}">{s}</text>')
        an = {"middle": "", "end": "anchor=east,", "start": "anchor=west,"}[anchor]
        if s: self.tk.append(f"\\node[{an}text={_rgb(color)},font=\\tiny,inner sep=1pt] at ({x},{y}) {{{s}}};")
    def dimh(self, x0, x1, y, label):
        self.line(x0, y, x1, y, stroke="#c00", sw=1); self.line(x0, y - 1.5, x0, y + 1.5, stroke="#c00", sw=1)
        self.line(x1, y - 1.5, x1, y + 1.5, stroke="#c00", sw=1); self.text((x0 + x1) / 2, y + 3, label, 10, color="#c00")
    def dimv(self, x, y0, y1, label):
        self.line(x, y0, x, y1, stroke="#c00", sw=1); self.line(x - 1.5, y0, x + 1.5, y0, stroke="#c00", sw=1)
        self.line(x - 1.5, y1, x + 1.5, y1, stroke="#c00", sw=1); self.text(x - 2, (y0 + y1) / 2, label, 10, "end", color="#c00")
    def save(self, name, extra_h=0):
        w = self.W * S + 2 * self.pad; h = self.D * S + 2 * self.pad + 20 + extra_h
        body = "\n".join(self.items)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">\n'
               f'<rect width="100%" height="100%" fill="#fff"/>\n<text x="{w/2}" y="20" font-family="Helvetica" font-size="13" text-anchor="middle">{self.title}</text>\n{body}\n</svg>\n')
        open(os.path.join(OUT, name), "w").write(svg)
        sc = 4.6 / max(self.W, self.D)
        tik = "\\begin{tikzpicture}[x=%.4fcm,y=%.4fcm]\n" % (sc, sc) + "\n".join(self.tk) + "\n\\end{tikzpicture}\n"
        open(os.path.join(OUT, name.replace(".svg", ".tikz")), "w").write(tik)

def ambulatory():
    f = Fig(37, 60, "Ambulatory compartment 37 x 60: push-side clearance", pad=120)
    f.rect(0, 37, 0, 60, sw=3)
    f.rect(18 - 7, 18 + 7, 0, 28, fill="#ccc", label="WC")
    f.rect(0, 1.5 + 1.5, 12, 54, fill="#999"); f.rect(37 - 3, 37, 12, 54, fill="#999")
    f.rect(3, 35, 59.5, 60.5, fill="#fff", stroke="#fff", sw=0); f.text(19, 63, "door 32 clear", 10)
    f.rect(3 - 12, 35, 12, 60, fill="#f80", op=0.25, stroke="#f80", dash="5 3")
    f.text(-6, 36, "+12 beyond", 10); f.text(-6, 32, "latch", 10)
    f.dimh(0, 37, -6, "35-37 max"); f.dimv(-14, 12, 60, "48"); f.dimv(45, 0, 60, "60 min")
    f.save("f1_ambulatory.svg")

def wheelchair():
    f = Fig(60, 59, "Wheelchair compartment 60 x 59, closer + latch", pad=100)
    f.rect(0, 60, 0, 59, sw=3)
    f.rect(16 - 7, 16 + 7, 0, 28, fill="#ccc", label="WC")
    f.rect(24, 56, 58.5, 59.5, fill="#fff", stroke="#fff", sw=0)
    f.rect(12, 56, 11, 59, fill="#f80", op=0.25, stroke="#f80", dash="5 3", label="push-side clearance 48 deep", lpos=(36, 40))
    f.rect(12, 23, 11, 28, fill="#d00", op=0.45, stroke="#d00", label="overlap", lpos=(17.5, 19))
    f.dimh(0, 60, -6, "60 min"); f.dimv(-6, 0, 59, "59 min"); f.dimv(64 + 6, 11, 59, "48")
    f.dimh(12, 24, 63, "12"); f.dimh(56, 60, 63, "4")
    f.save("f2_wheelchair.svg")

def room_perm():
    f = Fig(83, 60, "83 x 60 room: complies only if overlap is allowed", pad=120)
    f.rect(0, 83, 0, 60, sw=3)
    f.rect(0, 60, 0, 56, fill="#39f", op=0.12, stroke="#39f", dash="4 3", label="WC clearance 60x56 (604.3.1)", lpos=(30, 50))
    f.rect(9, 23, 0, 28, fill="#ccc", label="WC")
    f.rect(63, 83, 22, 42, fill="#ccc", label="lav")
    f.rect(35, 83, 17, 47, fill="none", stroke="#a3c", dash="2 2")
    f.text(70, 14, "lav CFS 30x48", 10, color="#a3c")
    f.rect(31, 63, 12, 60, fill="#f80", op=0.25, stroke="#f80", dash="5 3")
    f.text(47, 8, "door maneuvering 32x48 (push side)", 10, color="#c60")
    f.rect(31, 63, 59.5, 60.5, fill="#fff", stroke="#fff", sw=0)
    f.arc(31, 60, 34, 0.0, -1.5708 + 3.1416, stroke="#555")
    f.circle(53, 30, 30)
    f.dimh(0, 83, -6, "83"); f.dimv(-6, 0, 60, "60")
    f.save("f4_room_permissive.svg")

def room_strict():
    f = Fig(62, 104, "62 x 104: minimum if overlap is forbidden", pad=100)
    f.rect(0, 62, 0, 104, sw=3)
    f.rect(0, 60, 0, 56, fill="#39f", op=0.12, stroke="#39f", dash="4 3", label="WC clearance 60x56", lpos=(30, 50))
    f.rect(9, 23, 0, 28, fill="#ccc", label="WC")
    f.rect(5, 25, 84, 104, fill="#ccc", label="lav")
    f.rect(0, 30, 56, 104, stroke="#a3c", dash="2 2")
    f.rect(30, 62, 56, 104, fill="#f80", op=0.25, stroke="#f80", dash="5 3", label="maneuvering 32x48", lpos=(46, 70))
    f.rect(30, 62, 103.5, 104.5, fill="#fff", stroke="#fff", sw=0)
    f.circle(32, 74, 30)
    f.dimh(0, 62, -6, "62"); f.dimv(-6, 0, 104, "104")
    f.save("f4_room_strict.svg")

def stair():
    f = Fig(70, 60, "505.10.3 bottom extension, R=7, T=11, rail 36 above nosings", pad=70)
    for k in range(1, 4):                       # step k: top surface at 7k over x in [33-11k, 44-11k]
        f.rect(33 - 11 * k, 44 - 11 * k, 0, 7 * k, fill="#ddd", stroke="#555", sw=1)
    f.line(33, 0, 70, 0, sw=3)
    nos = lambda x: 7 + (33 - x) * 7 / 11       # nosing line (through (33,7), (22,14), (11,21))
    f.line(0, nos(0) + 36, 44, nos(44) + 36, stroke="#06c", sw=3)
    f.line(0, nos(0), 44, nos(44), stroke="#06c", sw=1, dash="3 3")
    f.line(33, 0, 33, nos(33) + 36, stroke="#999", sw=0.8, dash="2 2")
    f.line(44, 0, 44, nos(44) + 36, stroke="#999", sw=0.8, dash="2 2")
    f.text(60, 4, "landing", 10)
    f.dimv(31, 7, 43, "36 above nosing"); f.dimv(35, 0, 43, ""); f.text(37, 30, "43 above landing", 10, "start", color="#c00"); f.text(37, 26, "just past last nosing", 10, "start", color="#c00"); f.dimv(46, 0, 36, ""); f.text(48, 18, "36 at end", 10, "start", color="#c00")
    f.dimh(33, 44, -5, "one tread (11)")
    f.text(22, 56, "rail (blue) and nosing line (dashed)", 9, color="#06c")
    f.save("f3_stair.svg")

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    ambulatory(); wheelchair(); room_perm(); room_strict(); stair()
    print(sorted(os.listdir(OUT)))
