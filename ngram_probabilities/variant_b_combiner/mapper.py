"""
Triplet co-occurrence mapper - Pairs approach (Variant B).

Emits every ordered word triplet (w_i, w_j, w_k) with i < j < k and a count
of 1. The reducer aggregates these into triplet co-occurrence counts, which
are later combined with pair counts (from Variant A) by the combiner script
to compute conditional probabilities P(A|B,C).

This is the Pairs approach applied to triplets: simple to implement, but the
number of emitted records grows as O(n^3) per line, producing very large
intermediate data for lines with many words.

Designed for Hadoop Streaming. Reads from stdin, writes "w_i w_j w_k 1" to
stdout.
"""
import sys


for line in sys.stdin:
    line = line.strip().split()

    for i in range(len(line)):
        for j in range(i + 1, len(line)):
            for k in range(j + 1, len(line)):
                print("{} {} {} {}".format(line[i], line[j], line[k], 1))
