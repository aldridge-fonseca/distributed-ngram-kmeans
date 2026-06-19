"""
Generate a synthetic clustered dataset and produce an example K-Means visualization.

This script creates a realistic-looking clusterdump file (matching the Mahout
clusterdump format) using synthetic data from sklearn.datasets.make_blobs,
then calls plot_clusters to render the visualization.

The generated data mimics the structure of real K-Means clustering output:
5 Gaussian blobs with distinct centroids, written to a clusterdump-format
text file, then plotted with color-coded clusters and centroid markers.

This is an illustrative example. In a real workflow, the clusterdump file
would be produced by a distributed K-Means implementation (e.g. Apache Mahout
running on Hadoop MapReduce) operating on a large dataset.

Usage:
    python generate_example.py                          # generates data + plot, saves PNG
    python generate_example.py --show                   # show interactive plot instead
    python generate_example.py --output custom.png      # custom output path
"""
import argparse
import os

import numpy as np
from sklearn.datasets import make_blobs

from plot_clusters import parse_cluster_file, plot_clusters


CLUSTERDUMP_TEMPLATE = "CL-{id}{{n={n} c=[{cx:.4f}, {cy:.4f}]"
POINT_TEMPLATE = "       1.0: [{x:.4f}, {y:.4f}]"


def generate_clusterdump(n_clusters=5, n_samples=800, output_file="clusterdump_example.txt",
                         center_box=(10.0, 90.0), cluster_std=3.0, random_state=42):
    """Generate synthetic clustered data and write it in clusterdump format.

    Args:
        n_clusters: number of Gaussian blobs (clusters) to generate.
        n_samples: total number of data points across all clusters.
        output_file: path to write the clusterdump-format text file.
        center_box: bounding box for cluster centroids.
        cluster_std: standard deviation of each cluster.
        random_state: random seed for reproducibility.

    Returns:
        Path to the generated clusterdump file.
    """
    X, labels = make_blobs(n_samples=n_samples, centers=n_clusters,
                           center_box=center_box, cluster_std=cluster_std,
                           random_state=random_state)

    # Compute centroids (mean of points in each cluster)
    centroids = np.array([X[labels == i].mean(axis=0) for i in range(n_clusters)])

    with open(output_file, 'w') as f:
        for i in range(n_clusters):
            points = X[labels == i]
            cx, cy = centroids[i]
            f.write(CLUSTERDUMP_TEMPLATE.format(id=i, n=len(points), cx=cx, cy=cy) + "\n")
            for point in points:
                f.write(POINT_TEMPLATE.format(x=point[0], y=point[1]) + "\n")

    print(f"Generated {n_samples} points in {n_clusters} clusters -> {output_file}")
    return output_file


def main():
    parser = argparse.ArgumentParser(
        description="Generate synthetic clustered data and visualize it.")
    parser.add_argument("--clusters", type=int, default=5,
                        help="Number of clusters to generate (default: 5)")
    parser.add_argument("--samples", type=int, default=800,
                        help="Total number of data points (default: 800)")
    parser.add_argument("--output", default="clusterdump_example.txt",
                        help="Path for the generated clusterdump file (default: clusterdump_example.txt)")
    parser.add_argument("--save", metavar="PATH", default=None,
                        help="Save the plot to this path (default: kmeans_example.png next to this script)")
    parser.add_argument("--show", action="store_true",
                        help="Show the interactive plot instead of saving")
    args = parser.parse_args()

    # Generate the synthetic clusterdump file
    dump_path = generate_clusterdump(
        n_clusters=args.clusters,
        n_samples=args.samples,
        output_file=args.output,
    )

    # Parse and plot
    clusters = parse_cluster_file(dump_path)

    save_path = args.save
    if save_path is None and not args.show:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        save_path = os.path.join(script_dir, "..", "figures", "kmeans_cluster_example.png")

    plot_clusters(
        clusters,
        title=f"K-Means Clustering - Synthetic Example ({args.clusters} clusters)",
        save_path=save_path if not args.show else None,
    )

    # Clean up the temporary clusterdump file
    if os.path.exists(dump_path) and dump_path == "clusterdump_example.txt":
        os.remove(dump_path)
        print(f"Cleaned up temporary file: {dump_path}")


if __name__ == "__main__":
    main()
