"""micro-tool-factory CLI（静的サイト生成・PDFテンプレート生成）。"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from micro_tool_factory.generator import build_site
from micro_tool_factory.pdf_factory import build_all_pdf_products


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def _cmd_build(args: argparse.Namespace) -> int:
    """静的サイト（10種ミニツール）とPDFテンプレート2種を一括生成する。"""
    out = Path(args.output) if args.output else (_repo_root() / "dist" / "site")
    res = build_site(output_dir=out)
    print(f"静的サイト生成完了: {res.pages_generated} ページ -> {res.output_dir}")

    if not args.site_only:
        pdf_dir = Path(args.pdf_output) if args.pdf_output else (_repo_root() / "dist" / "products")
        pdfs = build_all_pdf_products(output_dir=pdf_dir)
        for p in pdfs:
            print(f"PDF商品生成完了: {p} ({p.stat().st_size:,} bytes)")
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
