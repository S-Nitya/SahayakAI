import re
from pydantic import BaseModel, Field


class Evidence(BaseModel):
    index: int = Field(ge=0)
    quote: str = Field(min_length=4)


class Response(BaseModel):
    answer: str
    evidence: list[Evidence]


def citation(row, quote):
    return dict(document_id=row["doc"], name=row["name"], page=row["page"], quote=quote)


def validate(response, rows):
    result = []
    for ref in response.evidence:
        if ref.index >= len(rows) or ref.quote not in rows[ref.index]["text"]:
            return []
        result.append(citation(rows[ref.index], ref.quote))
    numbers = lambda s: set(re.findall(r"\d+(?:[.,]\d+)*", s))
    if not numbers(response.answer) <= numbers(" ".join(r["quote"] for r in result)):
        return []
    return result
