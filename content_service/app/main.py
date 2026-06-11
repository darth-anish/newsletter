import os
from itertools import product
from pathlib import Path
from huggingface_hub import InferenceClient
from app.config import HF_ACCESS_TOKEN
from app.db import SessionLocal
from app.models import ContentDetail

# Create a direct DB session for script usage (get_db is a generator for FastAPI deps)


# Prefer token from config, fall back to environment variable
_hf_token = HF_ACCESS_TOKEN or os.getenv("HF_ACCESS_TOKEN")

client = InferenceClient(token=_hf_token)
PROMPT_DIR = Path(__file__).parent / "prompts"

def render_prompt(**kwargs) -> str:
    template_path = PROMPT_DIR / "prompt_template.txt"

    template = template_path.read_text(encoding="utf-8")

    try:
        return template.format(**kwargs)
    except KeyError as e:
        raise ValueError(f"Missing template variable: {e}")

def generate_content(prompt: str) -> str:
    completion = client.chat.completions.create(
        model="meta-llama/Llama-3.1-8B-Instruct",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
    )
    return completion.choices[0].message.content

def save_contents_bulk(contents: list[dict]):
    """
    Save generated content to the database using SQLAlchemy ORM.
    """
    session = SessionLocal()
    try:
        rows = [
            ContentDetail(
                genre=c["genre"],
                english_level=c["english_level"],
                preferred_language=c["preferred_language"],
                content_text=c["content"]
            )
            for c in contents
        ]
        session.add_all(rows)
        session.commit()
    except Exception as e:
        session.rollback()
        print('Error at insert of content detail')
    finally:
        session.close()

def run():
    
    genres = ["wellness", "lifestyle", "entertainment"]
    english_levels = ["beginner", "intermediate", "advanced"]
    preferred_languages = ["en", "es", "tr"]
    bulk_rows = []

    combinations = [
        {"genre": g, "english_level": e, "preferred_language": p}
        for g, e, p in product(genres, english_levels, preferred_languages)
    ]
    for combo in combinations:

        prompt = render_prompt(genre=combo['genre'], english_level=combo['english_level'], preferred_language=combo['preferred_language'])
        content = generate_content(prompt)
        bulk_rows.append({
            "genre": combo["genre"],
            "english_level": combo["english_level"],
            "preferred_language": combo["preferred_language"],
            "content": content
        })
    
    save_contents_bulk(bulk_rows)

if __name__ == "__main__":
    run()
