
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from statsmodels.stats.oneway import anova_oneway

# Paths
DATA_PATH = Path("outputs/flights_cleaned.csv")
OUTPUT_DIR = Path("outputs/week3")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Load data
df = pd.read_csv(DATA_PATH)

# Validate required columns
required = ["DAY_OF_WEEK", "ARRIVAL_DELAY"]
missing_columns = [c for c in required if c not in df.columns]

if missing_columns:
    raise ValueError(f"Missing required columns: {missing_columns}")

# Prepare analysis data without changing the original dataset
data = df[required].copy()
data["DAY_OF_WEEK"] = pd.to_numeric(
    data["DAY_OF_WEEK"], errors="coerce"
)
data["ARRIVAL_DELAY"] = pd.to_numeric(
    data["ARRIVAL_DELAY"], errors="coerce"
)
data = data.dropna(subset=required)
data = data[data["DAY_OF_WEEK"].isin(range(1, 8))]

groups = [
    data.loc[data["DAY_OF_WEEK"] == day, "ARRIVAL_DELAY"]
    for day in range(1, 8)
]

if any(len(group) < 2 for group in groups):
    raise ValueError("Not enough observations in one or more day groups.")

# Descriptive statistics
summary = (
    data.groupby("DAY_OF_WEEK")["ARRIVAL_DELAY"]
    .agg(["count", "mean", "std", "median"])
    .reset_index()
)
summary.to_csv(OUTPUT_DIR / "descriptive_statistics.csv", index=False)

print("\nDescriptive statistics:")
print(summary.round(3).to_string(index=False))
print(f"\nRows included in analysis: {len(data):,}")
print(f"Rows excluded due to missing/invalid values: {len(df) - len(data):,}")

# Hypotheses
print("\nH0: Mean arrival delay is equal across all seven day groups.")
print("H1: At least one group's mean arrival delay differs.")
alpha = 0.05

# ANOVA assumptions: sample-based checks
levene_stat, levene_p = stats.levene(*groups, center="median")
print(f"\nLevene test: statistic={levene_stat:.4f}, p={levene_p:.6g}")

# Conventional one-way ANOVA
f_stat, p_value = stats.f_oneway(*groups)
print(f"One-way ANOVA: F={f_stat:.4f}, p={p_value:.6g}")

# Welch ANOVA, which does not require equal group variances
welch_result = anova_oneway(
    data["ARRIVAL_DELAY"],
    groups=data["DAY_OF_WEEK"],
    use_var="unequal"
)
print(
    f"Welch ANOVA: F={welch_result.statistic:.4f}, "
    f"p={welch_result.pvalue:.6g}"
)

# Effect size: eta-squared for conventional ANOVA
grand_mean = data["ARRIVAL_DELAY"].mean()
ss_between = sum(
    len(group) * (group.mean() - grand_mean) ** 2
    for group in groups
)
ss_total = ((data["ARRIVAL_DELAY"] - grand_mean) ** 2).sum()
eta_squared = ss_between / ss_total if ss_total else float("nan")
print(f"Eta-squared: {eta_squared:.6f}")

# Interpret Welch ANOVA as the primary result
if welch_result.pvalue < alpha:
    conclusion = (
        "Reject H0: evidence indicates that mean arrival delays "
        "are not all equal across day-of-week groups."
    )
else:
    conclusion = (
        "Fail to reject H0: insufficient evidence that mean arrival "
        "delays differ across day-of-week groups."
    )
print("\nConclusion:", conclusion)

# Save numerical results
with open(OUTPUT_DIR / "test_results.txt", "w", encoding="utf-8") as f:
    f.write("Week 3: Flight Arrival Delay Hypothesis Testing\n")
    f.write(f"Rows analyzed: {len(data)}\n")
    f.write(f"Levene statistic: {levene_stat}\nLevene p-value: {levene_p}\n")
    f.write(f"ANOVA F-statistic: {f_stat}\nANOVA p-value: {p_value}\n")
    f.write(
        f"Welch ANOVA F-statistic: {welch_result.statistic}\n"
        f"Welch ANOVA p-value: {welch_result.pvalue}\n"
    )
    f.write(f"Eta-squared: {eta_squared}\n")
    f.write(f"Conclusion: {conclusion}\n")

# Visualization 1: mean delay and 95% confidence intervals
plt.figure(figsize=(9, 5))
sns.barplot(
    data=data,
    x="DAY_OF_WEEK",
    y="ARRIVAL_DELAY",
    errorbar=("ci", 95)
)
plt.title("Mean Arrival Delay by Day-of-Week Code")
plt.xlabel("Day-of-week code (confirm mapping before naming weekdays)")
plt.ylabel("Arrival delay (minutes)")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "mean_delay_by_day.png", dpi=300)
plt.close()

# Visualization 2: delay distributions, clipped to readable range
plot_data = data[
    data["ARRIVAL_DELAY"].between(-60, 180)
].copy()
plt.figure(figsize=(10, 5))
sns.boxplot(data=plot_data, x="DAY_OF_WEEK", y="ARRIVAL_DELAY")
plt.title("Arrival Delay Distribution by Day-of-Week Code")
plt.xlabel("Day-of-week code")
plt.ylabel("Arrival delay (minutes; displayed range -60 to 180)")
plt.tight_layout()
plt.savefig(OUTPUT_DIR / "delay_distribution_by_day.png", dpi=300)
plt.close()

print(f"\nResults and charts saved in: {OUTPUT_DIR}")


from itertools import combinations
from statsmodels.stats.multitest import multipletests

# Pairwise Welch t-tests with Holm correction
pairwise_results = []

for day_a, day_b in combinations(range(1, 8), 2):
    group_a = data.loc[
        data["DAY_OF_WEEK"] == day_a, "ARRIVAL_DELAY"
    ]
    group_b = data.loc[
        data["DAY_OF_WEEK"] == day_b, "ARRIVAL_DELAY"
    ]

    test = stats.ttest_ind(
        group_a, group_b, equal_var=False
    )

    pairwise_results.append({
        "day_a": day_a,
        "day_b": day_b,
        "mean_a": group_a.mean(),
        "mean_b": group_b.mean(),
        "mean_difference_a_minus_b": group_a.mean() - group_b.mean(),
        "p_raw": test.pvalue
    })

results = pd.DataFrame(pairwise_results)

results["p_holm"] = multipletests(
    results["p_raw"], method="holm"
)[1]

results["significant_0.05"] = results["p_holm"] < 0.05

results.to_csv(
    OUTPUT_DIR / "pairwise_welch_tests.csv", index=False
)

print("\nPairwise Welch tests with Holm correction:")
print(results.round(6).to_string(index=False))
