"""
Reproduce the July–September 2026 job-board application analysis.
Run: python analyze.py job-board-applications.csv
Requires: pandas, numpy, matplotlib
"""
import sys
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

input_file = sys.argv[1] if len(sys.argv) > 1 else "job-board-applications.csv"
df = pd.read_csv(input_file)
original_rows = len(df)

# Clean: remove exact duplicate records; preserve missing sources as "unknown".
df = df.drop_duplicates().copy()
df["applied_on"] = pd.to_datetime(df["applied_on"], errors="coerce")
df["work_mode"] = (df["work_mode"].astype("string").str.strip().str.lower()
                   .replace({"on-site": "on_site"}))
df["source"] = df["source"].fillna("unknown").astype("string").str.strip().str.lower()
for col in ["role_category", "shortlisted", "interviewed", "hired"]:
    df[col] = df[col].astype("string").str.strip()

# 1. Hires per 100 applications by source, overall and within role.
source = df.groupby("source").agg(
    applications=("application_id", "size"),
    hires=("hired", lambda s: (s == "yes").sum())
)
source["hires_per_100"] = source["hires"] / source["applications"] * 100
source.sort_values("hires_per_100", ascending=False).to_csv("source_hire_rates.csv")

counts = df.pivot_table(index="role_category", columns="source",
                        values="application_id", aggfunc="count", fill_value=0)
hires = df.pivot_table(index="role_category", columns="source",
                       values="hired", aggfunc=lambda s: (s == "yes").sum(),
                       fill_value=0)
(hires / counts * 100).to_csv("role_source_hire_rates_pct.csv")

# 2. Shortlist rates: all 4 steps vs 0–3.
steps = df.assign(all_4=df["steps_done"].eq(4)).groupby("all_4").agg(
    applications=("application_id", "size"),
    shortlisted=("shortlisted", lambda s: (s == "yes").sum())
)
steps["shortlist_rate_pct"] = steps["shortlisted"] / steps["applications"] * 100
steps.to_csv("shortlisting_by_steps.csv")

# 3. Paid/unpaid reply speed among replies and no-reply share across all applications.
df["paid_group"] = np.where(df["stipend_inr_month"] > 0, "Paid", "Unpaid")
reply = df.groupby("paid_group").agg(
    applications=("application_id", "size"),
    replied=("days_to_first_reply", lambda s: s.notna().sum()),
    never_replied=("days_to_first_reply", lambda s: s.isna().sum()),
    never_reply_pct=("days_to_first_reply", lambda s: s.isna().mean() * 100),
    mean_days_replied=("days_to_first_reply", "mean"),
    median_days_replied=("days_to_first_reply", "median")
)
reply.to_csv("paid_vs_unpaid_reply.csv")

# One figure with the two key response measures.
fig, ax = plt.subplots(1, 2, figsize=(10, 4.8))
groups = ["Paid", "Unpaid"]
med = [reply.loc[g, "median_days_replied"] for g in groups]
nr = [reply.loc[g, "never_reply_pct"] for g in groups]
b = ax[0].bar(groups, med)
ax[0].set_title("Median days to first reply (replied applications)")
ax[0].set_ylabel("Days")
for bar, val in zip(b, med):
    ax[0].text(bar.get_x()+bar.get_width()/2, val+.12, f"{val:.0f} days", ha="center")
b = ax[1].bar(groups, nr)
ax[1].set_title("Applications with no reply")
ax[1].set_ylabel("Share of applications (%)")
for bar, val in zip(b, nr):
    ax[1].text(bar.get_x()+bar.get_width()/2, val+.8, f"{val:.1f}%", ha="center")
fig.suptitle("Paid vs unpaid application response")
fig.tight_layout()
fig.savefig("paid_vs_unpaid_reply.png", dpi=180, bbox_inches="tight")
print(f"Input rows: {original_rows}; after exact-deduplication: {len(df)}")
print("\\nHire rates by source:\\n", source.sort_values("hires_per_100", ascending=False))
print("\\nShortlisting by completion:\\n", steps)
print("\\nPaid/unpaid response:\\n", reply)
