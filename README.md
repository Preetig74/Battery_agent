# Battery Performance Agent

A runnable Python project for a tool-using LLM agent that analyzes battery storage performance data and produces concise, evidence-backed trader recommendations.

## Recommended tools used
- **Python 3.10+**
- **pandas** for data analysis
- **OpenAI Responses API** for tool-calling agent behavior
- **pydantic** for structured outputs
- **python-dotenv** for environment variables

This project is intentionally framework-light so you can explain the agent workflow clearly in an interview or take-home.

## What the agent does
The agent does **not** read raw CSV rows directly in one prompt. Instead it:
1. Loads and validates the dataset
2. Calls custom analysis tools
3. Uses tool outputs to determine:
   - historical revenue
   - perfect revenue
   - performance gap
   - primary driver
   - secondary driver
   - two practical recommendations
4. Returns a structured trader-style report

## Project structure
- `main.py` - CLI entrypoint
- `agent.py` - tool-calling agent workflow
- `tools.py` - custom battery analysis tools
- `schemas.py` - output schema
- `sample_data/sample_battery_day.csv` - small example dataset with the required schema
- `example_output.md` - sample prompt and sample output
- `requirements.txt` - Python dependencies
- `.env.example` - environment variables template

## Setup
```bash
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
copy .env.example .env
```

Add your API key to `.env`:
```env
OPENAI_API_KEY=your_key_here
OPENAI_MODEL=gpt-5-mini
```

## Run
Using the included sample file:
```bash
python main.py --csv sample_data/sample_battery_day.csv
```

Using your real take-home CSV:
```bash
python main.py --csv path/to/your_file.csv
```

## Notes for your submission
- Replace the sample CSV with the real CSV from the take-home.
- The code is written to generalize to any CSV with the same schema.
- If you want to avoid any framework discussion, say this is a **tool-using LLM orchestrator** built with native function-calling.

## High-level approach
### 1. Data validation
The script validates expected columns and normalizes timestamps.

### 2. Tool layer
The agent can call these tools:
- `compute_revenue_summary`
- `identify_high_price_intervals`
- `compare_dispatch`
- `analyze_state_of_charge`
- `find_missed_opportunities`

### 3. Agent reasoning workflow
The LLM receives only:
- user task
- schema
- tool definitions
- tool results

It uses those results to produce concise, evidence-backed conclusions.

## How the agent uses tools
Typical tool flow:
1. `compute_revenue_summary`
2. `identify_high_price_intervals`
3. `compare_dispatch`
4. `analyze_state_of_charge`
5. `find_missed_opportunities`

Then it synthesizes:
- main driver of the gap
- secondary factor
- recommendations with tradeoffs

## Submission tips
Good libraries you can mention if asked "what tools can I use?"
- `pandas` - tabular analysis
- `numpy` - numeric ops
- `openai` - function-calling agent
- `pydantic` - structured outputs
- `python-dotenv` - secrets management

You *could* also use LangGraph or LangChain, but for a short take-home this lighter approach is easier to explain and debug.
