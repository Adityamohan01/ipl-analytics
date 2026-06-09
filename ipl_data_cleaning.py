"""
IPL DATA CLEANING SCRIPT
========================
Cleans matches.csv and deliveries.csv downloaded from Kaggle (2008-2024 dataset).
Outputs: matches_clean.csv and deliveries_clean.csv — ready for SQL import & EDA.

Fixes applied:
  1. Column rename  : 'batter' → 'batsman' in deliveries
  2. Season format  : '2007/08', '2009/10', '2020/21' → clean integer years
  3. Result columns : adds 'win_by_runs' & 'win_by_wickets' from result + result_margin
  4. Date parsing   : 'date' string → proper datetime
  5. Over numbering : 0-indexed overs → 1-indexed (over 0 → over 1) for readability
  6. Super over flag: 'Y'/'N' → True/False boolean
  7. Null filling   : city nulls → 'Unknown', method nulls → 'Normal'
  8. Extras type    : null extras_type → 'none' for easier filtering
  9. Derived columns: adds 'is_boundary', 'is_dot_ball', 'is_legal_delivery'
 10. Validation     : prints a full data quality report before saving
"""

import pandas as pd
import numpy as np
import os

# ─────────────────────────────────────────────
# 0.  LOAD RAW FILES
# ─────────────────────────────────────────────
print("=" * 55)
print("IPL DATA CLEANING SCRIPT")
print("=" * 55)

# Update these paths if your files are in a different folder
MATCHES_PATH    = "data/matches.csv"
DELIVERIES_PATH = "data/deliveries.csv"
OUTPUT_DIR      = "data/"

matches    = pd.read_csv(MATCHES_PATH)
deliveries = pd.read_csv(DELIVERIES_PATH)

print(f"\n✅ Loaded  matches.csv    → {matches.shape[0]:,} rows, {matches.shape[1]} columns")
print(f"✅ Loaded  deliveries.csv → {deliveries.shape[0]:,} rows, {deliveries.shape[1]} columns")


# ─────────────────────────────────────────────
# 1.  FIX: 'batter' → 'batsman'
# ─────────────────────────────────────────────
deliveries = deliveries.rename(columns={"batter": "batsman"})
print("\n[FIX 1] Renamed 'batter' → 'batsman' in deliveries")


# ─────────────────────────────────────────────
# 2.  FIX: Season format  '2007/08' → 2008
#     Rule: take the first 4 characters as the
#     start year, then convert to int.
#     Special cases like '2007/08' represent the
#     season that ran across two calendar years;
#     we keep the START year for consistency.
# ─────────────────────────────────────────────
original_seasons = matches["season"].unique()
matches["season"] = matches["season"].str[:4].astype(int)
print(f"\n[FIX 2] Cleaned season values:")
for orig in sorted(original_seasons):
    new = int(str(orig)[:4])
    marker = " ← changed" if "/" in str(orig) else ""
    print(f"         '{orig}' → {new}{marker}")


# ─────────────────────────────────────────────
# 3.  FIX: Add win_by_runs & win_by_wickets
#     Your dataset uses result + result_margin
#     instead of two separate columns.
#     We recreate the classic two-column format
#     so all SQL queries work unchanged.
# ─────────────────────────────────────────────
matches["win_by_runs"] = matches.apply(
    lambda r: int(r["result_margin"]) if r["result"] == "runs" else 0,
    axis=1
)
matches["win_by_wickets"] = matches.apply(
    lambda r: int(r["result_margin"]) if r["result"] == "wickets" else 0,
    axis=1
)
print("\n[FIX 3] Created 'win_by_runs' and 'win_by_wickets' columns")
print(f"         win_by_runs   — non-zero rows : {(matches['win_by_runs']   > 0).sum()}")
print(f"         win_by_wickets— non-zero rows : {(matches['win_by_wickets'] > 0).sum()}")


# ─────────────────────────────────────────────
# 4.  FIX: Parse 'date' to proper datetime
# ─────────────────────────────────────────────
matches["date"] = pd.to_datetime(matches["date"], errors="coerce")
print(f"\n[FIX 4] Parsed 'date' → datetime  "
      f"(range: {matches['date'].min().date()} → {matches['date'].max().date()})")


# ─────────────────────────────────────────────
# 5.  FIX: Over numbering  0-indexed → 1-indexed
#     Kaggle dataset stores over 0–19.
#     Convention (and Tableau/Excel displays) is
#     over 1–20. Fixes axis labels automatically.
# ─────────────────────────────────────────────
deliveries["over"] = deliveries["over"] + 1
print(f"\n[FIX 5] Over numbering shifted to 1-indexed "
      f"(now {deliveries['over'].min()}–{deliveries['over'].max()})")


# ─────────────────────────────────────────────
# 6.  FIX: super_over  'Y'/'N' → boolean
# ─────────────────────────────────────────────
matches["super_over"] = matches["super_over"].map({"Y": True, "N": False})
print(f"\n[FIX 6] super_over → boolean  "
      f"(True={matches['super_over'].sum()}, False={(~matches['super_over']).sum()})")


# ─────────────────────────────────────────────
# 7.  FIX: Fill known nulls in matches
# ─────────────────────────────────────────────
matches["city"]   = matches["city"].fillna("Unknown")
matches["method"] = matches["method"].fillna("Normal")
print(f"\n[FIX 7] Filled nulls: city='Unknown', method='Normal'")


# ─────────────────────────────────────────────
# 8.  FIX: extras_type nulls → 'none'
#     Makes SQL WHERE extras_type = 'none'
#     cleaner than WHERE extras_type IS NULL
# ─────────────────────────────────────────────
deliveries["extras_type"] = deliveries["extras_type"].fillna("none")
print(f"\n[FIX 8] Filled extras_type nulls → 'none'")


# ─────────────────────────────────────────────
# 9.  ADD: Derived columns in deliveries
#     These save repeated logic in every query.
# ─────────────────────────────────────────────

# is_boundary: 4 or 6 off the bat
deliveries["is_boundary"] = deliveries["batsman_runs"].isin([4, 6]).astype(int)

# is_dot_ball: legal delivery, no runs scored at all
deliveries["is_dot_ball"] = (
    (deliveries["total_runs"] == 0) &
    (deliveries["extras_type"].isin(["none", "legbyes", "byes"]))
).astype(int)

# is_legal_delivery: not a wide or no-ball
#   (used for economy rate and strike rate calculations)
deliveries["is_legal_delivery"] = (
    ~deliveries["extras_type"].isin(["wides", "noballs"])
).astype(int)

print(f"\n[FIX 9] Added 3 derived columns:")
print(f"         is_boundary        → {deliveries['is_boundary'].sum():,} boundaries")
print(f"         is_dot_ball        → {deliveries['is_dot_ball'].sum():,} dot balls")
print(f"         is_legal_delivery  → {deliveries['is_legal_delivery'].sum():,} legal deliveries")


# ─────────────────────────────────────────────
# 10. VALIDATION REPORT
# ─────────────────────────────────────────────
print("\n" + "=" * 55)
print("DATA QUALITY REPORT")
print("=" * 55)

print("\n── matches_clean ──────────────────────────")
print(f"  Rows             : {len(matches):,}")
print(f"  Seasons          : {sorted(matches['season'].unique())}")
print(f"  Date range       : {matches['date'].min().date()} → {matches['date'].max().date()}")
print(f"  Teams            : {matches['team1'].nunique()} unique teams")
print(f"  Venues           : {matches['venue'].nunique()} unique venues")
print(f"  No-result matches: {(matches['result'] == 'no result').sum()}")
print(f"  Super overs      : {matches['super_over'].sum()}")
print(f"\n  Remaining nulls:")
remaining_m = matches.isnull().sum()
remaining_m = remaining_m[remaining_m > 0]
if len(remaining_m) == 0:
    print("    ✅ No critical nulls")
else:
    for col, cnt in remaining_m.items():
        print(f"    ⚠️  {col}: {cnt} nulls")

print("\n── deliveries_clean ────────────────────────")
print(f"  Rows             : {len(deliveries):,}")
print(f"  Unique batsmen   : {deliveries['batsman'].nunique()}")
print(f"  Unique bowlers   : {deliveries['bowler'].nunique()}")
print(f"  Total runs       : {deliveries['total_runs'].sum():,}")
print(f"  Total wickets    : {deliveries['is_wicket'].sum():,}")
print(f"  Dismissal types  : {deliveries['dismissal_kind'].dropna().unique().tolist()}")
print(f"\n  Remaining nulls:")
remaining_d = deliveries.isnull().sum()
remaining_d = remaining_d[remaining_d > 0]
if len(remaining_d) == 0:
    print("    ✅ No critical nulls")
else:
    for col, cnt in remaining_d.items():
        print(f"    ℹ️  {col}: {cnt} (expected — only filled on wicket balls)")

# Quick sanity check: every delivery must join to a match
orphan_deliveries = ~deliveries["match_id"].isin(matches["id"])
print(f"\n  Join check (deliveries → matches): "
      f"{'✅ All match_ids found' if not orphan_deliveries.any() else f'⚠️ {orphan_deliveries.sum()} orphan rows'}")


# ─────────────────────────────────────────────
# 11. SAVE CLEAN FILES
# ─────────────────────────────────────────────
matches_out    = os.path.join(OUTPUT_DIR, "matches_clean.csv")
deliveries_out = os.path.join(OUTPUT_DIR, "deliveries_clean.csv")

matches.to_csv(matches_out, index=False)
deliveries.to_csv(deliveries_out, index=False)

print("\n" + "=" * 55)
print("FILES SAVED")
print("=" * 55)
print(f"  ✅ {matches_out}")
print(f"     {len(matches):,} rows | {len(matches.columns)} columns")
print(f"     New columns: win_by_runs, win_by_wickets")
print(f"\n  ✅ {deliveries_out}")
print(f"     {len(deliveries):,} rows | {len(deliveries.columns)} columns")
print(f"     New columns: is_boundary, is_dot_ball, is_legal_delivery")
print(f"     Renamed   : batter → batsman")

print("""
─────────────────────────────────────────────
NEXT STEPS
─────────────────────────────────────────────
1. Import both clean CSVs into PostgreSQL / SQLite:
     psql -c "\\COPY matches FROM 'matches_clean.csv' CSV HEADER"
     psql -c "\\COPY deliveries FROM 'deliveries_clean.csv' CSV HEADER"

2. Run the 6 SQL queries (all column names now match)

3. Open a Jupyter notebook and load the clean CSVs:
     matches    = pd.read_csv('matches_clean.csv', parse_dates=['date'])
     deliveries = pd.read_csv('deliveries_clean.csv')

4. Start Phase 3 — Python EDA & visualisations
─────────────────────────────────────────────
""")
