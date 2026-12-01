# Emit a Lean protocol as a code-indexed list. usage: lean_table.py name n csv
# csv rows: sage,left,right,symbol (0-based symbol; -1 = no neighbour)
import sys, csv
name,n,src=sys.argv[1],int(sys.argv[2]),sys.argv[3]
rows=[r for r in csv.reader(open(src)) if r and r[0]!='sage']
tab=[0]*180
for s,l,r,c in rows:
    oc=lambda x: 0 if int(x)<0 else int(x)+1
    tab[int(s)*36+oc(l)*6+oc(r)]=int(c)
print(f"/-- Protocol table: entry `x*36 + optCode L * 6 + optCode R` is the symbol for view `(x,L,R)`")
print(f"(unused codes hold `0`). Generated from {src.split('/')[-1]} ({len(rows)} views). -/")
print(f"def {name}Codes : List (Fin {n}) :=")
print("  [" + ",\n   ".join(", ".join(str(t) for t in tab[i:i+36]) for i in range(0,180,36)) + "]")
print(f"\n/-- The protocol. -/")
print(f"def {name} (v : View) : Fin {n} := {name}Codes.getD (v.1.val * 36 + optCode v.2.1 * 6 + optCode v.2.2) 0")
