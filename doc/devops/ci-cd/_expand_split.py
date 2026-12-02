# -*- coding: utf-8 -*-
from pathlib import Path
import re

base = Path(r"d:\dev\project\AI\doc\devops\ci-cd")


def split_para(p: str) -> list[str]:
    parts = re.split(r"(?<=[.؟!])\s+", p.strip())
    parts = [x for x in parts if x]
    if len(parts) <= 4:
        return [p.strip()] if p.strip() else []
    chunks = []
    i = 0
    while i < len(parts):
        take = 3
        if len(parts) - i == 4:
            take = 4
        elif len(parts) - i < 3:
            take = len(parts) - i
        chunk = " ".join(parts[i : i + take]).strip()
        if chunk:
            chunks.append(chunk)
        i += take
    return chunks


def process(text: str) -> str:
    lines = text.splitlines()
    out = []
    in_body = False
    hr_count = 0
    for line in lines:
        if line.strip() == "---":
            hr_count += 1
            out.append(line)
            if hr_count == 1:
                in_body = True
            continue
        if (
            in_body
            and line.strip()
            and not line.startswith("#")
            and not line.startswith("**")
            and not line.startswith("<")
            and not line.startswith("|")
            and not line.startswith("---")
            and not line.startswith("```")
            and len(line) > 260
        ):
            chunks = split_para(line)
            if len(chunks) > 1:
                for j, c in enumerate(chunks):
                    if j:
                        out.append("")
                    out.append(c)
                continue
        out.append(line)
    return "\n".join(out) + "\n"


for n in range(12, 22):
    f = next(base.glob(f"{n}-*.md"))
    before = len(f.read_text(encoding="utf-8").splitlines())
    new = process(f.read_text(encoding="utf-8"))
    f.write_text(new, encoding="utf-8")
    after = len(new.splitlines())
    print(f"{f.name}: {before} -> {after}")
