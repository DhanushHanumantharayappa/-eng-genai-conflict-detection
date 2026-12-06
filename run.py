"""Run every prompting strategy on every paper pair and save the JSON outputs.

Usage:
    python run.py --provider gemini --model gemini-4-hydrogen   # needs GEMINI_API_KEY
    python run.py --provider ollama --model llama3.1            # local Ollama server
    python run.py --provider dry-run                            # no API call, tests pipeline
"""
import argparse
import json
import os
import re
from pathlib import Path

from prompts import STRATEGIES, build_prompt

ROOT = Path(__file__).parent
DATA_DIR = ROOT / "data"
OUT_DIR = ROOT / "outputs"
PAIRS = [1, 2, 3]
FINAL_KEYS = ["conflicting_claim", "conflict_type", "explanation"]
DEFAULT_MODELS = {
    "gemini": "gemini-3.5-flash-lite",
    "anthropic": "claude-sonnet-5-5",
    "openai": "gpt-4o",
    "ollama": "gemma3:4b"
}


def call_llm(prompt: str, provider: str, model: str) -> str:
    """Send one prompt to the chosen provider (temperature 0) and return the text."""
    if provider == "dry-run":
        return json.dumps({
            "conflicting_claim": "DRY RUN",
            "conflict_type": "contradictory_results",
            "explanation": "Placeholder output used to test the pipeline.",
        })
    if provider == "gemini":
        from google import genai
        from google.genai import types
        client = genai.Client()  # reads GEMINI_API_KEY
        resp = client.models.generate_content(
            model=model,
            contents=prompt,
            config=types.GenerateContentConfig(temperature=0),
        )
        return resp.text
    if provider == "anthropic":
        import anthropic
        client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY
        resp = client.messages.create(
            model=model, max_tokens=2000,
            messages=[{"role": "user", "content": prompt}],
        )
        return resp.content[0].text
    if provider == "openai":
        from openai import OpenAI
        client = OpenAI()  # reads OPENAI_API_KEY
        resp = client.chat.completions.create(
            model=model, temperature=0,
            messages=[{"role": "user", "content": prompt}],
        )
        return resp.choices[0].message.content
    if provider == "ollama":
        import requests
        resp = requests.post(
            "http://localhost:11434/api/chat",
            json={"model": model, "stream": False, "options": {"temperature": 0},
                  "messages": [{"role": "user", "content": prompt}]},
            timeout=600,
        )
        resp.raise_for_status()
        return resp.json()["message"]["content"]
    raise ValueError(f"Unknown provider: {provider}")


def parse_json(text: str):
    """Extract the first JSON object from the model's reply, or None if it fails."""
    text = re.sub(r"```(?:json)?", "", text)
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end <= start:
        return None
    try:
        return json.loads(text[start:end + 1])
    except json.JSONDecodeError:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--provider", required=True,
                    choices=["gemini", "anthropic", "openai", "ollama", "dry-run"])
    ap.add_argument("--model", default=None)
    args = ap.parse_args()
    model = args.model or os.environ.get("MODEL") or DEFAULT_MODELS.get(args.provider, "")
    if args.provider not in ("dry-run",) and not model:
        ap.error("--model is required for this provider")

    OUT_DIR.mkdir(exist_ok=True)
    for n in PAIRS:
        paper_a = (DATA_DIR / f"pair{n}_a.txt").read_text(encoding="utf-8")
        paper_b = (DATA_DIR / f"pair{n}_b.txt").read_text(encoding="utf-8")
        for strategy in STRATEGIES:
            prompt = build_prompt(strategy, paper_a, paper_b)
            raw = call_llm(prompt, args.provider, model)
            parsed = parse_json(raw)
            result = {
                "pair": n,
                "strategy": strategy,
                "provider": args.provider,
                "model": model,
                "valid_json": parsed is not None,
                "output": {k: parsed.get(k) for k in FINAL_KEYS} if parsed else None,
                "full_parsed": parsed,
                "raw_response": raw,
                "prompt": prompt,
            }
            path = OUT_DIR / f"pair{n}_{strategy}.json"
            path.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
            print(f"pair {n} | {strategy:13s} | valid_json={result['valid_json']} -> {path.name}")


if __name__ == "__main__":
    main()