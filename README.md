# ai-csv-analyzer

Ask plain English questions about any CSV file using Claude AI.

```
$ python analyzer.py sales.csv "Which region had the highest revenue?"

The North region had the highest revenue at $11,100, followed by South at $10,050.
```

## Features

- **Natural language queries** — no SQL, no formulas
- **Instant stats** — auto-calculates min/max/avg for numeric columns
- **Interactive mode** — ask multiple questions in one session
- **Model choice** — use Haiku (fast/cheap), Sonnet, or Opus
- **JSON output** — pipe results to other tools

## Requirements

- Python 3.8+
- Anthropic API key (`ANTHROPIC_API_KEY` environment variable)

## Install

```bash
pip install anthropic
```

No other dependencies — uses Python's built-in `csv` module.

## Usage

```bash
# Single question
python analyzer.py data.csv "What is the average order value?"

# Interactive mode
python analyzer.py data.csv --interactive

# Use Sonnet for complex analysis
python analyzer.py data.csv "Find outliers in the revenue column" --model sonnet

# JSON output
python analyzer.py data.csv "Total sales by region" --json
```

## Model Selection

| Flag | Model | Best For | Cost |
|------|-------|----------|------|
| `--model haiku` | claude-haiku-4-5 | Simple counts, sums | Cheapest |
| `--model sonnet` | claude-sonnet-4-6 | Analysis, patterns | Balanced |
| `--model opus` | claude-opus-4-6 | Complex reasoning | Most capable |

Default is `haiku` to minimize cost.

## Examples

```bash
# Sales analysis
python analyzer.py sales_q1.csv "Which product had the highest growth?"

# Lead enrichment
python analyzer.py leads.csv "Summarize the lead sources and their conversion rates"

# Survey data
python analyzer.py survey.csv "What are the most common pain points mentioned?"

# Financial data
python analyzer.py expenses.csv "Which categories are over budget?"
```

## Environment Setup

```bash
export ANTHROPIC_API_KEY="your-key-here"
```

Or create a `.env` file (use `python-dotenv` to load it).

## License

MIT
