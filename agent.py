from __future__ import annotations

import json
import os
from typing import Any, Dict, List

from dotenv import load_dotenv
from openai import OpenAI

from schemas import BatteryAnalysisReport
from tools import BatteryAnalysisTools


SYSTEM_PROMPT = """
You are a battery trading analysis agent.
You must use the available tools to analyze the dataset.
Do not ask for the raw CSV data in the final reasoning.
Use only tool outputs as evidence.
Your goals:
1. Quantify historical revenue, perfect revenue, and revenue gap.
2. Identify one primary driver and one secondary factor behind the gap.
3. Provide exactly two practical recommendations for a battery trader.
4. Keep output concise, evidence-backed, and decision-oriented.
Return valid JSON matching the requested schema.
""".strip()


class BatteryLLMAgent:
    def __init__(self, tools: BatteryAnalysisTools, model: str | None = None):
        load_dotenv()
        self.tools = tools
        self.model = model or os.getenv("OPENAI_MODEL", "gpt-5-mini")
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    def run(self, user_prompt: str) -> BatteryAnalysisReport:
        tool_map = self.tools.tool_map()
        openai_tools = [
            {
                "type": "function",
                "name": name,
                "description": f"Battery analysis tool: {name}",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "top_n": {"type": "integer", "minimum": 1, "maximum": 50}
                    },
                    "additionalProperties": False,
                },
            }
            if name in {"identify_high_price_intervals", "find_missed_opportunities"}
            else {
                "type": "function",
                "name": name,
                "description": f"Battery analysis tool: {name}",
                "parameters": {"type": "object", "properties": {}, "additionalProperties": False},
            }
            for name in tool_map.keys()
        ]

        response = self.client.responses.create(
            model=self.model,
            input=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            tools=openai_tools,
        )

        while True:
            function_calls = [item for item in response.output if item.type == "function_call"]
            if not function_calls:
                break

            new_items: List[Dict[str, Any]] = []
            for call in function_calls:
                args = json.loads(call.arguments or "{}")
                result = tool_map[call.name](**args)
                new_items.append(
                    {
                        "type": "function_call_output",
                        "call_id": call.call_id,
                        "output": json.dumps(result, default=str),
                    }
                )

            response = self.client.responses.create(
                model=self.model,
                previous_response_id=response.id,
                input=new_items,
            )

        raw_text = response.output_text
        return BatteryAnalysisReport.model_validate_json(raw_text)
