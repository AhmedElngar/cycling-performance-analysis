# debug_inspect.py
import os
import pandas as pd
from pathlib import Path

def show_file_head(path, n=20):
    print(f"\n--- First {n} lines of {path} ---")
    try:
        with open(path, "r", encoding="utf-8") as f:
            for i, ln in enumerate(f):
                print(f"{i+1:03d}: {ln.rstrip()}")
                if i >= n-1:
                    break
    except Exception as e:
        print("Error reading file:", e)

# prefer cleaned file if exists
p_clean = Path("cycling_cleaned_pipe.txt")
p_orig1 = Path("cycling.txt")
p_orig2 = Path("cycling.txt.txt")

if p_clean.exists():
    show_file_head(p_clean, n=20)
else:
    if p_orig1.exists():
        show_file_head(p_orig1, n=20)
    elif p_orig2.exists():
        show_file_head(p_orig2, n=20)
    else:
        print("No cycling file found (looked for cycling_cleaned_pipe.txt, cycling.txt, cycling.txt.txt).")

# Try to read the cleaned file into pandas
read_path = None
if p_clean.exists():
    read_path = p_clean
elif p_orig1.exists():
    read_path = p_orig1
elif p_orig2.exists():
    read_path = p_orig2

if read_path is None:
    print("\nNo file available to inspect with pandas.")
else:
    print(f"\nReading with pandas from: {read_path}")
    try:
        df = pd.read_csv(read_path, sep="|", header=0, engine="python")
    except Exception as e:
        print("Error reading with sep='|':", e)
        try:
            df = pd.read_csv(read_path, engine="python")
            print("Read with engine='python' and default sep (auto-detected).")
        except Exception as e2:
            print("Second read attempt failed:", e2)
            df = None

    if df is not None:
        # normalize column names
        df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]
        print("\nColumns detected:", df.columns.tolist())
        print("\nFirst 8 rows (pandas):")
        print(df.head(8).to_string(index=False))
        # If points exists show details
        if 'points' in df.columns:
            print("\n--- points column info ---")
            print("dtype:", df['points'].dtype)
            # show first 50 raw values (as strings)
            print("First 50 raw points values:")
            print(df['points'].astype(str).head(50).tolist())
            try:
                # attempt numeric conversion without fillna
                pnum = pd.to_numeric(df['points'], errors='coerce')
                print("\nConverted numeric summary (coerce NaNs):")
                print(pnum.describe())
                print("\nUnique numeric values (up to 50):")
                print(pd.Series(pnum.unique()).dropna().tolist()[:50])
                print("\nTop counts for points (string form):")
                print(df['points'].astype(str).value_counts().head(30))
            except Exception as e:
                print("Error converting points to numeric:", e)
        else:
            print("\nNo 'points' column found in the DataFrame.")
        # show rider_class / stage_class info if present
        for col in ['rider_class', 'stage_class', 'all_riders', 'stage']:
            if col in df.columns:
                print(f"\nColumn '{col}' unique values (head 20):")
                try:
                    print(df[col].astype(str).value_counts().head(20))
                except Exception as e:
                    print("Error showing values:", e)
    else:
        print("DataFrame could not be created.")
