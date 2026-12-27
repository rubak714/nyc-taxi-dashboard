"""Lets a script write its own results into a document, so nobody types a number."""

import re
from html import escape
from pathlib import Path


def replace_block(text: str, name: str, content: str) -> str:
    pattern = rf"(<!-- {name}:start -->\n).*?(<!-- {name}:end -->)"
    text, found = re.subn(pattern, lambda m: m[1] + content.strip() + "\n" + m[2], text, flags=re.S)
    if found != 1:
        raise ValueError(f"expected one block called {name}, found {found}")
    return text


def write_block(path: Path, name: str, content: str) -> None:
    path.write_text(replace_block(path.read_text(encoding="utf-8"), name, content), "utf-8")


# Every table is 840 pixels wide, so that all tables on a page look alike.
WIDTHS = {2: [280, 560], 3: [180, 330, 330], 4: [210] * 4, 5: [168] * 5, 6: [140] * 6}


def inline(text: str) -> str:
    """GitHub does not read Markdown inside an HTML table, so links and bold text become HTML."""
    text = re.sub(r"`([^`]+)`", lambda m: f"<code>{escape(m[1], quote=False)}</code>", text)
    text = re.sub(r"<(https?://[^>]+)>", r'<a href="\1">\1</a>', text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', text)
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)


def table(header: list[str], rows: list[list[str]]) -> str:
    head = "".join(
        f'<th width="{width}" align="left">{inline(cell)}</th>'
        for width, cell in zip(WIDTHS[len(header)], header, strict=True)
    )
    body = ["<tr>" + "".join(f"<td>{inline(cell)}</td>" for cell in row) + "</tr>" for row in rows]
    return "\n".join(["<table>", f"<tr>{head}</tr>", *body, "</table>"])
