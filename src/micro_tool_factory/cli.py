"""micro-tool-factory CLI（静的サイト生成・PDFテンプレート生成）。"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from micro_tool_factory.generator import build_site, load_monetization
from micro_tool_factory.image_factory import (
    build_booth_complete_cover_image,
    build_booth_cover_image,
    build_booth_tax_cover_image,
)
from micro_tool_factory.pdf_factory import (
    build_booth_complete_bundle_pack,
    build_booth_release_pack,
    build_booth_tax_release_pack,
)


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def _cmd_build(args: argparse.Namespace) -> int:
    """静的サイト（35種ミニツール）とBOOTH出品用PDFパック2種・サムネ画像を一括生成する。"""
    mon = load_monetization()
    out = Path(args.output) if args.output else (_repo_root() / "dist" / "site")
    res = build_site(output_dir=out, monetization=mon)
    print(f"静的サイト生成完了: {res.pages_generated} ページ -> {res.output_dir}")

    if not args.site_only:
        pdf_dir = Path(args.pdf_output) if args.pdf_output else (_repo_root() / "dist" / "products")
        zip_path, listing_path = build_booth_release_pack(output_dir=pdf_dir)
        cover_path = build_booth_cover_image(
            pdf_dir / "booth_pack" / "booth_cover_1200x1200.png",
            price_jpy=mon.digital_store.featured_product_price_jpy,
        )
        print(f"BOOTH第1弾ZIP生成完了: {zip_path} ({zip_path.stat().st_size:,} bytes)")
        print(f"BOOTH第1弾サムネ生成完了: {cover_path} ({cover_path.stat().st_size:,} bytes)")
        print(f"BOOTH第1弾原稿生成完了: {listing_path}")

        tax_zip, tax_listing = build_booth_tax_release_pack(output_dir=pdf_dir)
        tax_cover = build_booth_tax_cover_image(
            pdf_dir / "booth_pack_tax" / "booth_tax_cover_1200x1200.png",
            price_jpy=mon.digital_store.tax_product_price_jpy,
        )
        print(f"BOOTH第2弾ZIP生成完了: {tax_zip} ({tax_zip.stat().st_size:,} bytes)")
        print(f"BOOTH第2弾サムネ生成完了: {tax_cover} ({tax_cover.stat().st_size:,} bytes)")
        print(f"BOOTH第2弾原稿生成完了: {tax_listing}")

        comp_zip, comp_listing = build_booth_complete_bundle_pack(output_dir=pdf_dir)
        comp_cover = build_booth_complete_cover_image(
            pdf_dir / "booth_pack_complete" / "booth_complete_cover_1200x1200.png",
            price_jpy=mon.digital_store.complete_product_price_jpy,
        )
        print(f"BOOTH第3弾ZIP生成完了: {comp_zip} ({comp_zip.stat().st_size:,} bytes)")
        print(f"BOOTH第3弾サムネ生成完了: {comp_cover} ({comp_cover.stat().st_size:,} bytes)")
        print(f"BOOTH第3弾原稿生成完了: {comp_listing}")
    return 0


def main(argv: list[str] | None = None) -> int:
    """CLI エントリポイント。"""
    parser = argparse.ArgumentParser(prog="tool-factory", description="維持費$0ミニツール静的サイト＆PDF自動生成CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_build = sub.add_parser("build", help="静的サイトとPDFテンプレートを一括ビルド")
    p_build.add_argument("--output", default="", help="サイト出力先ディレクトリ（既定: dist/site）")
    p_build.add_argument("--pdf-output", default="", help="PDF出力先ディレクトリ（既定: dist/products）")
    p_build.add_argument("--site-only", action="store_true", help="静的サイトのみビルド")
    p_build.set_defaults(func=_cmd_build)

    parsed = parser.parse_args(argv)
    return parsed.func(parsed)


if __name__ == "__main__":
    sys.exit(main())
