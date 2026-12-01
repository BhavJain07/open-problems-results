"""Vertex-transitive lottery: orbital unions added to negative-Delta vertex-transitive arc graphs.
A hit (Delta = 0 for a vertex-transitive graph) would be a Soltes graph (fraction 1)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from orbdriver import *
which = sys.argv[1]; maxk = int(sys.argv[2]); maxdist = int(sys.argv[3])
if which == 'AW2':
    adj = gq_symplectic(2); n, E, port, hubs = decorated(adj, 1, 0)
elif which == 'APG2':
    adj = pg2_incidence(2); n, E, port, hubs = decorated(adj, 1, 0)
elif which == 'AW3':
    adj = gq_symplectic(3); n, E, port, hubs = decorated(adj, 1, 0)
elif which == 'APG3':
    adj = pg2_incidence(3); n, E, port, hubs = decorated(adj, 1, 0)
elif which == 'AO4':
    adj = odd_graph(4); n, E, port, hubs = decorated(adj, 1, 0)
run(n, E, maxdist=maxdist, maxk=maxk, nearthr=3, label=which)
