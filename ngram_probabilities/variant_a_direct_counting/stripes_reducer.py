"""
N-gram conditional probability - Stripes reducer (Variant A, JSON emission).

Consumes the output of the Stripes mapper. Each input line contains a word
key and a JSON dictionary of co-occurrence counts. The reducer:

  1. Increments the marginal count for each key word (one occurrence per
     record, since the mapper emits one record per word per line).
  2. Merges the JSON co-occurrence dictionaries into a nested co-occurrence
     structure, summing counts across all records that share the same key.

After processing, it computes P(A|B) = count(A, B) / count(B) and prints:

    A B P(A|B) count(A,B) count(B)

Unlike the Pairs reducer, this version only emits one direction per pair
(P(A|B)) because the Stripes mapper already captures the full co-occurrence
relationship for each key.

Designed for Hadoop Streaming. Reads from stdin, writes results to stdout.
"""
import json
from operator import itemgetter
import sys

counts = {}
cocounts = {}
for line in sys.stdin:
    key, H = line.strip().split(' ', 1)
    H = json.loads(H)
    if key not in counts:
        counts[key] = 1
    else:
        counts[key] += 1

    for coword, count in H.items():
        if key not in cocounts:
            cocounts[key] = {}
        if coword not in cocounts[key]:
            cocounts[key][coword] = count
        else:
            cocounts[key][coword] += count


for key, cocountdict in cocounts.items():
    for cocountkey, cocountsvalues in cocountdict.items():
        print("{} {} {} {} {}".format(key, cocountkey, (cocountsvalues) / float(counts[key]), cocountsvalues, counts[key]))
