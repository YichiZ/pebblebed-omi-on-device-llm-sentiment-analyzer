#!/usr/bin/env python3
"""
Test script to verify Ollama integration with LangChain for transcript processing
"""

from langchain_ollama import OllamaLLM

# Initialize the local Llama model
llm = OllamaLLM(model="llama3.2")

# Test with a simple transcript-like text
test_transcript = """
[10:15:23] I need to remember to call the dentist tomorrow morning
[10:16:45] Also, we should schedule that team meeting for next week
[10:17:12] The project deadline is coming up on Friday
"""

print("Testing Ollama with LangChain...")
print("=" * 60)

# Test 1: Summarization
print("\n1. Summarizing transcript:")
response = llm.invoke(f"Summarize the following transcript in one sentence:\n{test_transcript}")
print(response)

# Test 2: Extract action items
print("\n2. Extracting action items:")
response = llm.invoke(f"Extract action items from this transcript as a bullet list:\n{test_transcript}")
print(response)

print("\n" + "=" * 60)
print("Ollama integration test complete!")
