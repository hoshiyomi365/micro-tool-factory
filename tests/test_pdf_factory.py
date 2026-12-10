"""デジタル商品用A4印刷PDFテンプレート自動生成工場の単体テスト。"""

import zipfile
from pathlib import Path

from micro_tool_factory.pdf_factory import build_all_pdf_products, build_booth_release_pack


def test_build_all_pdf_products_creates_valid_pdfs(tmp_path: Path) -> None:
    """BOOTH/Gumroad出品用のA4 PDFテンプレート5種がすべて有効なPDFとして生成される。"""
    generated = build_all_pdf_products(output_dir=tmp_path)
    assert len(generated) == 5
    for pdf_path in generated:
        assert pdf_path.exists()
        raw = pdf_path.read_bytes()
        assert raw.startswith(b"%PDF-")
        assert len(raw) > 2000


def test_build_booth_release_pack_creates_zip_and_listing_copy(tmp_path: Path) -> None:
    """BOOTH出品用ZIP（PDF5点+README）とコピペ原稿が正しく生成される。"""
    zip_path, listing_path = build_booth_release_pack(output_dir=tmp_path)
    assert zip_path.exists()
    assert listing_path.exists()
    with zipfile.ZipFile(zip_path, "r") as zf:
        names = set(zf.namelist())
        assert len(names) == 6  # 5 PDFs + README.txt
        assert "README.txt" in names
    copy_text = listing_path.read_text(encoding="utf-8")
    assert "300 円" in copy_text
    assert "https://hoshiyomi365.github.io/micro-tool-factory/" in copy_text


def test_build_booth_cover_image_creates_1200x1200_png(tmp_path: Path) -> None:
    """BOOTH出品用サムネイル画像(1200x1200 PNG)が正しく生成される。"""
    from PIL import Image

    from micro_tool_factory.image_factory import build_booth_cover_image

    cover = build_booth_cover_image(tmp_path / "cover.png", price_jpy=300)
    assert cover.exists()
    with Image.open(cover) as im:
        assert im.size == (1200, 1200)


def test_build_booth_tax_release_pack_and_cover(tmp_path: Path) -> None:
    """BOOTH第2弾（500円・確定申告パック）のZIP・原稿・1200x1200サムネが正しく生成される。"""
    from PIL import Image

    from micro_tool_factory.image_factory import build_booth_tax_cover_image
    from micro_tool_factory.pdf_factory import build_booth_tax_release_pack

    zip_path, listing_path = build_booth_tax_release_pack(output_dir=tmp_path)
    assert zip_path.exists()
    assert listing_path.exists()
    with zipfile.ZipFile(zip_path, "r") as zf:
        names = set(zf.namelist())
        assert len(names) == 6
        assert "medical_deduction_sheet_a4.pdf" in names
        assert "README.txt" in names
    copy_text = listing_path.read_text(encoding="utf-8")
    assert "500 円" in copy_text

    cover = build_booth_tax_cover_image(tmp_path / "tax_cover.png", price_jpy=500)
    assert cover.exists()
    with Image.open(cover) as im:
        assert im.size == (1200, 1200)
