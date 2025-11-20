README

This project contains the full statistical analysis for the cycling performance dataset provided in the MSc Data Science admission task at TU Dortmund University.
The work includes:

Data loading and preprocessing

Descriptive statistics

Visualizations (histograms, bar charts, heatmaps)

Inferential analysis (ANOVA, Kruskal–Wallis, Tukey HSD, two-way ANOVA)

All figures and statistical outputs used in the report were generated directly from the included Python scripts.

Files Included

run_analysis.py – Main analysis script used to load the dataset, generate summary statistics, produce plots, and run all statistical tests.

mergeplots.py – Utility script used to combine selected figures into merged visuals.

cycling.txt – The raw dataset used in the analysis.

plots/ – Folder containing all generated figures used in the report.

Final Report for Data Science Master's.docx – The full written statistical report.

How to Reproduce the Analysis

Create a virtual environment (optional).

Install required Python packages (Pandas, NumPy, Matplotlib, Seaborn, SciPy, statsmodels).

Run the main script:

python run_analysis.py


All plots will be saved into the plots/ directory.
