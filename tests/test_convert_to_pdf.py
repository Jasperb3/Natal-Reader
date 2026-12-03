import markdown

from natal_reader.utils.convert_to_pdf import separate_lists


def _render(md: str) -> str:
    # The engine md2pdf 5 uses (Python-Markdown) needs a blank line before a
    # list; the reports' LLM-written lists often follow a paragraph directly.
    return markdown.markdown(md, extensions=["markdown.extensions.tables"])


def test_list_after_paragraph_becomes_a_list():
    md = "Before reaching a conclusion, try asking:\n- What am I missing?\n- What might others see?\n"
    assert "<ul>" not in _render(md)  # the engine's behaviour this works around
    html = _render(separate_lists(md))
    assert "<ul>" in html and html.count("<li>") == 2


def test_ordered_list_after_paragraph_becomes_a_list():
    html = _render(separate_lists("Steps:\n1. First\n2. Second\n"))
    assert "<ol>" in html and html.count("<li>") == 2


def test_existing_lists_and_code_untouched():
    md = "Intro\n\n- a\n- b\n  continued\n\n```\ntext\n- not a list\n```\n"
    assert separate_lists(md) == md
