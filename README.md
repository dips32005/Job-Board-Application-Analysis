# Job-board applications analysis (July–September 2026)

## Contents
- `analyze.py`: reproducible analysis script.
- `cleaned_applications.csv`: cleaned 1,200-row dataset.
- `source_hire_rates.csv`: overall hires per 100 applications by source.
- `role_source_hire_rates_pct.csv`: source hire rates within each role.
- `shortlisting_by_steps.csv`: shortlist rate for all-4 vs 0–3 steps.
- `paid_vs_unpaid_reply.csv`: reply speed and no-reply rates by stipend group.
- `paid_vs_unpaid_reply.png`: chart for question 3.
- `manager_note.txt`: concise manager summary.

## Re-run
Install dependencies with `pip install pandas numpy matplotlib`, then run:
`python analyze.py job-board-applications.csv`

The script writes the four summary CSVs and chart into the current directory.

## Cleaning decisions
1. Removed 6 exact duplicate rows (1,206 input rows -> 1,200).
2. Filled 15 missing `source` values with `unknown`; retained these rows in the overall dataset and denominators.
3. Normalized `work_mode` to lowercase and converted `on-site` to `on_site`.
4. Parsed `applied_on` as a date.

No negative stipends, invalid `steps_done` values, negative reply times, or observed hired/interviewed-without-shortlisting inconsistencies were found. Missing reply time is interpreted as no reply recorded by the data snapshot, not proof a reply will never arrive.

## Interpretation cautions
This is synthetic data, not evidence about a real job board. The source/role combinations have uneven sample sizes; some rates are based on very few applications. The observed association between completing all steps and shortlisting is not causal.

## Visualization

The following chart compares response times and no-reply rates for paid and unpaid applications.

![Paid vs Unpaid Reply Analysis](./paid_vs_unpaid_reply.png)
