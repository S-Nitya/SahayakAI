import re


def rewrite(question, history):
    question = question.strip()
    if history and (
        len(question.split()) < 6
        or re.search(
            r"\b(it|those|they|them|that|this|their|also|its|he|she)\b", question, re.I
        )
    ):
        return " ".join([h["question"] for h in history[-2:]] + [question])[-750:]
    return question
