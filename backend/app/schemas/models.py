from pydantic import BaseModel, Field, ConfigDict, model_validator
from typing import Annotated

Id = Annotated[str, Field(pattern=r"^[a-f0-9]{32}$")]


class Selection(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    documents: list[Id] = Field(min_length=1, max_length=4)

    @model_validator(mode="after")
    def distinct(self):
        if len(set(self.documents)) != len(self.documents):
            raise ValueError("Select distinct documents")
        return self


class Compare(Selection):
    documents: list[Id] = Field(min_length=2, max_length=2)


class Query(Selection):
    question: str = Field(min_length=2, max_length=500)
    conversation_id: Id | None = None


class Feedback(BaseModel):
    message_id: Id
    helpful: bool
