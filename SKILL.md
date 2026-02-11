# codecount-cli

Count lines of code, comments, and blanks by language.

## Quick Reference

| Command | What it does |
|---------|-------------|
| `codecount .` | Count all files in directory |
| `codecount . --top 10` | Top 10 languages by code lines |
| `codecount src/` | Count specific directory |
| `codecount file.py` | Count single file |
| `codecount . -l python` | Filter by language |
| `codecount . --json` | JSON output |
| `codecount . --csv` | CSV output |
| `codecount . --by-file` | Per-file breakdown |
| `codecount --languages` | List 50+ supported languages |

## JSON Output Shape

```json
{
  "languages": {
    "Python": {"files": 4, "code": 312, "comment": 45, "blank": 67}
  },
  "total": {"files": 4, "code": 312, "comment": 45, "blank": 67}
}
```

## By-file JSON

```json
[{"file": "cli.py", "language": "Python", "code": 120, "comment": 10, "blank": 25}]
```

## Patterns

```bash
# Get total lines of code as a number
codecount . --json | jq '.total.code'

# Top 5 biggest files
codecount . --by-file --csv | head -6

# Compare two directories
diff <(codecount src/ --json) <(codecount lib/ --json)
```

## Install

```bash
pip install codecount-cli
```
