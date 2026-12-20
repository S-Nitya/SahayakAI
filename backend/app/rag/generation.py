import os, json, logging
from functools import lru_cache
from .prompts import SYSTEM
from .citations import Response, citation, validate

FALLBACK = "The selected policy documents do not contain enough evidence to answer this question."


@lru_cache
def client():
    from openai import OpenAI

    return OpenAI(timeout=20, max_retries=0)


def generate(q, rows):
    missing = dict(answer=FALLBACK, citations=[], mode="insufficient")
    if not rows:
        return missing
    if os.getenv("OPENAI_API_KEY"):
        try:
            data = json.dumps(
                {
                    "question": q,
                    "excerpts": [
                        {"index": i, "text": r["text"]} for i, r in enumerate(rows)
                    ],
                }
            )
            reply = client().chat.completions.create(
                model=os.environ["OPENAI_MODEL"],
                messages=[
                    {"role": "system", "content": SYSTEM},
                    {"role": "user", "content": data},
                ],
                max_completion_tokens=1000,
                response_format={"type": "json_object"},
            )
            obj = Response.model_validate_json(reply.choices[0].message.content)
            refs = validate(obj, rows)
            if refs and obj.answer.strip():
                return dict(answer=obj.answer, citations=refs, mode="generated")
            return missing
        except Exception as e:
            logging.warning("generation_failed type=%s", type(e).__name__)
    return dict(
        answer=rows[0]["text"],
        citations=[citation(r, r["text"]) for r in rows[:3]],
        mode="extractive",
    )
