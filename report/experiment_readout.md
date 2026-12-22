# Night fee experiment | Eight weeks

**The waiver increased frequency, at a cost.** Free delivery generated 0.0966 more orders per assigned user and reduced night contribution by INR 19.17 per assignment. Holding shared store costs fixed, the reduction was INR 12.48. The experiment identifies the effect of the waiver within the operating network. It cannot establish the effect of launching night delivery.

## Assignment and balance

| Market | Control | Free | 50:50 chi-square p |
|---|---:|---:|---:|
| All | 20,902 | 21,098 | .339 |
| Bengaluru | 7,119 | 7,255 | .257 |
| Gurugram | 3,798 | 3,729 | .426 |
| Hyderabad | 3,731 | 3,727 | .963 |
| Mumbai | 6,254 | 6,387 | .237 |

All 13,589 control night deliveries charged INR 25. All 15,754 treatment deliveries charged zero.

| Pre-launch measure | Control | Free | Welch p | Mann-Whitney p |
|---|---:|---:|---:|---:|
| Deliveries per user | 3.414 | 3.408 | .826 | .547 |
| Gross GMV per user | 1,972.91 | 1,961.78 | .534 | .769 |
| Days since signup at launch | 256.57 | 253.62 | .00885 | .00887 |

The free arm has slightly newer accounts. This can occur by chance across multiple checks. Regressing night counts on assignment, tenure, prior orders, prior GMV and city indicators gives +0.0968 orders per user (HC1 robust 95% CI 0.0672 to 0.1264). The unadjusted randomized estimate remains primary.

## Effects

| Night metric | Control | Free | Difference | 95% bootstrap CI for difference | p |
|---|---:|---:|---:|---:|---:|
| Conversion % | 21.175 | 21.528 | +0.353 pp | -0.423 to 1.113 | .377 |
| Orders per assignment | 0.65013 | 0.74671 | +0.09658 | 0.06722 to 0.12645 | <.001 |
| AOV in INR | 474.54 | 475.54 | +0.99 | -4.21 to 6.38 | .708 |
| Contribution per assignment | -5.41 | -24.58 | -19.17 | -20.51 to -17.85 | <.001 |
| Contribution per order | -8.31 | -32.91 | -24.60 | -26.16 to -22.95 | <.001 |

Orders per assignment rose 14.85% (bootstrap 95% CI 10.12% to 19.87%). AOV and margin per order depend on who purchased. They are conditional mix measures. Positive relative ratios on negative margin baselines in the [full export](experiment_results.json) indicate larger losses. Use INR differences for decisions.

## Did lift persist?

Average weekly lift was 31.90% in weeks 1–2 and 3.67% in weeks 7–8. The change was -28.23 percentage points (95% CI -35.95 to -20.58, p < .001). The absolute change was -0.0222 orders per user per week (95% CI -0.0278 to -0.0164). Week eight alone was consistent with either modest benefit or harm. This pattern supports fading response. Persistence after offer removal remains unmeasured.

[All weekly means, lifts and intervals](experiment_weekly.csv) · [Methods and code](../src/experiment_analysis.py)

We resample whole users within each arm 5,000 times, keeping their weeks together, including non-buyers. Intervals use bootstrap percentiles. Tests use two-sided Welch comparisons of user outcomes or linearized ratio scores, with a pooled two-proportion z test for conversion. The relative time contrast uses a normal test with bootstrap standard error. The absolute contrast compares within-user changes across arms. Secondary comparisons are exploratory. Realized store allocations remain fixed, so uncertainty excludes possible network spillovers. The PDF uses bootstrap intervals. The earlier analytical intervals and four-week comparison remain in effects.csv at repository root.

