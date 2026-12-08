"""静的サイトジェネレーター（10種ツール・SEO・アフィリエイト枠）の単体テスト。"""

from pathlib import Path

from micro_tool_factory.generator import build_site, load_monetization, load_tools


def test_load_25_tools_from_yaml() -> None:
    """config/tools.yaml から25種のツール定義が重複なく読み込まれる。"""
    tools = load_tools()
    assert len(tools) == 25
    slugs = [t.slug for t in tools]
    assert len(set(slugs)) == 25
    assert "nisa-compound" in slugs
    assert "bmi-ideal-weight" in slugs
    assert "protein-intake-calc" in slugs


def test_build_site_generates_all_pages_sitemap_and_structured_data(tmp_path: Path) -> None:
    """ビルドでトップ・25ツールHTML・sitemap.xml・robots.txt・JSON-LDがすべて生成される。"""
    tools = load_tools()
    monetization = load_monetization()
    result = build_site(output_dir=tmp_path, tools=tools, monetization=monetization)

    assert result.pages_generated == 27  # index + privacy + 25 tools
    assert (tmp_path / "index.html").exists()
    assert (tmp_path / "privacy.html").exists()
    assert (tmp_path / "assets" / "ogp.png").exists()
    assert (tmp_path / "sitemap.xml").exists()
    assert (tmp_path / "robots.txt").exists()
    js_text = (tmp_path / "assets" / "calculators.js").read_text(encoding="utf-8")

    sitemap = (tmp_path / "sitemap.xml").read_text(encoding="utf-8")
    for tool in tools:
        page = tmp_path / "tools" / f"{tool.slug}.html"
        assert page.exists()
        html = page.read_text(encoding="utf-8")
        assert tool.title in html
        assert "application/ld+json" in html
        assert tool.calculator_id in html
        assert f"{tool.calculator_id}()" in js_text
        assert "https://byosoku-tools.booth.pm/items/9328887" in html
        assert f"/tools/{tool.slug}.html" in sitemap
