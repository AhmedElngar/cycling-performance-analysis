# stats_check.py
import os
import re
import pandas as pd

INPUT = "cycling.txt"   # change if your file has a different name

if not os.path.exists(INPUT):
    raise SystemExit(f"Input file not found: {INPUT}")

lines_parsed = []
unmatched = []

pattern = re.compile(r'^\s*"(.*?)"\s*"(.*?)"\s*"(.*?)"\s*([0-9]+)\s*"(.*?)"\s*$', flags=re.UNICODE)

with open(INPUT, "r", encoding="utf-8", errors="replace") as f:
    header = f.readline()
    for lineno, raw in enumerate(f, start=2):
        line = raw.rstrip("\n\r")
        if not line.strip():
            continue
        m = pattern.match(line)
        if not m:
            unmatched.append((lineno, line))
            continue
        name, rclass, stage, pts, sclass = m.groups()
        try:
            pts_i = int(pts)
        except:
            unmatched.append((lineno, line))
            continue
        lines_parsed.append({
            "all_riders": name.strip(),
            "rider_class": rclass.strip(),
            "stage": stage.strip(),
            "points": pts_i,
            "stage_class": sclass.strip()
        })

if len(lines_parsed) == 0:
    print("No lines parsed. Sample unmatched lines (up to 10):")
    for u in unmatched[:10]:
        print(u)
    raise SystemExit("Parsing failed.")

df = pd.DataFrame(lines_parsed)

# quick cleaning / types
df['rider_class'] = df['rider_class'].astype('category')
df['stage_class'] = df['stage_class'].astype('category')
df['stage'] = df['stage'].astype('category')
df['points'] = pd.to_numeric(df['points'], errors='coerce').astype(int)

# Print required summaries
print("\n--- points.describe() ---")
print(df['points'].describe())

print("\n--- rider_class.value_counts() ---")
print(df['rider_class'].value_counts())

print("\n--- stage_class.value_counts() ---")
print(df['stage_class'].value_counts())

# Save a small CSV summary for your inspection (optional)
out_csv = "cycling_clean_summary.csv"
df.to_csv(out_csv, index=False, encoding="utf-8")
print(f"\nSaved parsed table to: {out_csv}")

# If there were unmatched lines, show up to 5 to debug
if unmatched:
    print(f"\nWarning: {len(unmatched)} lines could not be parsed. First 5 shown:")
    for ln, txt in unmatched[:5]:
        print(f" Line {ln}: {txt}")
