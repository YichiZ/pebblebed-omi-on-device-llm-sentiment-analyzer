# Transcript Analysis Agent

An intelligent agent system that processes conversation transcripts using local LLM (Ollama) with role-based analysis capabilities.

## Features

1. **Transcript Summarization**: Automatically generates summaries of raw transcripts
2. **Action Extraction**: Analyzes transcripts to extract actionable items
3. **Role-Based Analysis**: Evaluates transcripts from different perspectives using actor roles

## Prerequisites

- Ollama installed and running locally
- `llama3.2` model pulled (`ollama pull llama3.2`)
- Python packages: `langchain-ollama`

## Usage

### 1. Summarize Transcripts

Generate summaries for all transcripts that don't have summaries yet:

```bash
python agent.py summarize
```

Force regeneration of all summaries:

```bash
python agent.py summarize --force
```

Summaries are saved to `transcripts/summaries/` directory.

### 2. Generate Action Items

Generate actions.rst from all transcripts:

```bash
python agent.py actions
```

Generate actions from transcripts in the last N hours:

```bash
python agent.py actions --hours 24
```

Specify custom output file:

```bash
python agent.py actions --output my_actions.rst
```

### 3. Role-Based Analysis

Analyze transcripts using all actors from `prompts.txt`:

```bash
python agent.py analyze
```

Analyze with specific actors:

```bash
python agent.py analyze --actors "Self-Knowledge" "Situational Awareness"
```

Analyze transcripts from last N hours:

```bash
python agent.py analyze --hours 12
```

Output is saved to `actor_analysis.rst`.

## Actor Roles

The system uses three actor perspectives from `prompts.txt`:

### 1. Self-Knowledge
- Talk Ratio
- Ego Triggers
- Integrity Gaps

### 2. Situational Awareness
- Energy Index
- Topic Velocity
- Control Dynamics

### 3. Operationalizing
- Loop Closer
- Serendipity Bridges
- Solution Matching

## File Structure

```
device/
├── agent.py                    # Main agent system
├── prompts.txt                 # Actor role definitions
├── main.py                     # Transcript recording system
├── transcripts/
│   ├── session_*.txt          # Raw transcripts (hourly rotation)
│   └── summaries/
│       └── session_*_summary.txt  # Generated summaries
├── actions.rst                # Generated action items
└── actor_analysis.rst         # Generated role-based analysis
```

## Example Workflow

```bash
# 1. Record transcripts (runs continuously)
python main.py

# 2. Generate summaries for new transcripts
python agent.py summarize

# 3. Extract action items from last 24 hours
python agent.py actions --hours 24

# 4. Perform self-knowledge analysis
python agent.py analyze --actors "Self-Knowledge"
```

## Notes

- Transcripts are automatically rotated hourly by `main.py`
- Summaries are only generated once per transcript (use `--force` to regenerate)
- All LLM processing happens locally using Ollama
- Processing time depends on transcript length and local hardware
