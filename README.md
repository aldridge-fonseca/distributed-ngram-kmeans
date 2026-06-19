# Distributed N-gram Conditional Probabilities and K-Means Clustering Visualization

Two distributed computing algorithms implemented with Hadoop Streaming (Python mapper/reducer/combiner), plus a clustering visualization tool.

**One-sentence summary:** Compute word co-occurrence conditional probabilities P(A|B) and P(A|B,C) at scale using MapReduce, and visualize K-Means clustering output with annotated scatter plots.

---

## What's inside

### 1. N-gram Conditional Probabilities

Computes the probability of a word appearing given that other words have already appeared. These probabilities are the foundation of statistical language models, text prediction, and market basket analysis.

Two variants, each with two emission strategies:

| Variant | Computes | Emission strategies |
|---------|----------|-------------------|
| **A: Direct counting** | P(A|B) from pair co-occurrences | Pairs (flat records) and Stripes (JSON dictionaries) |
| **B: Combiner** | P(A\|B,C) from triplet + pair counts | Pairs and Stripes, plus a local combiner script that joins pair and triplet outputs |

**Pairs vs Stripes:** The Pairs mapper emits one record per co-occurring pair (O(n^2) records per line). The Stripes mapper emits one record per word with a JSON dictionary of co-occurrences (O(n) records per line). Stripes reduces shuffle volume at the cost of larger per-record payloads.

#### Conditional probability formulas

The probabilities computed by these jobs are defined as follows:

- **First-order (Variant A):** the probability of word A appearing given that word B already appeared:
  ```
  P(A|B) = count(A, B) / count(B)
  ```
- **Second-order (Variant B):** the probability of word A appearing given that words B and C both already appeared:
  ```
  P(A|B,C) = count(A, B, C) / count(B, C)
  ```

The numerator counts how many times all the words co-occur together, and the denominator counts how many times the conditioning context appears. Each triplet (A, B, C) yields six conditional probabilities, one for each permutation of which word is the target and which two form the condition.

**Worked example:** suppose the phrase `"the quick fox"` appears 3 times in the corpus and the phrase `"quick fox"` appears 10 times. Then:
```
P(the | quick, fox) = count(the, quick, fox) / count(quick, fox) = 3 / 10 = 0.3
```
In other words, given that `"quick fox"` has already appeared, there is a 30% chance the next/preceding word is `"the"`.

### 2. K-Means Clustering Visualization

Parses Apache Mahout clusterdump output files and renders publication-quality scatter plots with:
- Color-coded clusters (seaborn husl palette)
- Centroid markers (large X with black edges)
- Cluster annotations with white background labels
- Interactive hover cursors (mplcursors)

Includes a synthetic data generator for producing illustrative examples.

---

## Architecture

![MapReduce data flow](figures/mapreduce_dataflow.png)

**N-gram pipeline:**
1. Input text loaded into HDFS
2. Mapper emits words + pairs (or triplets) with count 1
3. Shuffle groups records by key
4. Reducer aggregates counts and computes probabilities
5. Combiner script joins pair and triplet counts for P(A|B,C)

**K-Means pipeline:**
1. Distributed K-Means (Mahout on Hadoop) produces clusterdump file
2. `plot_clusters.py` parses the file and renders the visualization

---

## Getting started

### Prerequisites

- Python 3.8+
- For MapReduce: a Hadoop cluster (or Docker-based Hadoop setup) with Hadoop Streaming
- For visualization: matplotlib, seaborn, numpy, mplcursors, scikit-learn

```bash
pip install -r requirements.txt
```

### Running the N-gram MapReduce jobs

The mapper and reducer scripts are designed for Hadoop Streaming. Place your input text file in HDFS, then run:

**Variant A (pair counting, Pairs approach):**
```bash
hadoop jar hadoop-streaming-*.jar \
  -file ngram_probabilities/variant_a_direct_counting/mapper.py \
  -mapper "python mapper.py" \
  -file ngram_probabilities/variant_a_direct_counting/reducer.py \
  -reducer "python reducer.py" \
  -input /input/text.txt \
  -output /output/pair_counts
```

**Variant A (pair counting, Stripes approach):**
```bash
hadoop jar hadoop-streaming-*.jar \
  -file ngram_probabilities/variant_a_direct_counting/stripes_mapper.py \
  -mapper "python stripes_mapper.py" \
  -file ngram_probabilities/variant_a_direct_counting/stripes_reducer.py \
  -reducer "python stripes_reducer.py" \
  -input /input/text.txt \
  -output /output/pair_counts_stripes
```

**Variant B (triplet counting, Pairs approach):**
```bash
hadoop jar hadoop-streaming-*.jar \
  -file ngram_probabilities/variant_b_combiner/mapper.py \
  -mapper "python mapper.py" \
  -file ngram_probabilities/variant_b_combiner/reducer.py \
  -reducer "python reducer.py" \
  -input /input/text.txt \
  -output /output/triplet_counts
```

**Computing P(A|B,C) with the combiner:**

Retrieve the outputs from HDFS, then run the combiner script locally:
```bash
hadoop fs -get /output/pair_counts/part-00000 pair_counts.txt
hadoop fs -get /output/triplet_counts/part-00000 triplets_counts.txt
cd ngram_probabilities/variant_b_combiner
python combiner.py
# Results written to prob_abc_results.txt
```

### Running the K-Means visualization

**Plot from a clusterdump file:**
```bash
python kmeans_visualization/plot_clusters.py clusterdump22.txt
python kmeans_visualization/plot_clusters.py clusterdump22.txt --save output.png
```

**Generate a synthetic example:**
```bash
python kmeans_visualization/generate_example.py
# Saves kmeans_cluster_example.png to figures/
```

---

## Results

### N-gram probabilities

Sample output from the pair counting job (format: `word_A word_B P(A|B) count(A,B) count(B)`):
```
4447 16011 0.047619047619 5 105
16011 4447 0.00747384155456 5 669
```

Sample output from the P(A|B,C) combiner (format: `A B C P(A|B,C) count(A,B,C) count(B,C)`):
```
4446 7582 11840 0.5 1 2
7582 4446 11840 1.0 1 1
```

### K-Means clustering

![K-Means cluster example](figures/kmeans_cluster_example.png)

The plot above is a synthetic example (5 clusters, 800 points) generated by `generate_example.py`. The same script handles real Mahout clusterdump files. See the [data format documentation](data/README.md) for input specifications.

---

## Figures

| Figure | Description |
|--------|-------------|
| [mapreduce_dataflow.png](figures/mapreduce_dataflow.png) | MapReduce data flow: input to mapper to shuffle to reducer to output |
| [variant_comparison.png](figures/variant_comparison.png) | Pairs vs Stripes emission strategies side by side |
| [kmeans_algorithm_steps.png](figures/kmeans_algorithm_steps.png) | K-Means iteration: init, assign, update, converge |
| [kmeans_cluster_example.png](figures/kmeans_cluster_example.png) | Synthetic K-Means clustering scatter plot with centroids |

---

## Project structure

```
distributed-ngram-kmeans/
├── README.md
├── LICENSE
├── .gitignore
├── requirements.txt
├── data/
│   └── README.md
├── figures/
│   ├── mapreduce_dataflow.png
│   ├── variant_comparison.png
│   ├── kmeans_algorithm_steps.png
│   └── kmeans_cluster_example.png
├── ngram_probabilities/
│   ├── variant_a_direct_counting/
│   │   ├── mapper.py              (Pairs: emits words + pairs)
│   │   ├── reducer.py             (Pairs: counts + computes P(A|B))
│   │   ├── stripes_mapper.py      (Stripes: emits words + JSON dicts)
│   │   └── stripes_reducer.py     (Stripes: merges JSON + computes P(A|B))
│   └── variant_b_combiner/
│       ├── mapper.py              (Pairs: emits triplets)
│       ├── reducer.py             (Pairs: counts triplets)
│       ├── stripes_mapper.py      (Stripes: emits pairs + JSON third-word dicts)
│       ├── stripes_reducer.py     (Stripes: merges JSON + counts triplets)
│       └── combiner.py            (Joins pair + triplet counts for P(A|B,C))
├── kmeans_visualization/
│   ├── plot_clusters.py           (Parses clusterdump, renders scatter plot)
│   └── generate_example.py        (Synthetic data generator for illustration)
└── report/
    └── report.pdf                 (Detailed technical report)
```

---

## Full report

For a detailed walkthrough of the algorithms, implementation, results, and performance considerations, see [report/report.pdf](report/report.pdf).

---

## License

MIT License. See [LICENSE](LICENSE).
