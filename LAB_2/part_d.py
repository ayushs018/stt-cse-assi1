import json
import pandas as pd
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
from pydriller import Repository
import os

REPO_PATH = "ParlAI"
PART_C_CSV = "bug_fix_commits.csv"
OUTPUT_JSON = "diffs_extraction.json"
LLM_MODEL = "mamiksik/CommitPredictorT5"
MAX_TOKENS = 128

# Load model and tokenizer
tokenizer = AutoTokenizer.from_pretrained(LLM_MODEL)
model = AutoModelForSeq2SeqLM.from_pretrained(LLM_MODEL)


# For LLM fix type
def llm_inference2(commit_message, diff, filename):
    prompt = (
        f"Filename: {filename}\n"
        f"DeveloperMessage: {commit_message}\n"
        f"Diff:\n{diff}\n"
        "Provide a concise one line bug fix type."
    )
    inputs = tokenizer(prompt, return_tensors="pt", truncation=True)
    outputs = model.generate(**inputs, max_new_tokens=MAX_TOKENS)
    return tokenizer.decode(outputs[0], skip_special_tokens=True).strip()


def main():
    # Read target commits from CSV
    commits_df = pd.read_csv(PART_C_CSV)
    target_hashes = set(commits_df["Hash"].tolist())

    # If file exists, load previous progress
    if os.path.isfile(OUTPUT_JSON):
        with open(OUTPUT_JSON, "r", encoding="utf-8") as f:
            results = json.load(f)
    else:
        results = []

    count = len(results)  # continue counting from saved progress

    # Traverse repo with PyDriller
    for commit in Repository(REPO_PATH).traverse_commits():
        if commit.hash not in target_hashes:
            continue

        for mod in commit.modified_files:
            filename = mod.new_path or mod.old_path or "UNKNOWN"
            diff = mod.diff or ""
            source_before = mod.source_code_before or ""
            source_current = mod.source_code or ""

            # Run both LLM inferences
            fix_type = llm_inference2(commit.msg, diff, filename)

            row = {
                "Hash": commit.hash,
                "Message": commit.msg.strip(),
                "Filename": filename,
                "Source Code (before)": source_before,
                "Source Code (current)": source_current,
                "Diff": diff,
                "LLM Inference (fix type)": fix_type,
                "Rectified Message": fix_type,
            }

            # Append new result
            results.append(row)

            # Save progress after every row
            with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
                json.dump(results, f, indent=2, ensure_ascii=False)

            count += 1
            print(f"Processed {count} files from commit {commit.hash}")

    print(f"Saved enhanced output to {OUTPUT_JSON}")


if __name__ == "__main__":
    main()
