import re


def chunks(pages, name, tokenizer):
    section = ""
    for page, text in pages:
        buffer = []

        def emit():
            return dict(page=page, name=name, section=section, text=" ".join(buffer))

        for line in text.splitlines():
            line = line.strip()
            if not line:
                continue
            if len(line) < 95 and (
                line.isupper() or re.match(r"^(Article|Section|Part)\s", line, re.I)
            ):
                if buffer:
                    yield emit()
                buffer = []
                section = line
            for sentence in re.split(r"(?<=[.?!])\s+", line):
                offsets = tokenizer(
                    sentence, add_special_tokens=False, return_offsets_mapping=True
                )["offset_mapping"]
                for i in range(0, len(offsets), 160):
                    part = sentence[
                        offsets[i][0] : offsets[min(i + 159, len(offsets) - 1)][1]
                    ]
                    if (
                        len(tokenizer.encode(" ".join(buffer + [part]))) > 192
                        and buffer
                    ):
                        yield emit()
                        buffer = []
                    buffer.append(part)
        if buffer:
            yield emit()
