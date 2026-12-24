import os
from pathlib import Path
from google import genai
from review_prompt import INPUT_INTRO, OUTPUT_TEMPLATE

MAX_LINES = 400
MAX_CHUNKS = 3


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


def main():
    pr_context = {
        "pr_number": os.environ["PR_NUMBER"],
        "pr_title": os.environ["PR_TITLE"],
        "pr_author": os.environ["PR_AUTHOR"],
        "pr_url": os.environ["PR_URL"],
        "pr_head_ref": os.environ["PR_HEAD_REF"],
        "pr_base_ref": os.environ["PR_BASE_REF"],
    }

    pr_body = os.environ.get("PR_BODY", "").strip() or "(Empty PR description)"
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

        response = client.models.generate_content(
            model="gemini-helium",
            contents=prompt,
        )
        reviews.append(response.text)

    if truncated:
        reviews.append(
            f"Note: Diff exceeded {MAX_LINES * MAX_CHUNKS} lines. "
            f"Only the first {MAX_CHUNKS} parts were reviewed."
        )

    final_text = "\n\n---\n\n".join(reviews)
    Path("review.md").write_text(final_text, encoding="utf-8", errors="replace")


if __name__ == "__main__":
    main()
