"""
K-Means cluster visualization.

Parses a Mahout clusterdump file and renders a scatter plot with
color-coded clusters, centroid markers, cluster annotations, and an
interactive cursor (mplcursors).

The clusterdump file format is:

    CL-0{n=12345 c=[1.23, 4.56]
        1.0: [1.20, 4.50]
        1.0: [1.25, 4.61]
        ...
    CL-1{n=6789 c=[7.89, 2.34]
        1.0: [7.85, 2.30]
        ...

Each "CL-{id}{n=.. c=[x, y]}" line starts a new cluster block and records
the cluster ID and centroid coordinates. Each "1.0: [x, y]" line is a data
point assigned to the current cluster (the leading "1.0:" is the point's
distance/probability weight in Mahout's output).

Usage:
    python plot_clusters.py                          # default: clusterdump.txt
    python plot_clusters.py my_clusters.txt          # specify file
    python plot_clusters.py my_clusters.txt --save output.png  # save instead of show
"""
import argparse
import re
import sys

import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import mplcursors


def parse_cluster_file(file_name):
    """Parse a Mahout clusterdump file into a dict of clusters.

    Returns:
        dict mapping cluster name (e.g. "CL-0") to
        {"centroid": (x, y), "points": [(x, y), ...]}.
    """
    clusters = {}
    current_cluster = None
    cluster_re = re.compile(r'CL-(\d+){n=\d+ c=\[(\d+\.\d+), (\d+\.\d+)\]')
    point_re = re.compile(r'\s*1\.0: \[(\d+\.\d+), (\d+\.\d+)\]')

    with open(file_name, 'r') as file:
        for line in file:
            cluster_match = cluster_re.match(line)
            if cluster_match:
                cluster_id = cluster_match.group(1)
                centroid_x = float(cluster_match.group(2))
                centroid_y = float(cluster_match.group(3))
                current_cluster = f"CL-{cluster_id}"
                clusters[current_cluster] = {'centroid': (centroid_x, centroid_y), 'points': []}
            point_match = point_re.match(line)
            if point_match and current_cluster:
                x = float(point_match.group(1))
                y = float(point_match.group(2))
                clusters[current_cluster]['points'].append((x, y))

    return clusters


def plot_clusters(clusters, title="K-Means Cluster Plot", save_path=None):
    """Render a scatter plot of clusters with centroids and annotations."""
    if not clusters:
        print("No clusters to plot.", file=sys.stderr)
        return

    plt.figure(figsize=(14, 10))
    palette = sns.color_palette("husl", len(clusters))
    for (cluster_name, data), color in zip(clusters.items(), palette):
        points = np.array(data['points'])
        if len(points) == 0:
            continue
        plt.scatter(points[:, 0], points[:, 1], label=cluster_name, color=color,
                    s=30, alpha=0.6, edgecolors='w', linewidth=0.5)
        centroid = data['centroid']
        plt.scatter(centroid[0], centroid[1], color=color, edgecolor='black',
                    marker='X', s=150, label=f"{cluster_name} Centroid")
        plt.annotate(cluster_name, (centroid[0], centroid[1]), fontsize=9,
                     fontweight='bold', color='black', ha='center', va='bottom',
                     bbox=dict(facecolor='white', alpha=0.7, edgecolor='none'))

    plt.xlabel("X Coordinate", fontsize=14, labelpad=10)
    plt.ylabel("Y Coordinate", fontsize=14, labelpad=10)
    plt.title(title, fontsize=20, fontweight='bold', pad=20)
    plt.legend(markerscale=1.5, fontsize='small', loc='upper right',
               frameon=True, fancybox=True, shadow=True)
    plt.grid(visible=True, linestyle='--', alpha=0.4)
    plt.gca().set_facecolor('#f4f4f4')
    plt.gca().spines['top'].set_visible(False)
    plt.gca().spines['right'].set_visible(False)
    mplcursors.cursor(hover=True)
    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"Plot saved to {save_path}")
    else:
        plt.show()


def main():
    parser = argparse.ArgumentParser(description="Visualize K-Means clusterdump output.")
    parser.add_argument("file", nargs="?", default="clusterdump.txt",
                        help="Path to the clusterdump file (default: clusterdump.txt)")
    parser.add_argument("--title", default="K-Means Cluster Plot",
                        help="Plot title (default: 'K-Means Cluster Plot')")
    parser.add_argument("--save", metavar="PATH", default=None,
                        help="Save plot to file instead of displaying it")
    args = parser.parse_args()

    try:
        clusters = parse_cluster_file(args.file)
    except FileNotFoundError:
        print(f"Error: file '{args.file}' not found.", file=sys.stderr)
        sys.exit(1)

    if not clusters:
        print(f"Warning: no clusters parsed from '{args.file}'. "
              f"Check the file format.", file=sys.stderr)

    plot_clusters(clusters, title=args.title, save_path=args.save)


if __name__ == "__main__":
    main()
