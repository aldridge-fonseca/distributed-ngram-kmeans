"""
Triplet co-occurrence mapper - Stripes approach (Variant B, JSON emission).

An alternative to the Pairs triplet mapper. For each ordered word pair
(w_i, w_j) with i < j in a line, this mapper emits a single record whose
value is a JSON dictionary mapping every remaining word w_k (k > j, k != i,
k != j) to its count within that line:

    w_i w_j  {"w_k": 2, "w_l": 1, ...}

This reduces the number of intermediate records from O(n^3) per line (one
per triplet) to O(n^2) per line (one per pair, with a JSON payload of
third-word counts). The reducer deserializes and merges these dictionaries.

Designed for Hadoop Streaming. Reads from stdin, writes
"w_i w_j <json>" to stdout.
"""
from collections import defaultdict
import json
import sys


for line in sys.stdin:
    line = line.strip().split()
    for i in range(len(line)):
        for j in range(i + 1, len(line)):
            H = defaultdict(int)
            for k in range(j + 1, len(line)):
                if k == i or k == j:
                    continue
                H[line[k]] += 1
            print("{} {} {}".format(line[i], line[j], json.dumps(H)))
