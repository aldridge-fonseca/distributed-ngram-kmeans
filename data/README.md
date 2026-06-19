# Data formats

This document describes the expected input formats for both components of the project.

---

## N-gram conditional probability (MapReduce input)

The MapReduce jobs expect a plain text file where each line is treated as one
"basket" or document. Words are separated by whitespace.

**Example input (`input.txt`):**
```
the quick brown fox jumps
the lazy dog runs fast
quick brown dog
```

The mapper splits each line on whitespace and emits individual words and
co-occurring pairs (or triplets). No preprocessing (lowercasing, stopword
removal, stemming) is performed by the scripts. If you need preprocessing,
apply it before loading the file into HDFS.

**Loading into HDFS:**
```bash
hadoop fs -mkdir /input
hadoop fs -put input.txt /input/
```

### Output formats

**Variant A output (pair counts):**
```
word_A word_B P(A|B) count(A,B) count(B)
```
Example:
```
4447 16011 0.047619047619 5 105
```
This means: word 4447 appears 105 times, co-occurs with word 16011 five times,
so P(16011|4447) = 5/105 = 0.0476.

**Variant B output (triplet counts, before combining):**
```
word_A word_B word_C count(A,B,C)
```
Example:
```
271 293 2665 3
```

**Combiner output (P(A|B,C)):**
```
A B C P(A|B,C) count(A,B,C) count(B,C)
```
Example:
```
4446 7582 11840 0.5 1 2
```
This means: words 7582 and 11840 co-occur 2 times, and in 1 of those
occurrences word 4446 is also present, so P(4446|7582,11840) = 0.5.

---

## K-Means clustering (clusterdump input)

The `plot_clusters.py` script expects a Mahout clusterdump file. This is a
plain-text file produced by `mahout clusterdump` after a distributed K-Means
run.

### File format

Each cluster begins with a header line:
```
CL-{id}{n={count} c=[{centroid_x}, {centroid_y}]
```

followed by point lines:
```
       1.0: [{x}, {y}]
```

**Full example (`clusterdump_example.txt`):**
```
CL-0{n=160 c=[25.3124, 70.8891]
       1.0: [25.1200, 70.5600]
       1.0: [25.4500, 71.0200]
       1.0: [24.9800, 70.7100]
       ...
CL-1{n=140 c=[75.2100, 30.4500]
       1.0: [75.1000, 30.2000]
       1.0: [75.3500, 30.6800]
       ...
```

- `CL-{id}`: cluster identifier (integer)
- `n=`: number of points in the cluster
- `c=[x, y]`: centroid coordinates (float)
- `1.0:`: Mahout's distance/probability weight for the point (always 1.0 in
  hard clustering output)
- `[x, y]`: point coordinates (float)

### Producing a clusterdump file

In a real workflow, the file is produced by Apache Mahout:

```bash
mahout kmeans \
  -i /input/vectors.mvc \
  -o /output/clusters \
  -c /output/centroid \
  -dm org.apache.mahout.common.distance.EuclideanDistanceMeasure \
  -k 5 -x 10 -ow -cl --method mapreduce

mahout clusterdump \
  -i /output/clusters/clusters-10-final/ \
  -o clusterdump.txt \
  -p /output/clusters/clusteredPoints
```

For testing without a Hadoop cluster, use the synthetic generator:

```bash
python kmeans_visualization/generate_example.py --output clusterdump_example.txt
python kmeans_visualization/plot_clusters.py clusterdump_example.txt
```
