from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Dict, List

import pandas as pd

REQUIRED_COLUMNS = {
    "SCENARIO_NAME",
    "SCHEDULE_TYPE",
    "START_DATETIME",
    "SOC",
    "CHARGE_ENERGY",
    "DISCHARGE_ENERGY",
    "PRICE_ENERGY",
    "REVENUE_ENERGY",
}


@dataclass
class BatteryDataset:
    df: pd.DataFrame


class BatteryAnalysisTools:
    def __init__(self, df: pd.DataFrame):
        missing = REQUIRED_COLUMNS - set(df.columns)
        if missing:
            raise ValueError(f"Missing required columns: {sorted(missing)}")
        self.df = df.copy()
        self.df["START_DATETIME"] = pd.to_datetime(self.df["START_DATETIME"])
        for col in ["SOC", "CHARGE_ENERGY", "DISCHARGE_ENERGY", "PRICE_ENERGY", "REVENUE_ENERGY"]:
            self.df[col] = pd.to_numeric(self.df[col], errors="coerce").fillna(0.0)

    def _subset(self, scenario: str, schedule_type: str = "cleared") -> pd.DataFrame:
        mask = (
            self.df["SCENARIO_NAME"].str.lower().eq(scenario.lower())
            & self.df["SCHEDULE_TYPE"].str.lower().eq(schedule_type.lower())
        )
        return self.df.loc[mask].sort_values("START_DATETIME").reset_index(drop=True)

    def compute_revenue_summary(self) -> Dict:
        hist = self._subset("historical")
        perf = self._subset("perfect")
        hist_rev = float(hist["REVENUE_ENERGY"].sum())
        perf_rev = float(perf["REVENUE_ENERGY"].sum())
        gap = perf_rev - hist_rev
        return {
            "historical_revenue": round(hist_rev, 2),
            "perfect_revenue": round(perf_rev, 2),
            "revenue_gap": round(gap, 2),
            "gap_pct_of_historical": round((gap / hist_rev * 100.0), 2) if hist_rev else None,
            "intervals": int(max(len(hist), len(perf))),
        }

    def identify_high_price_intervals(self, top_n: int = 10) -> Dict:
        merged = self._merge_scenarios()
        merged = merged.sort_values("PRICE_ENERGY_hist", ascending=False).head(top_n)
        rows = []
        for _, r in merged.iterrows():
            rows.append(
                {
                    "start_datetime": str(r["START_DATETIME"]),
                    "price_energy": round(float(r["PRICE_ENERGY_hist"]), 2),
                    "historical_discharge": round(float(r["DISCHARGE_ENERGY_hist"]), 4),
                    "perfect_discharge": round(float(r["DISCHARGE_ENERGY_perf"]), 4),
                    "historical_soc": round(float(r["SOC_hist"]), 4),
                    "perfect_soc": round(float(r["SOC_perf"]), 4),
                    "historical_revenue": round(float(r["REVENUE_ENERGY_hist"]), 2),
                    "perfect_revenue": round(float(r["REVENUE_ENERGY_perf"]), 2),
                }
            )
        return {"top_high_price_intervals": rows}

    def compare_dispatch(self) -> Dict:
        merged = self._merge_scenarios()
        merged["discharge_diff"] = merged["DISCHARGE_ENERGY_perf"] - merged["DISCHARGE_ENERGY_hist"]
        merged["charge_diff"] = merged["CHARGE_ENERGY_perf"] - merged["CHARGE_ENERGY_hist"]
        merged["revenue_diff"] = merged["REVENUE_ENERGY_perf"] - merged["REVENUE_ENERGY_hist"]

        return {
            "historical_total_charge": round(float(merged["CHARGE_ENERGY_hist"].sum()), 4),
            "historical_total_discharge": round(float(merged["DISCHARGE_ENERGY_hist"].sum()), 4),
            "perfect_total_charge": round(float(merged["CHARGE_ENERGY_perf"].sum()), 4),
            "perfect_total_discharge": round(float(merged["DISCHARGE_ENERGY_perf"].sum()), 4),
            "avg_abs_discharge_gap": round(float(merged["discharge_diff"].abs().mean()), 4),
            "avg_abs_charge_gap": round(float(merged["charge_diff"].abs().mean()), 4),
            "intervals_with_larger_perfect_discharge": int((merged["discharge_diff"] > 0).sum()),
            "intervals_with_larger_perfect_charge": int((merged["charge_diff"] > 0).sum()),
        }

    def analyze_state_of_charge(self) -> Dict:
        merged = self._merge_scenarios()
        merged["soc_diff"] = merged["SOC_perf"] - merged["SOC_hist"]
        high_price_threshold = merged["PRICE_ENERGY_hist"].quantile(0.9)
        hp = merged[merged["PRICE_ENERGY_hist"] >= high_price_threshold]

        return {
            "historical_avg_soc": round(float(merged["SOC_hist"].mean()), 4),
            "perfect_avg_soc": round(float(merged["SOC_perf"].mean()), 4),
            "mean_soc_difference": round(float(merged["soc_diff"].mean()), 4),
            "historical_avg_soc_during_high_price": round(float(hp["SOC_hist"].mean()), 4) if not hp.empty else None,
            "perfect_avg_soc_during_high_price": round(float(hp["SOC_perf"].mean()), 4) if not hp.empty else None,
            "historical_intervals_near_empty": int((merged["SOC_hist"] <= 0.1).sum()),
            "historical_intervals_near_full": int((merged["SOC_hist"] >= 0.9).sum()),
        }

    def find_missed_opportunities(self, top_n: int = 8) -> Dict:
        merged = self._merge_scenarios()
        merged["revenue_diff"] = merged["REVENUE_ENERGY_perf"] - merged["REVENUE_ENERGY_hist"]
        merged["missed_discharge"] = merged["DISCHARGE_ENERGY_perf"] - merged["DISCHARGE_ENERGY_hist"]
        merged["extra_charge"] = merged["CHARGE_ENERGY_perf"] - merged["CHARGE_ENERGY_hist"]
        top = merged.sort_values("revenue_diff", ascending=False).head(top_n)
        out = []
        for _, r in top.iterrows():
            out.append(
                {
                    "start_datetime": str(r["START_DATETIME"]),
                    "price_energy": round(float(r["PRICE_ENERGY_hist"]), 2),
                    "revenue_gap_interval": round(float(r["revenue_diff"]), 2),
                    "missed_discharge_mwh": round(float(r["missed_discharge"]), 4),
                    "extra_charge_mwh": round(float(r["extra_charge"]), 4),
                    "hist_soc": round(float(r["SOC_hist"]), 4),
                    "perf_soc": round(float(r["SOC_perf"]), 4),
                }
            )
        return {"top_missed_opportunities": out}

    def tool_map(self):
        return {
            "compute_revenue_summary": self.compute_revenue_summary,
            "identify_high_price_intervals": self.identify_high_price_intervals,
            "compare_dispatch": self.compare_dispatch,
            "analyze_state_of_charge": self.analyze_state_of_charge,
            "find_missed_opportunities": self.find_missed_opportunities,
        }

    def _merge_scenarios(self) -> pd.DataFrame:
        hist = self._subset("historical").copy()
        perf = self._subset("perfect").copy()
        key_cols = ["START_DATETIME"]
        merged = hist.merge(perf, on=key_cols, suffixes=("_hist", "_perf"))
        return merged


def load_csv(csv_path: str) -> pd.DataFrame:
    return pd.read_csv(csv_path)


def pretty_json(data: Dict) -> str:
    return json.dumps(data, indent=2, default=str)
