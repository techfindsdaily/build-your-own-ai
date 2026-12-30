---
license: apache-2.0
base_model: Qwen/Qwen2.5-1.5B-Instruct
language:
- en
---
# HelpDesk Lab — educational adapter
**Do not publish this template as a finished model card until filled.**
- Instructor: Bahaa Taha / Tecno Blocks.
- Base revision: [copy actual metrics.json revision].
- Artifact type: [PEFT adapter / merged Safetensors / GGUF].
- Dataset: made-up, English. 228 rows about 30 help center articles of a fictional company; train 152, validation 31, test 45; split by article; 48 rows have no answering article. Not representative of real support.
- Intended use: teaching how to answer support questions from supplied passages; not for decisions about real customers.
- Example input: three help center passages and "Can I get a refund?" → CATEGORY, PRIORITY, SOURCE, HANDOFF and REPLY lines. Expected format, not a claimed output.
- Training: actual CUDA GPU, library versions, seed, settings, duration [record].
- Validation: actual before/after counts and denominators for format, category, priority, source, hand-off and grounded numbers [fill].
- Held-out test (articles never trained on): actual counts, and separately for rows with a missing article [fill].
- After export: actual local evaluation with stored passages and with real search [fill].
- Manual review: reply true to the passage, safe, useful, correct hand-off; pass/needs review/fail. Review prompts with ambiguous, risky and adversarial intent.
- Limitations: made-up and small, class imbalance, can still invent or misread, depends on the search finding the right article, single-question training (follow-ups are weaker), no production assessment. Not validated outside this teaching task.
- Attribution: preserve applicable base license/NOTICE, include change description and any other required notices when redistributing.
- Base URL: https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct
