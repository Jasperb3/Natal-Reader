import re
from md2pdf.core import md2pdf
from pathlib import Path
from natal_reader.utils.constants import CSS_FILE, CHARTS_DIR

_LIST_ITEM = re.compile(r"^(?:[-*+]|\d+\.)\s")


def separate_lists(md: str) -> str:
    """Insert a blank line before a list that directly follows a paragraph line.
    md2pdf >= 5 renders with Python-Markdown, which (unlike markdown2, used by
    md2pdf 1.x) folds such lists into the preceding paragraph as literal text."""
    out: list[str] = []
    in_fence = False
    for line in md.splitlines(keepends=True):
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
        elif not in_fence and _LIST_ITEM.match(line) and out:
            prev = out[-1]
            if prev.strip() and not _LIST_ITEM.match(prev) and not prev[:1].isspace():
                out.append("\n")
        out.append(line)
    return "".join(out)


def convert_md_to_pdf(md_file_path: Path) -> Path:
    """Convert a markdown file to a PDF file."""
    pdf_file_path = Path(md_file_path).with_suffix('.pdf')

    md2pdf(pdf_file_path,
           raw=separate_lists(Path(md_file_path).read_text()),
           base_url=CHARTS_DIR,
           css=CSS_FILE
    )

    return pdf_file_path


if __name__ == "__main__":
    md = '/home/j/ai/crewAI/astro/natal_reader/natal_reader/outputs/2025-04-27/Susanne_Pelke_20250427_004244.md'
    pdf = convert_md_to_pdf(md)
    print(f"PDF file saved to {pdf}")
