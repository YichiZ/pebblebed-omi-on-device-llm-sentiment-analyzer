# Quick Start Guide

## Installation Summary

You already have:
- Ollama installed and configured to use `/mnt/nix/ollama/models`
- `llama3.2` model pulled
- `langchain-ollama` installed in your virtual environment

## Agent Commands

### 1. Summarize all new transcripts
```bash
python agent.py summarize
```

### 2. Generate action items from last 24 hours
```bash
python agent.py actions --hours 24
```

### 3. Analyze with all actors
```bash
python agent.py analyze
```

### 4. Analyze with specific actor
```bash
python agent.py analyze --actors "Self-Knowledge"
python agent.py analyze --actors "Situational Awareness"
python agent.py analyze --actors "Operationalizing"
```

### 5. Analyze with multiple actors
```bash
python agent.py analyze --actors "Self-Knowledge" "Operationalizing"
```

## Outputs

- **Summaries**: `transcripts/summaries/session_*_summary.txt`
- **Action Items**: `actions.rst`
- **Actor Analysis**: `actor_analysis.rst`

## Tips

- Run `summarize` periodically to keep summaries up to date
- Use `--hours N` to focus analysis on recent transcripts
- Actor analysis is computationally intensive - be patient!
- All processing happens locally using your Ollama installation
