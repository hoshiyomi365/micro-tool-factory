"""BOOTH出品用サムネイル画像(1200x1200)とサイトOGP画像(1200x630)の自動生成モジュール。"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

_FONT_CANDIDATES_BOLD = [
    "/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc",
    "/System/Library/Fonts/ヒラギノ角ゴシック W5.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]

_FONT_CANDIDATES_REGULAR = [
    "/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc",
    "/System/Library/Fonts/ヒラギノ角ゴシック W4.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]


def _load_font(size: int, *, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = _FONT_CANDIDATES_BOLD if bold else _FONT_CANDIDATES_REGULAR
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size=size)
            except OSError:
                continue
    return ImageFont.load_default()


def build_booth_cover_image(output_path: Path, price_jpy: int = 300) -> Path:
    """BOOTH商品一覧で視認性の高い 1200x1200 カバー画像(PNG)を生成する。"""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", (1200, 1200), "#f8fafc")
    draw = ImageDraw.Draw(img)

    # 上部ネイビー帯
    draw.rectangle([(0, 0), (1200, 340)], fill="#1e3a8a")
    # バッジ
    draw.rounded_rectangle([(80, 56), (480, 124)], radius=32, fill="#3b82f6")
    draw.text((112, 74), "印刷してすぐ使える PDF", fill="#ffffff", font=_load_font(30, bold=True))

    # メインタイトル
    draw.text((80, 156), "くらしの実用ワークシート", fill="#ffffff", font=_load_font(66, bold=True))
    draw.text((80, 240), "A4テンプレート 5点セット", fill="#bfdbfe", font=_load_font(54, bold=True))

    # 収録5点カード
    items = [
        ("01", "サブスク棚卸し＆固定費見直しシート"),
        ("02", "資格試験 逆算勉強スケジュール管理"),
        ("03", "引っ越し手続き＆荷造りチェックリスト"),
        ("04", "固定費・先取り貯蓄 月次家計シート"),
        ("05", "30日間 習慣化＆読書・運動トラッカー"),
    ]
    y = 390
    for num, label in items:
        draw.rounded_rectangle([(80, y), (1120, y + 106)], radius=18, fill="#ffffff", outline="#cbd5e1", width=3)
        draw.rounded_rectangle([(104, y + 20), (192, y + 86)], radius=12, fill="#eff6ff")
        draw.text((124, y + 34), num, fill="#2563eb", font=_load_font(34, bold=True))
        draw.text((222, y + 34), label, fill="#0f172a", font=_load_font(36, bold=True))
        y += 126

    # 下部フッター＆価格バッジ
    draw.rounded_rectangle([(80, 1040), (770, 1140)], radius=18, fill="#e0f2fe")
    draw.text((114, 1070), "A4印刷 / コンビニ印刷 / GoodNotes対応", fill="#0369a1", font=_load_font(30, bold=True))

    draw.rounded_rectangle([(810, 1030), (1120, 1148)], radius=22, fill="#2563eb")
    draw.text((858, 1062), f"5点 {price_jpy}円", fill="#ffffff", font=_load_font(46, bold=True))

    img.save(output_path, format="PNG")
    return output_path


def build_booth_tax_cover_image(output_path: Path, price_jpy: int = 500) -> Path:
    """BOOTH第2弾（確定申告・副業・節税パック）用の 1200x1200 カバー画像(PNG)を生成する。"""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", (1200, 1200), "#f8fafc")
    draw = ImageDraw.Draw(img)

    # 上部エメラルドグリーン帯
    draw.rectangle([(0, 0), (1200, 340)], fill="#065f46")
    draw.rounded_rectangle([(80, 56), (560, 124)], radius=32, fill="#10b981")
    draw.text((112, 74), "年末調整・確定申告 完全整理 PDF", fill="#ffffff", font=_load_font(28, bold=True))

    draw.text((80, 156), "確定申告＆節税ワークシート", fill="#ffffff", font=_load_font(62, bold=True))
    draw.text((80, 240), "A4実用テンプレート 5点セット", fill="#a7f3d0", font=_load_font(52, bold=True))

    items = [
        ("01", "医療費控除 領収書まとめ＆還付チェック"),
        ("02", "副業・フリーランス 売上＆経費仕分け台帳"),
        ("03", "ふるさと納税 寄付履歴＆ワンストップ管理"),
        ("04", "年末調整＆確定申告 必要書類チェック表"),
        ("05", "年収の壁（103・106・130万）月別累計表"),
    ]
    y = 390
    for num, label in items:
        draw.rounded_rectangle([(80, y), (1120, y + 106)], radius=18, fill="#ffffff", outline="#cbd5e1", width=3)
        draw.rounded_rectangle([(104, y + 20), (192, y + 86)], radius=12, fill="#ecfdf5")
        draw.text((124, y + 34), num, fill="#059669", font=_load_font(34, bold=True))
        draw.text((222, y + 34), label, fill="#0f172a", font=_load_font(35, bold=True))
        y += 126

    draw.rounded_rectangle([(80, 1040), (770, 1140)], radius=18, fill="#d1fae5")
    draw.text((114, 1070), "e-Tax下書き / A4印刷 / GoodNotes対応", fill="#065f46", font=_load_font(30, bold=True))

    draw.rounded_rectangle([(810, 1030), (1120, 1148)], radius=22, fill="#059669")
    draw.text((858, 1062), f"5点 {price_jpy}円", fill="#ffffff", font=_load_font(46, bold=True))

    img.save(output_path, format="PNG")
    return output_path


def build_booth_complete_cover_image(output_path: Path, price_jpy: int = 680) -> Path:
    """BOOTH第3弾（全部入り10点セット・680円）用の 1200x1200 カバー画像(PNG)を生成する。"""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", (1200, 1200), "#0f172a")
    draw = ImageDraw.Draw(img)

    # ゴールドアクセント上部帯
    draw.rectangle([(0, 0), (1200, 350)], fill="#1e293b")
    draw.rectangle([(0, 0), (1200, 16)], fill="#f59e0b")
    draw.rounded_rectangle([(80, 56), (620, 124)], radius=32, fill="#f59e0b")
    draw.text((112, 74), "全部入りコンプリート版｜120円お得", fill="#0f172a", font=_load_font(28, bold=True))

    draw.text((80, 156), "家計×確定申告×習慣化", fill="#ffffff", font=_load_font(64, bold=True))
    draw.text((80, 240), "A4実用ワークシート 全10点セット", fill="#fde68a", font=_load_font(50, bold=True))

    left_items = [
        "01 サブスク棚卸しシート",
        "02 資格逆算スケジュール",
        "03 引っ越しチェック表",
        "04 月次家計＆貯蓄シート",
        "05 30日間 習慣トラッカー",
    ]
    right_items = [
        "06 医療費控除まとめ表",
        "07 副業 売上＆経費台帳",
        "08 ふるさと納税管理表",
        "09 確定申告 書類チェック",
        "10 年収の壁 月別累計表",
    ]
    y = 395
    for left, right in zip(left_items, right_items):
        draw.rounded_rectangle([(60, y), (585, y + 98)], radius=16, fill="#1e293b", outline="#334155", width=2)
        draw.text((84, y + 30), left, fill="#f8fafc", font=_load_font(30, bold=True))
        draw.rounded_rectangle([(615, y), (1140, y + 98)], radius=16, fill="#1e293b", outline="#334155", width=2)
        draw.text((639, y + 30), right, fill="#a7f3d0", font=_load_font(30, bold=True))
        y += 118

    draw.rounded_rectangle([(60, 1030), (760, 1140)], radius=18, fill="#1e293b", outline="#f59e0b", width=2)
    draw.text((92, 1066), "自宅A4印刷 / コンビニ印刷 / GoodNotes対応", fill="#fde68a", font=_load_font(28, bold=True))

    draw.rounded_rectangle([(790, 1024), (1140, 1146)], radius=22, fill="#f59e0b")
    draw.text((826, 1058), f"10点 {price_jpy}円", fill="#0f172a", font=_load_font(46, bold=True))

    img.save(output_path, format="PNG")
    return output_path


def build_site_ogp_image(output_path: Path, site_name: str, tool_count: int) -> Path:
    """SNSシェア用の 1200x630 OGP画像(PNG)を生成する。"""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", (1200, 630), "#0f172a")
    draw = ImageDraw.Draw(img)

    draw.rectangle([(0, 0), (1200, 16)], fill="#3b82f6")
    draw.rounded_rectangle([(80, 80), (470, 146)], radius=30, fill="#1d4ed8")
    draw.text((112, 96), f"完全無料・登録不要 / 全{tool_count}種", fill="#ffffff", font=_load_font(28, bold=True))

    draw.text((80, 200), site_name, fill="#ffffff", font=_load_font(70, bold=True))
    draw.text((80, 315), "家計・節約・学習・健康の計算を3秒で。", fill="#94a3b8", font=_load_font(38, bold=False))

    chips = ["新NISA複利", "ふるさと納税", "電気代", "単位価格比較", "資格スケジュール", "BMI / TDEE"]
    x = 80
    for chip in chips:
        w = len(chip) * 26 + 44
        if x + w > 1120:
            break
        draw.rounded_rectangle([(x, 430), (x + w, 492)], radius=14, fill="#1e293b", outline="#334155", width=2)
        draw.text((x + 22, 446), chip, fill="#e2e8f0", font=_load_font(24, bold=True))
        x += w + 16

    img.save(output_path, format="PNG")
    return output_path
