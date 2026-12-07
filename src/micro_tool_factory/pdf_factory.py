"""柱2：BOOTH / Gumroad 自動販売用のA4印刷PDFテンプレート工場。"""

from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.pdfgen import canvas


def _register_jp_font() -> str:
    """追加フォントファイル不要で全OS動作する日本語CIDフォントを登録して返す。"""
    font_name = "HeiseiKakuGo-W5"
    if font_name not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(UnicodeCIDFont(font_name))
    return font_name


def _draw_header(c: canvas.Canvas, font: str, title: str, subtitle: str) -> None:
    width, height = A4
    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.rect(0, height - 26 * mm, width, 26 * mm, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont(font, 16)
    c.drawString(16 * mm, height - 13 * mm, title)
    c.setFont(font, 9.5)
    c.drawString(16 * mm, height - 20 * mm, subtitle)


def build_subscription_audit_pdf(output_path: Path) -> Path:
    """家計サブスク棚卸し＆固定費見直しA4ワークシートPDFを生成する。"""
    font = _register_jp_font()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(output_path), pagesize=A4)
    width, height = A4

    _draw_header(
        c,
        font,
        "サブスク棚卸し＆固定費見直しワークシート（A4）",
        "四半期に1回、カード明細の定期課金を書き出して「年間コスト」と「解約候補」を可視化",
    )

    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont(font, 10)
    c.drawString(16 * mm, height - 35 * mm, "記入日：20____年____月____日　　現在の月額合計：____________円　→　目標：____________円")

    # 表ヘッダーと記入行（16行）
    cols = [16, 72, 102, 128, 152, 174, 194]
    headers = ["サービス名", "カテゴリ", "月額(円)", "年額(×12)", "利用頻度", "継続/解約"]
    y_top = height - 44 * mm
    row_h = 12 * mm

    c.setFillColor(colors.HexColor("#eff6ff"))
    c.rect(cols[0] * mm, y_top - row_h, (cols[-1] - cols[0]) * mm, row_h, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#1e293b"))
    c.setFont(font, 9)
    for idx, label in enumerate(headers):
        c.drawString((cols[idx] + 2) * mm, y_top - 8 * mm, label)

    c.setStrokeColor(colors.HexColor("#cbd5e1"))
    for row in range(1, 17):
        y = y_top - row_h * (row + 1)
        c.rect(cols[0] * mm, y, (cols[-1] - cols[0]) * mm, row_h, fill=0, stroke=1)
        for x in cols[1:-1]:
            c.line(x * mm, y, x * mm, y + row_h)

    # 下部サマリー枠
    c.setFillColor(colors.HexColor("#f8fafc"))
    c.rect(16 * mm, 16 * mm, 178 * mm, 24 * mm, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont(font, 9.5)
    c.drawString(20 * mm, 33 * mm, "【見直しメモ・解約アクション】")
    c.drawString(20 * mm, 25 * mm, "□ 1ヶ月使っていないサービスを3つ丸をつける　□ 年間節約見込額：____________円")
    c.drawString(20 * mm, 19 * mm, "□ 次回棚卸し予定日（3ヶ月後）：20____年____月____日")

    c.showPage()
    c.save()
    return output_path


def build_exam_schedule_pdf(output_path: Path) -> Path:
    """資格試験・逆算勉強スケジュール管理A4シートPDFを生成する。"""
    font = _register_jp_font()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(output_path), pagesize=A4)
    width, height = A4

    _draw_header(
        c,
        font,
        "資格試験 逆算勉強スケジュール管理シート（A4）",
        "試験日から逆算して「1日ノルマ」と「3周復習チェック」を1枚で管理",
    )

    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont(font, 10)
    c.drawString(16 * mm, height - 35 * mm, "目標資格：______________________　試験日：20____/__/__　1日ノルマ：______ページ/問")

    cols = [16, 42, 114, 134, 154, 174, 194]
    headers = ["週 / 日付", "学習範囲（章・単元）", "1周目", "2周目", "3周目", "達成度"]
    y_top = height - 44 * mm
    row_h = 12 * mm

    c.setFillColor(colors.HexColor("#eff6ff"))
    c.rect(cols[0] * mm, y_top - row_h, (cols[-1] - cols[0]) * mm, row_h, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#1e293b"))
    c.setFont(font, 9)
    for idx, label in enumerate(headers):
        c.drawString((cols[idx] + 2) * mm, y_top - 8 * mm, label)

    c.setStrokeColor(colors.HexColor("#cbd5e1"))
    for row in range(1, 17):
        y = y_top - row_h * (row + 1)
        c.rect(cols[0] * mm, y, (cols[-1] - cols[0]) * mm, row_h, fill=0, stroke=1)
        for x in cols[1:-1]:
            c.line(x * mm, y, x * mm, y + row_h)

    c.setFillColor(colors.HexColor("#f8fafc"))
    c.rect(16 * mm, 16 * mm, 178 * mm, 24 * mm, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont(font, 9.5)
    c.drawString(20 * mm, 33 * mm, "【弱点・模試スコア記録】")
    c.drawString(20 * mm, 25 * mm, "模試①：____点（__/__）　模試②：____点（__/__）　合格ライン：____点")
    c.drawString(20 * mm, 19 * mm, "直前1週間で見直す最優先単元：________________________________________________")

    c.showPage()
    c.save()
    return output_path


def build_moving_checklist_pdf(output_path: Path) -> Path:
    """引っ越し手続き＆荷造り完全チェックリスト（A4）PDFを生成する。"""
    font = _register_jp_font()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(output_path), pagesize=A4)
    _, height = A4

    _draw_header(
        c,
        font,
        "引っ越し手続き＆荷造り完全チェックリスト（A4）",
        "退去1ヶ月前〜引っ越し後2週間までの漏れゼロ管理シート",
    )

    sections = [
        ("【1ヶ月〜2週間前】", [
            "管理会社へ退去連絡・解約届の提出",
            "引っ越し業者の相見積もり・予約確定",
            "粗大ゴミ・不用品の処分予約（自治体回収）",
            "インターネット回線の移転・解約手続き",
        ]),
        ("【2週間前〜前日】", [
            "役所へ転出届の提出（マイナポータル可）",
            "電気・ガス・水道の停止＆新居の開始連絡",
            "郵便局の転送届（e転居）を登録",
            "冷蔵庫の水抜き・洗濯機の排水準備",
        ]),
        ("【引っ越し当日〜2週間以内】", [
            "新居の役所へ転入届・マイナンバー住所変更",
            "運転免許証・銀行・クレカ・保険の住所変更",
            "新居のキズ写真撮影（退去時トラブル防止）",
            "ネットショッピング配送先住所の更新",
        ]),
    ]

    y = height - 38 * mm
    for sec_title, items in sections:
        c.setFillColor(colors.HexColor("#1e3a8a"))
        c.setFont(font, 11)
        c.drawString(16 * mm, y, sec_title)
        y -= 7 * mm
        c.setFillColor(colors.HexColor("#0f172a"))
        c.setFont(font, 9.5)
        for item in items:
            c.rect(18 * mm, y - 1 * mm, 3.8 * mm, 3.8 * mm, fill=0, stroke=1)
            c.drawString(25 * mm, y, item)
            c.setStrokeColor(colors.HexColor("#e2e8f0"))
            c.line(16 * mm, y - 3.5 * mm, 194 * mm, y - 3.5 * mm)
            c.setStrokeColor(colors.HexColor("#334155"))
            y -= 9.5 * mm
        y -= 5 * mm

    c.showPage()
    c.save()
    return output_path


def build_monthly_budget_pdf(output_path: Path) -> Path:
    """固定費・変動費・先取り貯蓄 月次家計シート（A4）PDFを生成する。"""
    font = _register_jp_font()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(output_path), pagesize=A4)
    _, height = A4

    _draw_header(
        c,
        font,
        "固定費・変動費・先取り貯蓄 月次家計シート（A4）",
        "毎月1枚で「手取り・先取り投資・固定費・変動費・残額」をシンプル把握",
    )

    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont(font, 10)
    c.drawString(16 * mm, height - 35 * mm, "対象月：20____年____月　手取り収入：____________円　先取り貯蓄/NISA：____________円")

    cols = [16, 86, 122, 158, 194]
    headers = ["費目（固定費・変動費）", "予算(円)", "実績(円)", "差額(円)"]
    y_top = height - 44 * mm
    row_h = 12 * mm

    c.setFillColor(colors.HexColor("#eff6ff"))
    c.rect(cols[0] * mm, y_top - row_h, (cols[-1] - cols[0]) * mm, row_h, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#1e293b"))
    c.setFont(font, 9)
    for idx, label in enumerate(headers):
        c.drawString((cols[idx] + 2) * mm, y_top - 8 * mm, label)

    preset_rows = [
        "住居費（家賃・住宅ローン）", "水道光熱費（電気・ガス・水道）", "通信費（スマホ・ネット）",
        "保険料・サブスク合計", "食費（自炊・外食）", "日用品・消耗品",
        "交通費・車維持費", "教育・書籍・自己投資", "趣味・交際費",
        "医療・被服・美容", "特別費（旅行・家電・冠婚葬祭）", "予備費・その他",
        "【支出合計】", "【今月の黒字/赤字】",
    ]
    c.setStrokeColor(colors.HexColor("#cbd5e1"))
    for idx, name in enumerate(preset_rows, start=1):
        y = y_top - row_h * (idx + 1)
        c.rect(cols[0] * mm, y, (cols[-1] - cols[0]) * mm, row_h, fill=0, stroke=1)
        for x in cols[1:-1]:
            c.line(x * mm, y, x * mm, y + row_h)
        c.setFillColor(colors.HexColor("#0f172a"))
        c.setFont(font, 9)
        c.drawString((cols[0] + 2) * mm, y + 4 * mm, name)

    c.showPage()
    c.save()
    return output_path


def build_habit_tracker_pdf(output_path: Path) -> Path:
    """30日間 習慣化＆読書・運動トラッカー（A4）PDFを生成する。"""
    font = _register_jp_font()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(output_path), pagesize=A4)
    _, height = A4

    _draw_header(
        c,
        font,
        "30日間 習慣化＆読書・運動トラッカー（A4）",
        "毎日チェックを塗るだけで継続率を可視化（勉強・筋トレ・読書・節約に）",
    )

    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont(font, 10)
    c.drawString(16 * mm, height - 35 * mm, "開始日：20____年____月____日　　今月の最優先テーマ：________________________________")

    y_top = height - 46 * mm
    habit_w = 56 * mm
    day_w = 4.0 * mm
    row_h = 15 * mm

    c.setFont(font, 7)
    for d in range(1, 31):
        c.drawCentredString(16 * mm + habit_w + (d - 0.5) * day_w, y_top + 2 * mm, str(d))

    c.setStrokeColor(colors.HexColor("#94a3b8"))
    for r in range(12):
        y = y_top - (r + 1) * row_h
        c.rect(16 * mm, y, habit_w, row_h, fill=0, stroke=1)
        c.setFont(font, 8.5)
        c.drawString(18 * mm, y + 6 * mm, f"{r + 1}.")
        for d in range(30):
            c.rect(16 * mm + habit_w + d * day_w, y, day_w, row_h, fill=0, stroke=1)

    c.showPage()
    c.save()
    return output_path


def build_all_pdf_products(output_dir: Path) -> list[Path]:
    """全デジタルPDF商品（A4ワークシート5点セット）を生成して出力パス一覧を返す。"""
    return [
        build_subscription_audit_pdf(output_dir / "subscription_audit_sheet_a4.pdf"),
        build_exam_schedule_pdf(output_dir / "exam_reverse_schedule_a4.pdf"),
        build_moving_checklist_pdf(output_dir / "moving_checklist_a4.pdf"),
        build_monthly_budget_pdf(output_dir / "monthly_budget_sheet_a4.pdf"),
        build_habit_tracker_pdf(output_dir / "habit_tracker_30days_a4.pdf"),
    ]


def build_booth_release_pack(output_dir: Path) -> tuple[Path, Path]:
    """BOOTHへそのまま出品できるZIPファイルとコピペ用出品テキストを生成する。"""
    import zipfile

    pdfs = build_all_pdf_products(output_dir)
    pack_dir = output_dir / "booth_pack"
    pack_dir.mkdir(parents=True, exist_ok=True)

    readme_text = (
        "くらしのA4印刷用ワークシート 5点セット（PDF）\n"
        "========================================\n"
        "ご購入ありがとうございます。\n"
        "ご家庭のプリンターやコンビニプリント（A4サイズ）で印刷して、何度でもご利用いただけます。\n"
        "iPad / GoodNotes 等のノートアプリに読み込んで手書き管理する用途にもおすすめです。\n\n"
        "【収録ファイル（全5点・A4縦）】\n"
        "1. subscription_audit_sheet_a4.pdf : サブスク棚卸し＆固定費見直しワークシート\n"
        "2. exam_reverse_schedule_a4.pdf    : 資格試験 逆算勉強スケジュール管理シート\n"
        "3. moving_checklist_a4.pdf         : 引っ越し手続き＆荷造り完全チェックリスト\n"
        "4. monthly_budget_sheet_a4.pdf     : 固定費・変動費・先取り貯蓄 月次家計シート\n"
        "5. habit_tracker_30days_a4.pdf     : 30日間 習慣化＆読書・運動トラッカー\n\n"
        "【利用規約】\n"
        "・個人利用の範囲で何度でも印刷・複製してご使用いただけます。\n"
        "・データの再配布・転売・自作発言はご遠慮ください。\n"
    )

    zip_path = pack_dir / "kurashi_a4_worksheets_5set.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for pdf in pdfs:
            zf.write(pdf, arcname=pdf.name)
        zf.writestr("README.txt", readme_text)

    listing_md = """# BOOTH 出品用コピペ原稿

## 商品名（そのままコピー）
【印刷してすぐ使える】家計・固定費・資格勉強・引っ越し・習慣化 A4実用ワークシート5点セット（PDF）

## 推奨価格
300 円（税込）

## カテゴリ目安
電子書籍 / 実用・テンプレート / 素材データ

## タグ（コピー用）
家計簿, テンプレート, PDF, ワークシート, サブスク管理, 資格勉強, 習慣トラッカー, 引っ越しチェックリスト, A4印刷, GoodNotes

## 商品説明文（そのままコピー）
日々の「家計管理・固定費見直し・資格勉強・引っ越し手続き・習慣化」を、**A4用紙1枚にスッキリ整理できる印刷用PDFワークシート5点セット**です。

スマホアプリが続かなかった方や、紙に書いて頭を整理したい方、iPad（GoodNotes等）で書き込みたい方におすすめです。

### 収録内容（PDF 5点・すべてA4サイズ）
1. **サブスク棚卸し＆固定費見直しシート**
   - 見落としがちな月額課金を書き出し、年間コストと解約候補を一目で可視化。
2. **資格試験 逆算勉強スケジュール管理シート**
   - 試験日から逆算した1日ノルマと、問題集の3周復習チェックを1枚で管理。
3. **引っ越し手続き＆荷造り完全チェックリスト**
   - 退去1ヶ月前〜引っ越し後2週間までの役所・インフラ・住所変更手続きを漏れなく管理。
4. **固定費・変動費・先取り貯蓄 月次家計シート**
   - 毎月1枚で「手取り・先取り投資/貯蓄・固定費・変動費・黒字額」をシンプル把握。
5. **30日間 習慣化＆読書・運動トラッカー**
   - 最大12個の習慣を30日マスで塗りつぶして継続率を可視化。

### 特徴
- 自宅プリンター・コンビニプリント（A4）対応
- iPad / タブレットのPDFノートアプリでもそのまま書き込み可能
- 一度購入すれば個人利用の範囲で何度でも印刷して使えます

### 連動無料Webツール
計算の目安出しに使える無料Webツール集も公開しています：
https://hoshiyomi365.github.io/micro-tool-factory/

### 注意事項
- デジタルデータ（ZIP形式・PDF5点＋README）のダウンロード販売です。紙の発送はありません。
- 再配布・転売はご遠慮ください。
"""
    listing_path = pack_dir / "booth_listing_copy.md"
    listing_path.write_text(listing_md, encoding="utf-8")
    return zip_path, listing_path
