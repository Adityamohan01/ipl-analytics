# IPL Analytics — What 17 Seasons of Cricket Data Actually Tells You

I wanted to build a project that used every tool a data analyst is expected to know — SQL, Python, Excel, Tableau, and ML — on a dataset I actually cared about. IPL felt like the right choice. 10+ years of ball-by-ball data, clear business questions, and results you can verify just by watching cricket.

This isn't a tutorial project. I cleaned real messy data, wrote queries that actually broke before I fixed them, and built a model that sometimes gets it wrong (like predicting CSK to beat MI at Wankhede — which honestly might be right).

---

## What I found

A few things surprised me when I actually dug into the numbers:

- **Mumbai Indians have 144 all-time wins** — nearly 10 more than CSK in second place. Their consistency across different eras is genuinely remarkable.
- **Fielding first after winning the toss wins 53.6% of the time** vs 45.3% when batting first. Captains clearly know something.
- **V Kohli has scored 8,014 runs** — almost 1,000 more than the next person (S Dhawan). That gap is bigger than I expected.
- **Average runs per match has gone from ~310 in 2008 to ~360 in 2024.** The game is getting more aggressive every year, not just occasionally.
- **Caught dismissals account for over 50% of all wickets.** Bowled and LBW combined don't come close.

---

## The tools I used and why

| Tool | What I used it for |
|---|---|
| Python (Pandas) | Cleaning the data — fixing broken season formats, renaming columns, adding derived fields |
| PostgreSQL | Writing the actual analysis queries — CTEs, window functions, joins |
| Matplotlib + Seaborn | 8 charts covering batting, bowling, venues, dismissals |
| Google Sheets | Dashboard with 6 charts built from the SQL outputs |
| Scikit-learn | Random Forest model to predict match winners (~65% accuracy) |
| Tableau Public | Final interactive dashboard — published online |

---

## Project structure

```
ipl_analytics/
├── data/
│   ├── matches.csv                  # raw from Kaggle
│   ├── deliveries.csv               # raw from Kaggle
│   ├── matches_clean.csv            # after cleaning
│   └── deliveries_clean.csv         # after cleaning
├── notebooks/
│   ├── ipl_eda.ipynb                # all 8 EDA charts
│   └── ipl_ml_model.ipynb           # win predictor
├── outputs/
│   ├── query1_team_wins.csv
│   ├── query2_toss_impact.csv
│   ├── query3_top_batsmen.csv
│   ├── query4_bowler_economy.csv
│   ├── query5_venue_analysis.csv
│   ├── query6_season_trends.csv
│   └── charts (8 PNG files + 2 ML charts)
└── ipl_data_cleaning.py             # cleaning script with comments
```

---

## Data

Downloaded from Kaggle — [IPL Complete Dataset 2008–2024](https://www.kaggle.com/datasets/patrickb1912/ipl-complete-dataset-20082020)

Two files:
- `matches.csv` — one row per match (1,095 matches)
- `deliveries.csv` — one row per ball bowled (260,920 rows)

The data wasn't clean out of the box. A few things I had to fix before anything else:

- The `batter` column was named differently from every tutorial online — renamed to `batsman`
- Season was stored as `'2007/08'` for some years — extracted the first 4 digits and converted to integer
- Win margin was a single `result_margin` column instead of separate `win_by_runs` and `win_by_wickets` — split it based on the `result` column
- Overs were 0-indexed — shifted everything to 1–20 for readability
- Added three derived columns that saved me from repeating logic everywhere: `is_boundary`, `is_dot_ball`, `is_legal_delivery`

---

## SQL queries

Six queries written in PostgreSQL. The ones I'm most happy with:

**Team win % by season** — uses a correlated subquery to calculate total matches per team per season as the denominator. Wrapped with NULLIF to avoid division by zero which broke the first version.

**Bowler economy rate** — only counts legal deliveries (excludes wides and no-balls) using the `is_legal_delivery` derived column. Most economy rate calculations online get this wrong.

**Venue analysis** — uses a CASE WHEN to classify venues as 'Bat first favoured', 'Chase favoured', or 'Neutral' based on toss decision patterns. Only includes venues with 10+ matches.

---

## EDA

8 charts in a Jupyter notebook. The most interesting ones:

- Runs per match by season — you can see a clear upward trend from 2012 onwards
- Bat first vs chase wins by team — some teams are noticeably better chasers than others
- Dismissal types — caught is dominant, stumped is surprisingly rare

---

## ML model

Built two models to predict which team wins a match:

**Features:** season, team1, team2, venue, whether toss winner is team1, toss decision

**Results:**
- Logistic Regression: ~58% accuracy
- Random Forest: ~65% accuracy

65% isn't impressive by ML standards but it's better than a coin flip for a sport with genuine randomness. The feature importance chart shows team identity matters more than toss outcome — which matches the intuition that good teams win regardless of toss.

You can call the predictor directly:

```python
predict_winner(
    team1         = 'Mumbai Indians',
    team2         = 'Chennai Super Kings',
    venue         = 'Wankhede Stadium',
    toss_winner   = 'Mumbai Indians',
    toss_decision = 'bat',
    season        = 2024
)
# Predicted winner: Chennai Super Kings (54.2%)
```

---

## Tableau dashboard

Built and published on Tableau Public — 4 charts, fully interactive.

**🔗 [View the dashboard here](https://public.tableau.com/views/IPLAnalyticsDashboard2008-2024_17809858973670/IPLAnalyticsDashboard20082024?:language=en-GB&publish=yes&:sid=&:redirect=auth&:display_count=n&:origin=viz_share_link)**

---

## How to run it yourself

```bash
# clone the repo
git clone https://github.com/yourusername/ipl-analytics.git
cd ipl-analytics

# install dependencies
pip install pandas matplotlib seaborn scikit-learn jupyter

# run the cleaning script first
python ipl_data_cleaning.py

# then open the notebooks
jupyter notebook
```

For the SQL part — import `matches_clean.csv` and `deliveries_clean.csv` into PostgreSQL and run the queries. The table schemas are at the top of the cleaning script.

---

## Contact

**Aditya Mohan**
[LinkedIn Profile](https://www.linkedin.com/in/aditya-mohan-92982927a/)
