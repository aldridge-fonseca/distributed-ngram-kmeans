"""
Conditional probability combiner - computes P(A|B,C) from pair and triplet counts.

This script runs locally (not as a Hadoop Streaming task). It joins the
output of the pair-counting MapReduce job (Variant A) with the output of the
triplet-counting MapReduce job (Variant B) to compute second-order conditional
probabilities.

Input files:
  - pair_counts.txt: output of Variant A reducer, one line per pair:
        A B P(A|B) count(A,B) count(B)
  - triplets_counts.txt: output of Variant B reducer, one line per triplet:
        A B C count(A,B,C)

For each triplet (A, B, C) the script computes all six conditional
probabilities by dividing the triplet count by the relevant pair count:

    P(A|B,C) = count(A,B,C) / count(B,C)
    P(A|C,B) = count(A,B,C) / count(C,B)
    P(B|A,C) = count(A,B,C) / count(A,C)
    P(B|C,A) = count(A,B,C) / count(C,A)
    P(C|A,B) = count(A,B,C) / count(A,B)
    P(C|B,A) = count(A,B,C) / count(B,A)

Reusing pre-computed pair counts avoids recomputing them from scratch, which
reduces both processing time and redundant storage.

Output file (prob_abc_results.txt), one line per permutation:
    A B C P(A|B,C) count(A,B,C) count(B,C)
"""
import csv

triplet_file = "triplets_counts.txt"
pair_file = "pair_counts.txt"
output_file = "prob_abc_results.txt"
pair_counts = {}
with open(pair_file, 'r') as pf:
    reader = csv.reader(pf, delimiter=' ')
    for row in reader:
        A, B, prob_A_given_B, count_AB, count_B = row
        pair_counts[(A, B)] = (float(prob_A_given_B), int(count_AB), int(count_B))


with open(triplet_file, 'r') as tf, open(output_file, 'w') as out:
    reader = csv.reader(tf, delimiter=' ')
    writer = csv.writer(out, delimiter=' ')

    for row in reader:
        A, B, C, count_ABC = row
        count_ABC = int(count_ABC)
        _, count_AB, _ = pair_counts[(A, B)]
        _, count_AC, _ = pair_counts[(A, C)]
        _, count_BA, _ = pair_counts[(B, A)]
        _, count_BC, _ = pair_counts[(B, C)]
        _, count_CA, _ = pair_counts[(C, A)]
        _, count_CB, _ = pair_counts[(C, B)]

        prob_A_given_BC = count_ABC / int(count_BC)
        prob_A_given_CB = count_ABC / int(count_CB)
        prob_B_given_AC = count_ABC / int(count_AC)
        prob_B_given_CA = count_ABC / int(count_CA)
        prob_C_given_AB = count_ABC / int(count_AB)
        prob_C_given_BA = count_ABC / int(count_BA)

        writer.writerow([A, B, C, prob_A_given_BC, count_ABC, count_BC])
        writer.writerow([A, C, B, prob_A_given_CB, count_ABC, count_CB])
        writer.writerow([B, A, C, prob_B_given_AC, count_ABC, count_AC])
        writer.writerow([B, C, A, prob_B_given_CA, count_ABC, count_CA])
        writer.writerow([C, A, B, prob_C_given_AB, count_ABC, count_AB])
        writer.writerow([C, B, A, prob_C_given_BA, count_ABC, count_BA])


print("Probabilities and counts written to", output_file)
