"""Prompt templates for Assignment 1: detecting scientific conflicts.

Two strategies, both given the SAME paper texts:
  A_zero_shot   - direct instruction
  B_structured  - extract claim/method/result per paper first, then compare
"""

CONFLICT_TYPES = {
    "contradictory_results": "The studies report opposing findings for the same question.",
    "methodological_disagreement": "Differences in methods, data, or experimental setups lead to different conclusions.",
    "replication_failure": "A later study cannot reproduce a result reported by an earlier study.",
    "definition_scope_mismatch": "The apparent conflict may come from different definitions, populations, or conditions.",
    "effect_size_disagreement": "Both studies find an effect in the same direction but estimate very different magnitudes.",
    "outdated_information": "A claim from an earlier paper is challenged by more recent evidence.",
}

TYPE_GUIDE = "\n".join(f"- {name}: {desc}" for name, desc in CONFLICT_TYPES.items())

PAPERS_BLOCK = """=== PAPER A ===
{paper_a}

=== PAPER B ===
{paper_b}"""

# ---------------------------------------------------------------- Strategy A
PROMPT_A = """You are an expert research analyst. Below are texts from two scientific papers, \
labelled Paper A and Paper B. The two papers address the same research question but reach \
different conclusions.

Identify the main claim on which the papers disagree, classify the type of conflict, and \
explain the disagreement.

Allowed values for "conflict_type":
{type_guide}

Return ONLY a JSON object with exactly these keys:
{{
  "conflicting_claim": "the main claim on which the papers disagree",
  "conflict_type": "one of the allowed values above",
  "explanation": "two to four sentences explaining the disagreement"
}}

{papers}
"""

# ---------------------------------------------------------------- Strategy B
PROMPT_B = """You are an expert research analyst. Below are texts from two scientific papers, \
labelled Paper A and Paper B. The two papers address the same research question but reach \
different conclusions.

Work in two steps.

Step 1 - For EACH paper, extract: (a) the research question, (b) the main claim, \
(c) the method or data used, (d) the key result.

Step 2 - Compare the two papers: Do they study the same question? Do the results actually \
contradict each other, or do they differ in definitions, scope, data or methods? Which \
difference best explains the disagreement? Only then choose the conflict type.

Allowed values for "conflict_type":
{type_guide}

Return ONLY a JSON object with exactly these keys:
{{
  "analysis": {{
    "paper_a": {{"question": "", "claim": "", "method": "", "result": ""}},
    "paper_b": {{"question": "", "claim": "", "method": "", "result": ""}},
    "comparison": "short comparison of the two papers"
  }},
  "conflicting_claim": "the main claim on which the papers disagree",
  "conflict_type": "one of the allowed values above",
  "explanation": "two to four sentences explaining the disagreement"
}}

{papers}
"""

STRATEGIES = {
    "A_zero_shot": PROMPT_A,
    "B_structured": PROMPT_B,
}


def build_prompt(strategy: str, paper_a: str, paper_b: str) -> str:
    papers = PAPERS_BLOCK.format(paper_a=paper_a.strip(), paper_b=paper_b.strip())
    return STRATEGIES[strategy].format(type_guide=TYPE_GUIDE, papers=papers)
