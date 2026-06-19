"""
N-gram conditional probability - Pairs mapper (Variant A).

Reads text lines from standard input (one document/line per record) and emits:
  - each individual word with a count of 1, so the reducer can build marginal
    word frequencies, and
  - every ordered word pair (w_i, w_j) with i < j and a count of 1, so the
    reducer can build co-occurrence counts.

This is the "Pairs" approach: the mapper emits flat key/value records and the
shuffle phase groups them by key. It is simple to implement but produces a
large volume of intermediate records (one record per word and one per pair),
which increases shuffle overhead on big datasets.

Designed for Hadoop Streaming. Reads from stdin, writes "key<TAB>value" lines
to stdout.
"""
import sys


for line in sys.stdin:
    line = line.strip().split()

    for l in line:
        print(l, 1)

    for i in range(len(line)):
        for j in range(i + 1, len(line)):
            print("{} {} {}".format(line[i], line[j], 1))
