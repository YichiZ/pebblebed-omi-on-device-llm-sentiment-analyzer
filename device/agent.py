#!/usr/bin/env python3
"""
Transcript Analysis Agent System

This agent processes transcripts from the transcripts/ directory with the following capabilities:
1. Generate summaries of raw transcripts (hourly rotation)
2. Generate actions.rst based on analysis of transcripts and summaries
3. Role-based analysis using actors with different perspectives
"""

import os
import glob
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Optional
from langchain_ollama import OllamaLLM


class Actor:
    """Represents an analysis actor with specific perspective and parameters"""

    def __init__(self, name: str, parameters: List[str]):
        self.name = name
        self.parameters = parameters

    def analyze(self, llm: OllamaLLM, text: str) -> Dict[str, str]:
        """Analyze text from this actor's perspective"""
        results = {}

        for param in self.parameters:
            param_name, param_desc = param.split(": ", 1)
            param_desc = param_desc.strip('"')

            prompt = f"""You are analyzing a conversation transcript from the perspective of "{self.name}".

Specifically, evaluate: {param_name}
Definition: {param_desc}

Transcript:
{text}

Provide a concise analysis of {param_name}:"""

            response = llm.invoke(prompt)
            results[param_name] = response.strip()

        return results


class TranscriptAgent:
    """Main agent for processing transcripts"""

    def __init__(self, model_name: str = "llama3.2"):
        self.llm = OllamaLLM(model=model_name)
        self.transcripts_dir = Path("transcripts")
        self.summaries_dir = self.transcripts_dir / "summaries"
        self.summaries_dir.mkdir(exist_ok=True)

        # Load actors from prompts.txt
        self.actors = self._load_actors()

    def _load_actors(self) -> List[Actor]:
        """Load actor roles from prompts.txt"""
        actors = []

        with open("prompts.txt", "r") as f:
            lines = f.readlines()

        current_actor = None
        current_params = []

        for line in lines:
            line = line.strip()
            if not line:
                if current_actor and current_params:
                    actors.append(Actor(current_actor, current_params))
                    current_actor = None
                    current_params = []
                continue

            if line.startswith("- "):
                # Parameter line
                current_params.append(line[2:])
            else:
                # Actor name
                if current_actor and current_params:
                    actors.append(Actor(current_actor, current_params))
                    current_params = []
                current_actor = line

        # Add last actor if exists
        if current_actor and current_params:
            actors.append(Actor(current_actor, current_params))

        return actors

    def get_transcripts(self, hours: Optional[int] = None) -> List[Path]:
        """Get transcript files, optionally filtered by hours"""
        transcript_files = sorted(self.transcripts_dir.glob("session_*.txt"))

        if hours is not None:
            cutoff_time = datetime.now() - timedelta(hours=hours)
            transcript_files = [
                f for f in transcript_files
                if datetime.fromtimestamp(f.stat().st_mtime) >= cutoff_time
            ]

        return transcript_files

    def read_transcript(self, filepath: Path) -> str:
        """Read transcript content"""
        with open(filepath, "r") as f:
            return f.read()

    def summarize_transcript(self, transcript_path: Path) -> str:
        """Generate summary for a single transcript"""
        content = self.read_transcript(transcript_path)

        prompt = f"""Summarize the following conversation transcript. Focus on:
- Key topics discussed
- Important decisions or action items mentioned
- Overall sentiment and context

Transcript:
{content}

Summary:"""

        summary = self.llm.invoke(prompt)
        return summary.strip()

    def summarize_all_transcripts(self, force: bool = False):
        """Generate summaries for all transcripts that don't have one"""
        transcripts = self.get_transcripts()

        for transcript_path in transcripts:
            summary_filename = f"{transcript_path.stem}_summary.txt"
            summary_path = self.summaries_dir / summary_filename

            if summary_path.exists() and not force:
                print(f"Summary already exists for {transcript_path.name}, skipping...")
                continue

            print(f"Generating summary for {transcript_path.name}...")
            summary = self.summarize_transcript(transcript_path)

            with open(summary_path, "w") as f:
                f.write(f"Summary of {transcript_path.name}\n")
                f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write("=" * 60 + "\n\n")
                f.write(summary)

            print(f"  Saved to {summary_path}")

    def generate_actions(self, hours: Optional[int] = None, output_file: str = "actions.rst"):
        """Generate actions.rst based on analysis of transcripts and summaries"""
        print(f"Generating actions from transcripts...")

        # Collect transcripts and summaries
        transcripts = self.get_transcripts(hours)

        if not transcripts:
            print("No transcripts found!")
            return

        # Read all content
        all_content = []
        for transcript_path in transcripts:
            summary_path = self.summaries_dir / f"{transcript_path.stem}_summary.txt"

            if summary_path.exists():
                all_content.append(f"--- Summary of {transcript_path.name} ---")
                all_content.append(self.read_transcript(summary_path))
            else:
                all_content.append(f"--- Raw transcript: {transcript_path.name} ---")
                all_content.append(self.read_transcript(transcript_path))

        combined_text = "\n\n".join(all_content)

        # Generate action items
        prompt = f"""Based on the following conversation transcripts and summaries, extract actionable items.

For each action item, include:
- What needs to be done
- Any mentioned deadlines or timeframes
- Who it's relevant to (if mentioned)
- Priority level (high/medium/low)

Content:
{combined_text}

Action Items:"""

        actions = self.llm.invoke(prompt)

        # Write to RST file
        with open(output_file, "w") as f:
            f.write("Action Items\n")
            f.write("=" * 60 + "\n\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            if hours:
                f.write(f"Based on transcripts from the last {hours} hour(s)\n")
            else:
                f.write(f"Based on all available transcripts\n")
            f.write("\n" + "-" * 60 + "\n\n")
            f.write(actions)

        print(f"Actions written to {output_file}")

    def analyze_with_actors(self, hours: Optional[int] = None, actors: Optional[List[str]] = None):
        """Analyze transcripts using specific actors or all actors"""
        print("Performing role-based analysis...")

        # Filter actors if specific ones requested
        active_actors = self.actors
        if actors:
            active_actors = [a for a in self.actors if a.name in actors]

        if not active_actors:
            print("No actors found!")
            return

        # Get transcripts
        transcripts = self.get_transcripts(hours)
        if not transcripts:
            print("No transcripts found!")
            return

        # Combine all transcript content
        all_content = []
        for transcript_path in transcripts:
            all_content.append(self.read_transcript(transcript_path))

        combined_text = "\n\n".join(all_content)

        # Analyze with each actor
        results = {}
        for actor in active_actors:
            print(f"\nAnalyzing with actor: {actor.name}")
            results[actor.name] = actor.analyze(self.llm, combined_text)

        # Write results
        output_file = "actor_analysis.rst"
        with open(output_file, "w") as f:
            f.write("Role-Based Analysis\n")
            f.write("=" * 60 + "\n\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")

            for actor_name, analysis in results.items():
                f.write(f"\n{actor_name}\n")
                f.write("-" * len(actor_name) + "\n\n")

                for param_name, result in analysis.items():
                    f.write(f"**{param_name}**\n\n")
                    f.write(f"{result}\n\n")

        print(f"\nActor analysis written to {output_file}")


def main():
    """CLI interface for the transcript agent"""
    import argparse

    parser = argparse.ArgumentParser(description="Transcript Analysis Agent")
    parser.add_argument("command", choices=["summarize", "actions", "analyze"],
                        help="Command to execute")
    parser.add_argument("--hours", type=int, help="Process transcripts from last N hours")
    parser.add_argument("--force", action="store_true", help="Force regeneration of summaries")
    parser.add_argument("--actors", nargs="+", help="Specific actors to use for analysis")
    parser.add_argument("--output", default="actions.rst", help="Output file for actions")

    args = parser.parse_args()

    agent = TranscriptAgent()

    if args.command == "summarize":
        agent.summarize_all_transcripts(force=args.force)
    elif args.command == "actions":
        agent.generate_actions(hours=args.hours, output_file=args.output)
    elif args.command == "analyze":
        agent.analyze_with_actors(hours=args.hours, actors=args.actors)


if __name__ == "__main__":
    main()
