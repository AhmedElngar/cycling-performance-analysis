# run_analysis_full.py
"""
Clean plotting script for the TU Dortmund cycling report.
Produces ONLY the required figures:

 - hist_points.png
 - bar_total_points_by_rider_class.png
 - bar_total_points_by_stage_class.png
 - top15_riders.png
 - heatmap_top25.png
 - figure2_rider_stage_side_by_side.png   (merged bar charts)
"""

import os
import re
import sys
from PIL import Image
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# ----------------- CONFIG -----------------
DEFAULT_LOCAL = "cycling.txt"
ALT_PATH = "/mnt/data/cycling.txt"  # chat environment fallback

INPUT_FILE = DEFAULT_LOCAL if os.path.exists(DEFAULT_LOCAL) else ALT_PATH
OUT_DIR = "plots"
os.makedirs(OUT_DIR, exist_ok=True)

# ----------------- LOADER -----------------
line_re = re.compile(r'^\s*"(.*?)"\s*"(.*?)"\s*"(.*?)"\s*([0-9]+)\s*"(.*?)"\s*$')

def load_cycling(path):
    if not os.path.exists(path):
        raise FileNotFoundError(f"Input file not found: {path}")
    rows = []
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        header = f.readline()
        for raw in f:
            line = raw.strip()
            if not line:
                continue
            m = line_re.match(line)
            if not m:
                continue
            name, rclass, stage, points, sclass = m.groups()
            rows.append({
                "all_riders": name.strip(),
                "rider_class": rclass.strip(),
                "stage": stage.strip(),
                "points": int(points),
                "stage_class": sclass.strip()
            })
    df = pd.DataFrame(rows)
    if df.empty:
        raise RuntimeError("No data parsed.")
    df['rider_class'] = df['rider_class'].astype('category')
    df['stage_class'] = df['stage_class'].astype('category')

    # Order stages X1, X2, ...
    def stage_key(s):
        try:
            return int(str(s).lstrip('X').strip())
        except:
            return 999

    df['stage'] = pd.Categorical(
        df['stage'],
        categories=sorted(df['stage'].unique(), key=stage_key),
        ordered=True
    )
    return df

# ----------------- SAVE HELPER -----------------
def save_fig(fig, fname):
    path = os.path.join(OUT_DIR, fname)
    fig.tight_layout()
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)
    print("Saved:", path)
    return path

# ----------------- REQUIRED PLOTS ONLY -----------------
def plot_histogram(df):
    fig, ax = plt.subplots(figsize=(8,5))
    ax.hist(df['points'], bins=30)
    ax.set_title("Distribution of Points")
    ax.set_xlabel("Points")
    ax.set_ylabel("Frequency")
    return save_fig(fig, "hist_points.png")

def plot_bar_total_by_rider_class(df):
    agg = df.groupby('rider_class')['points'].sum().reset_index()
    agg = agg.sort_values('points', ascending=False)

    fig, ax = plt.subplots(figsize=(8,5))
    sns.barplot(data=agg, x='rider_class', y='points', ax=ax)
    ax.set_title("Total Points by Rider Class")
    ax.set_xlabel("Rider Class")
    ax.set_ylabel("Total Points")
    return save_fig(fig, "bar_total_points_by_rider_class.png")

def plot_bar_total_by_stage_class(df):
    agg = df.groupby('stage_class')['points'].sum().reset_index()
    agg = agg.sort_values('points', ascending=False)

    fig, ax = plt.subplots(figsize=(6,5))
    sns.barplot(data=agg, x='stage_class', y='points', ax=ax)
    ax.set_title("Total Points by Stage Class")
    ax.set_xlabel("Stage Class")
    ax.set_ylabel("Total Points")
    return save_fig(fig, "bar_total_points_by_stage_class.png")

def plot_top15(df):
    total_by_rider = df.groupby('all_riders')['points'].sum().sort_values(ascending=False)
    top15 = total_by_rider.head(15)

    fig, ax = plt.subplots(figsize=(8,6))
    ax.barh(top15.index[::-1], top15.values[::-1])
    ax.set_title("Top 15 Riders by Total Points")
    ax.set_xlabel("Total Points")
    return save_fig(fig, "top15_riders.png")

def plot_heatmap_top25(df):
    total_by_rider = df.groupby('all_riders')['points'].sum().sort_values(ascending=False)
    top25 = total_by_rider.head(25).index.tolist()

    pivot = df.pivot_table(
        index='all_riders',
        columns='stage',
        values='points',
        aggfunc='sum',
        fill_value=0
    )
    heat = pivot.loc[top25]

    fig, ax = plt.subplots(figsize=(12,6))
    sns.heatmap(heat, cmap="viridis", cbar_kws={'label':'Points'}, ax=ax)
    ax.set_title("Heatmap: Points by Rider (Top 25) and Stage")
    ax.set_xlabel("Stage")
    ax.set_ylabel("Rider")
    plt.xticks(rotation=90)
    return save_fig(fig, "heatmap_top25.png")

# ----------------- MERGE PLOTS -----------------
def merge_side_by_side(left_path, right_path, outname="figure2.png", gap=30):
    img1 = Image.open(left_path)
    img2 = Image.open(right_path)

    w1, h1 = img1.size
    w2, h2 = img2.size

    new_h = min(h1, h2)

    img1_resized = img1.resize((int(w1 * new_h / h1), new_h))
    img2_resized = img2.resize((int(w2 * new_h / h2), new_h))

    new_w = img1_resized.size[0] + gap + img2_resized.size[0]
    merged = Image.new("RGB", (new_w, new_h), (255,255,255))

    merged.paste(img1_resized, (0,0))
    merged.paste(img2_resized, (img1_resized.size[0] + gap, 0))

    out = os.path.join(OUT_DIR, outname)
    merged.save(out, dpi=(300,300))
    print("Saved merged image:", out)
    return out

# ----------------- MAIN -----------------
def main():
    print("Loading:", INPUT_FILE)
    df = load_cycling(INPUT_FILE)
    sns.set(style="whitegrid")

    # required plots
    p1 = plot_histogram(df)
    p2 = plot_bar_total_by_rider_class(df)
    p3 = plot_bar_total_by_stage_class(df)
    p4 = plot_top15(df)
    p5 = plot_heatmap_top25(df)

    # merge Figure 2
    left = os.path.join(OUT_DIR, "bar_total_points_by_rider_class.png")
    right = os.path.join(OUT_DIR, "bar_total_points_by_stage_class.png")
    merge_side_by_side(left, right, "figure2_rider_stage_side_by_side.png")

    print("\nAll required plots saved in:", os.path.abspath(OUT_DIR))

if __name__ == "__main__":
    main()
