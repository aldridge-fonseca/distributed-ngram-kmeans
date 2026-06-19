"""
N-gram conditional probability - Pairs reducer (Variant A).

Consumes the output of the Pairs mapper. Each input line is either:
  - a single word followed by a count (e.g. "the 1"), used to accumulate the
    marginal frequency of each word, or
  - a word pair followed by a count (e.g. "the dog 1"), used to accumulate the
    co-occurrence count of the two words.

After all records are processed, the reducer computes the conditional
probability P(A|B) = count(A, B) / count(B) for every co-occurring pair and
prints both directions (P(A|B) and P(B|A)) along with the raw counts so the
result is self-describing:

    A B P(A|B) count(A,B) count(B)
    B A P(B|A) count(A,B) count(A)

Designed for Hadoop Streaming. Reads from stdin, writes results to stdout.
"""
from operator import itemgetter
import sys

counts = {}
cocounts = {}
for line in sys.stdin:
    line = line.strip().split()
    if len(line) == 2:
        if line[0] not in counts:
            counts[line[0]] = 1
        else:
            counts[line[0]] += 1
    else:
        if line[0] not in cocounts:
            cocounts[line[0]] = {}
        if line[1] not in cocounts[line[0]]:
            cocounts[line[0]][line[1]] = 1
        else:
            cocounts[line[0]][line[1]] += 1

for key, cocountdict in cocounts.items():
    for cocountkey, cocountsvalues in cocountdict.items():
        print("{} {} {} {} {}".format(key, cocountkey, int(cocountsvalues) / float(counts[key]), cocountsvalues, counts[key]))
        print("{} {} {} {} {}".format(cocountkey, key, int(cocountsvalues) / float(counts[cocountkey]), cocountsvalues, counts[cocountkey]))
