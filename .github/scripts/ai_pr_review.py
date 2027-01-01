import json
import os
from pathlib import Path
from google import genai
from review_prompt import INPUT_INTRO, OUTPUT_TEMPLATE

MAX_LINES = 400
MAX_CHUNKS = 3
MODELS = ["gemini-helium", "gemini-hydrogen"]


def split_diff(lines, size):
    return [
        "\n".join(lines[i:i + size])
        for i in range(0, max(len(lines), 1), size)
    ]


def build_prompt(pr_body, diff_chunk, output_example, part_label=""):
    return f"""{INPUT_INTRO}

PR Description:
{pr_body}

Git Diff{part_label}:
```diff
{diff_chunk}
```

Follow this exact output format:
{output_example}"""


def generate_with_fallback(client, prompt):
    last_error = None
    for model in MODELS:
        try:
            response = client.models.generate_content(
                model=model,
                contents=prompt,
            )
            print(f"Used model: {model}")
            return response.text
        except Exception as exc:
            msg = str(exc)
            if "429" in msg or "RESOURCE_EXHAUSTED" in msg:
                print(f"Quota exceeded for {model}, trying next model...")
                last_error = exc
                continue
            raise
    raise last_error


def main():
    pr_data = json.loads(Path("pr.json").read_text(encoding="utf-8"))
    pr_context = {
        "pr_number": os.environ["PR_NUMBER"],
        "pr_title": pr_data["title"],
        "pr_author": pr_data["author"]["login"],
        "pr_url": pr_data["url"],
        "pr_head_ref": pr_data["headRefName"],
        "pr_base_ref": pr_data["baseRefName"],
    }

    pr_body = (pr_data.get("body") or "").strip() or "(Empty PR description)"
    output_example = OUTPUT_TEMPLATE.format(**pr_context)

    diff_lines = Path("pr.diff").read_text(encoding="utf-8", errors="replace").splitlines()
    chunks = split_diff(diff_lines, MAX_LINES)

    truncated = len(chunks) > MAX_CHUNKS
    chunks = chunks[:MAX_CHUNKS]

    client = genai.Client()
    reviews = []

    for index, chunk in enumerate(chunks, start=1):
        part_label = f" (Part {index}/{len(chunks)})" if len(chunks) > 1 else ""
        prompt = build_prompt(pr_body, chunk, output_example, part_label)
        reviews.append(generate_with_fallback(client, prompt))

    if truncated:
        reviews.append(
            f"Note: Diff exceeded {MAX_LINES * MAX_CHUNKS} lines. "
            f"Only the first {MAX_CHUNKS} parts were reviewed."
        )

    final_text = "\n\n---\n\n".join(reviews)
    Path("review.md").write_text(final_text, encoding="utf-8", errors="replace")


if __name__ == "__main__":
    main()
