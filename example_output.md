# Example input prompt

```text
Analyze one week of battery performance data and produce a concise trader decision-support report.
Quantify total historical revenue, total perfect revenue, and total performance gap.
Identify one primary driver and one secondary factor behind the gap.
Provide exactly two actionable recommendations with expected benefit and one tradeoff each.
```

# Example output

```json
{
  "historical_revenue": 8421.3,
  "perfect_revenue": 10597.8,
  "revenue_gap": 2176.5,
  "primary_driver": {
    "title": "Under-dispatch during peak price intervals",
    "explanation": "The perfect scenario discharged more energy during the highest-priced intervals, capturing materially higher revenue when price spreads were strongest.",
    "evidence": [
      "Perfect revenue exceeded historical revenue by 2176.5.",
      "Several top price intervals show higher perfect discharge than historical discharge.",
      "Missed opportunity intervals are concentrated in the upper tail of prices."
    ],
    "supporting_factors": [
      "Historical SOC was lower during some high-price intervals.",
      "The dispatch gap is more pronounced on high-price spikes than on average intervals."
    ]
  },
  "secondary_driver": {
    "title": "SOC positioning reduced flexibility",
    "explanation": "Historical operation appears to have entered some high-value windows with less available stored energy, reducing the ability to fully monetize price spikes.",
    "evidence": [
      "Average historical SOC during high-price intervals is below the perfect scenario.",
      "Historical intervals near empty are more frequent than ideal dispatch would suggest."
    ],
    "supporting_factors": [
      "Charging timing may not have aligned with later scarcity pricing.",
      "Operational conservatism may have reduced downside risk but capped upside."
    ]
  },
  "recommendations": [
    {
      "action": "Add a price-spike capture rule to discharge more aggressively in the top decile of prices when SOC is available.",
      "reasoning": "The largest missed intervals are concentrated in very high-price periods.",
      "expected_benefit": "Improves realized revenue and narrows the gap versus perfect foresight in the most valuable windows.",
      "tradeoff": "Can increase risk of depleting SOC too early if later price spikes are even higher."
    },
    {
      "action": "Improve SOC pre-positioning before expected high-value periods using short-horizon forecasts and stricter charge timing thresholds.",
      "reasoning": "Historical SOC appears too low during some top-priced intervals.",
      "expected_benefit": "Increases flexibility to discharge when prices are strongest.",
      "tradeoff": "May reduce participation in earlier moderate-value opportunities."
    }
  ],
  "executive_summary": "Historical operation underperformed the perfect benchmark primarily because it captured less discharge revenue during the highest-price intervals, with suboptimal SOC positioning acting as a secondary constraint."
}
```
