"""
N-gram conditional probability - Stripes mapper (Variant A, JSON emission).

An alternative to the Pairs mapper. Instead of emitting one record per
co-occurring word pair, this mapper emits, for each word w_i in a line, a
single record whose value is a JSON object mapping every other word in the
line to its co-occurrence count within that line:

    w_i  {"w_j": 2, "w_k": 1, ...}

This "Stripes" approach dramatically reduces the number of intermediate
records: one record per word per line instead of one record per pair. The
trade-off is that each record carries a larger payload (a JSON dictionary),
and the reducer must deserialize and merge these dictionaries.

Designed for Hadoop Streaming. Reads from stdin, writes "key<TAB>json" lines
to stdout.
"""
import json
import sys


for line in sys.stdin:
    line = line.strip().split()

    for i in range(len(line)):
        H = {}
        for j in range(len(line)):
            if i == j:
                continue
            if line[j] not in H:
                H[line[j]] = 1
            else:
                H[line[j]] += 1
        print("{} {}".format(line[i], json.dumps(H)))
