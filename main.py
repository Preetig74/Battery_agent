from __future__ import annotations

import argparse
import json
import os
from textwrap import dedent

from agent import BatteryLLMAgent
from tools import BatteryAnalysisTools, load_csv, pretty_json


DEFAULT_PROMPT = dedent(
    """
    Analyze one week of battery performance data and produce a concise trader decision-support report.

    Requirements:
    - Quantify total historical revenue, total perfect revenue, and total performance gap.
    - Identify one primary driver and one secondary factor behind the gap.
    - For each driver, include a short explanation and evidence from tool outputs.
    - Provide exactly two actionable recommendations with expected benefit and one tradeoff each.
    - Keep the tone practical and concise.
    """
).strip()


def main() -> None:
    parser = argparse.ArgumentParser(description="Battery performance LLM agent")
    parser.add_argument("--csv", required=True, help="Path to battery CSV")
    parser.add_argument("--prompt", default=DEFAULT_PROMPT, help="User prompt for the agent")
    parser.add_argument("--dry-run", action="store_true", help="Run tools only and print summaries")
    args = parser.parse_args()

    df = load_csv(args.csv)
    tools = BatteryAnalysisTools(df)

    if args.dry_run:
        print("=== compute_revenue_summary ===")
        print(pretty_json(tools.compute_revenue_summary()))
        print("\n=== identify_high_price_intervals ===")
        print(pretty_json(tools.identify_high_price_intervals()))
        print("\n=== compare_dispatch ===")
        print(pretty_json(tools.compare_dispatch()))
        print("\n=== analyze_state_of_charge ===")
        print(pretty_json(tools.analyze_state_of_charge()))
        print("\n=== find_missed_opportunities ===")
        print(pretty_json(tools.find_missed_opportunities()))
        return

    agent = BatteryLLMAgent(tools=tools, model=os.getenv("OPENAI_MODEL", "gpt-5-mini"))
    report = agent.run(args.prompt)
    print(report.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
