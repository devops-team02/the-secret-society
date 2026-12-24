import os
from pathlib import Path
from google import genai
from review_prompt import INPUT_INTRO, OUTPUT_TEMPLATE

MAX_LINES = 400
MAX_CHUNKS = 3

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
chunks = [
    "\n".join(diff_lines[i:i + MAX_LINES])
    for i in range(0, max(len(diff_lines), 1), MAX_LINES)
]

cut = len(chunks) > MAX_CHUNKS
chunks = chunks[:MAX_CHUNKS]

client = genai.Client()
reviews = []

for i, chunk in enumerate(chunks, start=1):
    part = f" (Part {i}/{len(chunks)})" if len(chunks) > 1 else ""
    prompt = (
        f"{INPUT_INTRO}\n\n"
        f"PR Description:\n{pr_body}\n\n"
        f"Git Diff{part}:\n```diff\n{chunk}\n```\n\n"
        f"Follow this exact output format:\n{output_example}"
    )
    interaction = client.interactions.create(
        model="gemini-helium",
        input=prompt,
        generation_config={"thinking_level": "high"},
    )
    reviews.append(interaction.outputs[-1].text)

result = "\n\n---\n\n".join(reviews)
if cut:
    result += f"\n\nNote: Diff is longer than {MAX_LINES * MAX_CHUNKS} lines. Only the first {MAX_CHUNKS} parts were reviewed."

Path("review.md").write_text(result, encoding="utf-8", errors="replace")