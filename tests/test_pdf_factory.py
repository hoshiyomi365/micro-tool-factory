"""デジタル商品用A4印刷PDFテンプレート自動生成工場の単体テスト。"""

from pathlib import Path

from micro_tool_factory.pdf_factory import build_all_pdf_products


def test_build_all_pdf_products_creates_valid_pdfs(tmp_path: Path) -> None:
    """BOOTH/Gumroad出品用のA4 PDFテンプレート5種がすべて有効なPDFとして生成される。"""
    generated = build_all_pdf_products(output_dir=tmp_path)
    assert len(generated) == 5
    for pdf_path in generated:
        assert pdf_path.exists()
        raw = pdf_path.read_bytes()
        assert raw.startswith(b"%PDF-")
        assert len(raw) > 2000
