# Detecting Scientific Conflicts with Prompting

Assignment 1, Engineering with Generative AI (WS 2026/27). Three pairs of papers that
disagree are given to an LLM as abstracts; two prompting strategies are compared against
hand-written gold labels.

## Paper pairs

| Pair | Paper A | Paper B | Conflict type |
|---|---|---|---|
| 1 | He et al. 2017, *Neural Collaborative Filtering* | Rendle et al. 2020, *Neural Collaborative Filtering vs. Matrix Factorization Revisited* | methodological_disagreement |
| 2 | Jain & Wallace 2019, *Attention is not Explanation* | Wiegreffe & Pinter 2019, *Attention is not not Explanation* | definition_scope_mismatch |
| 3 | Reinhart & Rogoff 2010, *Growth in a Time of Debt* | Herndon, Ash & Pollin 2013, *Does High Public Debt Consistently Stifle Economic Growth?* | replication_failure |

## Layout

```
data/       abstracts: pair{1,2,3}_a.txt and pair{1,2,3}_b.txt
gold/       gold-label JSON files (one per pair)
pdfs/       full-text PDFs (used in Assignment 2)
outputs/    model outputs, one JSON per pair x strategy
report/       final 2-page report (PDF/DOCX)
prompts.py  the two prompt templates (A_zero_shot, B_structured)
run.py      runs all strategies on all pairs and saves JSON
evaluate.py builds results.csv (conflict type is checked automatically)
results.csv   evaluation table with automated checks and manual scores
```

## Reproduce

```bash
pip install -r requirements.txt

# choose ONE provider
export GEMINI_API_KEY=...              # Windows CMD: set GEMINI_API_KEY=...
python run.py --provider gemini --model gemini-3.5-flash-lite

export ANTHROPIC_API_KEY=...        # Anthropic (default model set in run.py)
python run.py --provider anthropic

export OPENAI_API_KEY=...           # OpenAI
python run.py --provider openai --model <model-name>

python run.py --provider ollama --model <model-name>   # local model

python run.py --provider dry-run    # no API call, tests the pipeline

python evaluate.py                  # writes results.csv
```

Temperature is 0 for reproducibility. The paper texts are identical across strategies, so
only the prompt changes. Never commit API keys.

## AI tools used

Claude and Gemini were used to help draft the gold-label JSON templates, Python evaluation scripts (`prompts.py`, `run.py`, `evaluate.py`), and report structure. All paper citations, extracted abstracts, gold labels, and model evaluation scores were verified manually.
