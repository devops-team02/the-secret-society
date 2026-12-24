import os
from pathlib import Path
from google import genai
from review_prompt import INPUT_INTRO, OUTPUT_TEMPLATE

pr_context = {
    "pr_number": os.environ["PR_NUMBER"],
    "pr_title": os.environ["PR_TITLE"],
    "pr_author": os.environ["PR_AUTHOR"],
    "pr_url": os.environ["PR_URL"],
    "pr_head_ref": os.environ["PR_HEAD_REF"],
    "pr_base_ref": os.environ["PR_BASE_REF"],
}

input_intro = INPUT_INTRO
output_example = OUTPUT_TEMPLATE.format(**pr_context)

with open("pr.diff", "r", encoding="utf-8", errors="replace") as f:
    diff_text = f.read()

input_final = f"{input_intro}\n\n```diff\n{diff_text}\n```\n\nFollow this exact output format:\n{output_example}"

client = genai.Client()

interaction = client.interactions.create(
    model="gemini-2.5-flash",  # Replace with your desired valid Gemini model
    input=input_final,
    generation_config={
        "thinking_level": "high"
    }
)

review_text = interaction.outputs[-1].text
Path("review.md").write_text(review_text, encoding="utf-8", errors="replace")
