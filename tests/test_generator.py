"""静的サイトジェネレーター（10種ツール・SEO・アフィリエイト枠）の単体テスト。"""

from pathlib import Path

from micro_tool_factory.generator import build_site, load_monetization, load_tools


def test_load_35_tools_from_yaml() -> None:
    """config/tools.yaml から35種のツール定義が重複なく読み込まれる。"""
    tools = load_tools()
    assert len(tools) == 35
    slugs = [t.slug for t in tools]
    assert len(set(slugs)) == 35
    assert "nisa-compound" in slugs
    assert "salary-take-home" in slugs
    assert "medical-deduction" in slugs
    assert "sleep-cycle-calc" in slugs


def test_build_site_generates_all_pages_sitemap_and_structured_data(tmp_path: Path) -> None:
    """ビルドでトップ・35ツールHTML・sitemap.xml・robots.txt・JSON-LDがすべて生成される。"""
    tools = load_tools()
    monetization = load_monetization()
    result = build_site(output_dir=tmp_path, tools=tools, monetization=monetization)

    assert result.pages_generated == 37  # index + privacy + 35 tools
    assert (tmp_path / "index.html").exists()
    assert (tmp_path / "privacy.html").exists()
    assert (tmp_path / "assets" / "ogp.png").exists()
    assert (tmp_path / "sitemap.xml").exists()
    assert (tmp_path / "robots.txt").exists()
    assert (tmp_path / "llms.txt").exists()
    js_text = (tmp_path / "assets" / "calculators.js").read_text(encoding="utf-8")

    sitemap = (tmp_path / "sitemap.xml").read_text(encoding="utf-8")
    for tool in tools:
        page = tmp_path / "tools" / f"{tool.slug}.html"
        assert page.exists()
        html = page.read_text(encoding="utf-8")
        assert tool.title in html
        assert "application/ld+json" in html
        assert "FAQPage" in html
        assert 'rel="canonical"' in html
        assert "shareResultX()" in html
        assert tool.calculator_id in html
        assert f"{tool.calculator_id}()" in js_text
        expected_booth = (
            "https://byosoku-tools.booth.pm/items/9345439"
            if tool.slug in {
                "medical-deduction",
                "side-job-tax",
                "furusato-limit",
                "part-time-wall",
                "salary-take-home",
                "retirement-tax",
                "ideco-tax-save",
                "bonus-take-home",
            }
            else "https://byosoku-tools.booth.pm/items/9328887"
        )
        assert expected_booth in html
        assert "tag=mj32js1232js1-22" in html
        assert "hb.afl.rakuten.co.jp/hgc/2c8d712a.4c61a3ee.2c8d712b.be80de1a/" in html
        # BOOTH CTA が楽天・Amazonリンクより上位に配置されていること
        assert html.index(expected_booth) < html.index("楽天市場で探す")
        assert f"/tools/{tool.slug}.html" in sitemap
