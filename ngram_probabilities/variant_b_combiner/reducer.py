"""
Triplet co-occurrence reducer - Pairs approach (Variant B).

Aggregates triplet counts emitted by the Pairs triplet mapper. Uses a nested
defaultdict structure cocounts[w_i][w_j][w_k] to sum the count of each
ordered triplet across all input records.

Outputs one line per unique triplet:
    w_i w_j w_k count

These triplet counts are consumed by the combiner script, which joins them
with pair counts to compute P(A|B,C) and all permutations.

Designed for Hadoop Streaming. Reads from stdin, writes results to stdout.
"""
from collections import defaultdict
from operator import itemgetter
import sys


cocounts = defaultdict(lambda: defaultdict(lambda: defaultdict(int)))
for line in sys.stdin:
    wi, wj, wk, count = line.strip().split()
    count = int(count)
    cocounts[wi][wj][wk] += count
for wi, wj_dict in cocounts.items():
    for wj, wk_dict in wj_dict.items():
        for wk, count in wk_dict.items():
            print("{} {} {} {}".format(wi, wj, wk, count))
