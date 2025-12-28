from papertalk.pdf_utils import build_metadata_block, slugify


def test_slugify_normalizes_and_falls_back():
    assert slugify("Attention Is All You Need!") == "attention-is-all-you-need"
    assert slugify("   ") == "paper"


def test_build_metadata_block_produces_markdown_table():
    block = build_metadata_block({"Paper ID": "p1", "Title": "Transformer"})
    lines = block.splitlines()
    assert lines[0] == "| 属性 | 值 |"
    assert lines[1] == "| --- | --- |"
    assert "| Paper ID | p1 |" in lines
    assert "| Title | Transformer |" in lines
