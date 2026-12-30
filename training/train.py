"""QLoRA training for HelpDesk Lab on a Colab GPU.

The loss is computed on the assistant's five lines only, and every run writes
a before/after report on data the model did not train on.
"""
import gc
import json
import re
from pathlib import Path

import torch
from datasets import Dataset
from peft import LoraConfig, PeftModel, get_peft_model, prepare_model_for_kbit_training
from transformers import (AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig,
                          Trainer, TrainingArguments, set_seed)

MODEL_ID = "Qwen/Qwen2.5-1.5B-Instruct"
REVISION = "989aa7980e4cf806f80c7fef2b1adb7bc71aa306"  # the exact state of its files
MAX_LENGTH = 1024   # tokens: three passages, the question and the answer fit well below this
MAX_NEW_TOKENS = 160
SEED = 42

# The exact shape of a correct answer. The web app and eval_ollama.py use the same pattern.
FORMAT = re.compile(
    r"CATEGORY: (ACCOUNT|BILLING|TECH|OTHER)\s*\n"
    r"PRIORITY: (NORMAL|HIGH)\s*\n"
    r"SOURCE: ([a-z0-9-]+|NONE)\s*\n"
    r"HANDOFF: (YES|NO)\s*\n"
    r"REPLY: ([^\n]+)\s*"
)
CHECKS = ("format_ok", "category_ok", "priority_ok", "source_ok", "handoff_ok", "grounded_ok")


def load_rows(path):
    lines = Path(path).read_text(encoding="utf8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]


def encode(row, tokenizer):
    """Turn one example into token ids, and hide everything but the answer from the loss."""
    messages = row["messages"]
    prompt = tokenizer.apply_chat_template(messages[:-1], tokenize=True, add_generation_prompt=True,
                                           return_dict=False)
    full = tokenizer.apply_chat_template(messages, tokenize=True, add_generation_prompt=False,
                                         return_dict=False)
    # Check the real prefix instead of guessing where the answer starts.
    if full[:len(prompt)] != prompt:
        raise ValueError("Chat-template prefix differs; examine tokenizer and template")
    if len(full) > MAX_LENGTH:
        raise ValueError("Example exceeds context cap; shorten it or change MAX_LENGTH")
    # -100 tells the loss to skip a token: the system text, the passages and the question.
    labels = [-100] * len(prompt) + full[len(prompt):]
    if not any(label != -100 for label in labels):
        raise ValueError("No assistant tokens")
    return {"input_ids": full, "attention_mask": [1] * len(full), "labels": labels}


def collate(items, tokenizer):
    """Pad the examples of one batch to the same length."""
    longest = max(len(item["input_ids"]) for item in items)

    def pad(sequence, value):
        return sequence + [value] * (longest - len(sequence))

    fill = {"input_ids": tokenizer.pad_token_id, "attention_mask": 0, "labels": -100}
    return {key: torch.tensor([pad(item[key], value) for item in items], dtype=torch.long)
            for key, value in fill.items()}


def answer(model, tokenizer, messages):
    """Ask the model one question and return only the new text."""
    model.eval()
    ids = tokenizer.apply_chat_template(messages, tokenize=True, add_generation_prompt=True,
                                        return_tensors="pt", return_dict=False)
    ids = ids.to(model.get_input_embeddings().weight.device)
    with torch.inference_mode():
        out = model.generate(input_ids=ids, attention_mask=torch.ones_like(ids),
                             max_new_tokens=MAX_NEW_TOKENS, do_sample=False,
                             pad_token_id=tokenizer.pad_token_id)
    return tokenizer.decode(out[0, ids.shape[-1]:], skip_special_tokens=True).strip()


def grade(text, row):
    """Six yes/no checks on one answer. Nothing counts unless the format is right."""
    match = FORMAT.fullmatch(text)
    if not match:
        return dict.fromkeys(CHECKS, False)
    category, priority, source, handoff, reply = match.groups()
    # A number in the reply that is not in the passages was made up.
    shown = set(re.findall(r"\d+", row["messages"][1]["content"]))
    return {
        "format_ok": True,
        "category_ok": category == row["category"],
        "priority_ok": priority == row["priority"],
        "source_ok": source == row["source"],
        "handoff_ok": handoff == row["handoff"],
        "grounded_ok": set(re.findall(r"\d+", reply)) <= shown,
    }


def evaluate(model, tokenizer, rows):
    report = []
    for row in rows:
        text = answer(model, tokenizer, row["messages"][:-1])
        report.append({"id": row["id"], "question": row["question"],
                       "expected": row["messages"][-1]["content"], "answer": text,
                       **grade(text, row)})
    return report


def summarize(report):
    return {check: sum(item[check] for item in report) / len(report) for check in CHECKS}


def run(data_dir, output_dir="artifacts", smoke=True):
    assert torch.cuda.is_available(), "Select a CUDA GPU in Colab; this notebook does not train on CPU/Mac."
    set_seed(SEED)
    base = Path(data_dir)
    out = Path(output_dir)
    out.mkdir(exist_ok=True, parents=True)

    rows = {name: load_rows(base / f"{name}.jsonl") for name in ("train", "validation", "test")}
    # No help center article may appear in two splits.
    for a, b in (("train", "validation"), ("train", "test"), ("validation", "test")):
        seen_a = {p for row in rows[a] for p in row["passages"]}
        seen_b = {p for row in rows[b] for p in row["passages"]}
        assert not (seen_a & seen_b), f"{a} and {b} share an article"

    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID, revision=REVISION)
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token = tokenizer.eos_token
    tokenizer.padding_side = "right"
    revision = REVISION

    # The free T4 only imitates bfloat16, and slowly: there we use float16.
    bf16 = torch.cuda.is_bf16_supported(including_emulation=False)
    dtype = torch.bfloat16 if bf16 else torch.float16
    quant = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                               bnb_4bit_use_double_quant=True, bnb_4bit_compute_dtype=dtype)
    model = AutoModelForCausalLM.from_pretrained(MODEL_ID, revision=revision, quantization_config=quant,
                                                 device_map={"": 0}, dtype=dtype)

    # While we are still choosing settings we look at validation only.
    # The test split is used once, at the very end.
    valid = rows["validation"][:6] if smoke else rows["validation"]
    baseline = evaluate(model, tokenizer, valid)
    (out / "validation_before.json").write_text(json.dumps(baseline, ensure_ascii=False, indent=2))

    model = prepare_model_for_kbit_training(model)
    model.config.use_cache = False
    lora = LoraConfig(task_type="CAUSAL_LM", r=8, lora_alpha=16, lora_dropout=0.05, bias="none",
                      target_modules=["q_proj", "k_proj", "v_proj", "o_proj",
                                      "gate_proj", "up_proj", "down_proj"])
    model = get_peft_model(model, lora)
    model.print_trainable_parameters()

    train_ds = Dataset.from_list([encode(row, tokenizer) for row in rows["train"]])
    val_ds = Dataset.from_list([encode(row, tokenizer) for row in valid])
    args = TrainingArguments(
        output_dir=str(out / "checkpoints"),
        num_train_epochs=3,
        max_steps=4 if smoke else -1,
        per_device_train_batch_size=1,
        per_device_eval_batch_size=1,
        gradient_accumulation_steps=4,
        learning_rate=2e-4,
        logging_steps=1 if smoke else 5,
        eval_strategy="no" if smoke else "epoch",
        save_strategy="no" if smoke else "epoch",
        save_total_limit=2,
        bf16=bf16,
        fp16=not bf16,
        optim="adamw_torch",
        gradient_checkpointing=True,
        report_to="none",
        seed=SEED,
    )
    trainer = Trainer(model=model, args=args, train_dataset=train_ds, eval_dataset=val_ds,
                      data_collator=lambda items: collate(items, tokenizer))
    trainer.train()

    adapter = out / "adapter"
    model.save_pretrained(adapter)
    tokenizer.save_pretrained(adapter)
    model.gradient_checkpointing_disable()
    model.config.use_cache = True

    after = evaluate(model, tokenizer, valid)
    (out / "validation_after.json").write_text(json.dumps(after, ensure_ascii=False, indent=2))
    report = {"model": MODEL_ID, "revision": revision, "smoke": smoke,
              "validation": {"before": summarize(baseline), "after": summarize(after)}}

    if not smoke:
        # The final test: switch the adapter off for a fair "before" on the same quantized base.
        with model.disable_adapter():
            test_before = evaluate(model, tokenizer, rows["test"])
        test_after = evaluate(model, tokenizer, rows["test"])
        report["test"] = {"before": summarize(test_before), "after": summarize(test_after)}
        for name, items in (("test_before", test_before), ("test_after", test_after)):
            (out / f"{name}.json").write_text(json.dumps(items, ensure_ascii=False, indent=2))

    (out / "metrics.json").write_text(json.dumps(report, ensure_ascii=False, indent=2))
    print(json.dumps(report, indent=2))
    print("Read the replies yourself too: are they correct, safe and useful? The checks cannot tell.")
    del trainer, model
    gc.collect()
    torch.cuda.empty_cache()
    return report


def merge(output_dir="artifacts"):
    """Load the base model again in full precision and merge the adapter into it.

    Never merge into the 4-bit weights used for training.
    """
    root = Path(output_dir)
    report = json.loads((root / "metrics.json").read_text())
    if report["smoke"]:
        raise ValueError("Smoke adapter is not the release model.")
    model = AutoModelForCausalLM.from_pretrained(MODEL_ID, revision=report["revision"],
                                                 dtype=torch.float16, device_map={"": "cpu"})
    model = PeftModel.from_pretrained(model, root / "adapter").merge_and_unload()
    model.save_pretrained(root / "merged")
    AutoTokenizer.from_pretrained(root / "adapter").save_pretrained(root / "merged")
    print("Merged model:", root / "merged")
    del model
    gc.collect()
