"""
Triplet co-occurrence reducer - Stripes approach (Variant B, JSON emission).

Consumes the output of the Stripes triplet mapper. Each input line contains
a word-pair key (w_i, w_j) and a JSON dictionary mapping third words to their
counts. The reducer merges these into a nested defaultdict structure
cocounts[w_i][w_j][w_k] and outputs one line per unique triplet:

    w_i w_j w_k count

These triplet counts are consumed by the combiner script to compute
P(A|B,C) and all permutations, joined with pair counts from Variant A.

Designed for Hadoop Streaming. Reads from stdin, writes results to stdout.
"""
from collections import defaultdict
import json
from operator import itemgetter
import sys

cocounts = defaultdict(lambda: defaultdict(lambda: defaultdict(int)))
for line in sys.stdin:
    wi, wj, H = line.strip().split(' ', 2)
    H = json.loads(H)
    for wk, count in H.items():
        cocounts[wi][wj][wk] += count
for wi, wjdict in cocounts.items():
    for wj, wkdict in wjdict.items():
        for wk, count in wkdict.items():
            print("{} {} {} {}".format(wi, wj, wk, count))
