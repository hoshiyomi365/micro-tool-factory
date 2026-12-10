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


def _draw_tax_header(c: canvas.Canvas, font: str, title: str, subtitle: str) -> None:
    """第2弾（確定申告・節税パック）用のエメラルドグリーン帯ヘッダー。"""
    width, height = A4
    c.setFillColor(colors.HexColor("#065f46"))
    c.rect(0, height - 26 * mm, width, 26 * mm, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont(font, 15.5)
    c.drawString(16 * mm, height - 13 * mm, title)
    c.setFont(font, 9.5)
    c.drawString(16 * mm, height - 20 * mm, subtitle)


def build_medical_deduction_pdf(output_path: Path) -> Path:
    """医療費控除 領収書まとめ＆還付チェックA4ワークシートPDFを生成する。"""
    font = _register_jp_font()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(output_path), pagesize=A4)
    _, height = A4

    _draw_tax_header(
        c,
        font,
        "医療費控除 領収書まとめ＆還付チェックシート（A4）",
        "家族全員の病院・薬局・通院交通費を1枚に集約（e-Tax医療費集計フォーム入力の下書きに最適）",
    )

    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont(font, 10)
    c.drawString(16 * mm, height - 35 * mm, "対象年：20____年分　　医療費合計：____________円　−　保険補てん額：____________円")

    cols = [16, 38, 66, 112, 138, 166, 194]
    headers = ["受診日", "受診者名", "病院・薬局名", "区分(診療/薬/交通)", "支払額(円)", "補てん額(円)"]
    y_top = height - 44 * mm
    row_h = 11.5 * mm

    c.setFillColor(colors.HexColor("#ecfdf5"))
    c.rect(cols[0] * mm, y_top - row_h, (cols[-1] - cols[0]) * mm, row_h, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#064e3b"))
    c.setFont(font, 8.5)
    for idx, label in enumerate(headers):
        c.drawString((cols[idx] + 1.8) * mm, y_top - 7.5 * mm, label)

    c.setStrokeColor(colors.HexColor("#cbd5e1"))
    for row in range(1, 17):
        y = y_top - row_h * (row + 1)
        c.rect(cols[0] * mm, y, (cols[-1] - cols[0]) * mm, row_h, fill=0, stroke=1)
        for x in cols[1:-1]:
            c.line(x * mm, y, x * mm, y + row_h)

    c.setFillColor(colors.HexColor("#f8fafc"))
    c.rect(16 * mm, 16 * mm, 178 * mm, 26 * mm, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont(font, 9)
    c.drawString(20 * mm, 35 * mm, "【控除対象チェック・保管メモ】")
    c.drawString(20 * mm, 27 * mm, "□ 電車・バス等の通院交通費（領収書なしでもメモで可）　□ 世帯で一番所得が高い人で申告")
    c.drawString(20 * mm, 20 * mm, "□ 医療費控除額 ＝（合計 − 補てん額）− 10万円（所得200万未満は5%）＝ ____________円")

    c.showPage()
    c.save()
    return output_path


def build_side_job_ledger_pdf(output_path: Path) -> Path:
    """副業・フリーランス 売上＆経費仕分け台帳（20万円判定付き）A4シートPDFを生成する。"""
    font = _register_jp_font()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(output_path), pagesize=A4)
    _, height = A4

    _draw_tax_header(
        c,
        font,
        "副業・フリーランス 売上＆経費仕分け台帳（A4）",
        "売上・必要経費・所得（利益）を毎月記録し「20万円ルール」と確定申告の漏れを防止",
    )

    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont(font, 10)
    c.drawString(16 * mm, height - 35 * mm, "対象年：20____年分　　年間売上：____________円　−　年間経費：____________円 ＝ 所得：____________円")

    cols = [16, 36, 92, 122, 146, 170, 194]
    headers = ["日付", "取引先・内容", "勘定科目(経費)", "売上(円)", "経費(円)", "領収書"]
    y_top = height - 44 * mm
    row_h = 11.5 * mm

    c.setFillColor(colors.HexColor("#ecfdf5"))
    c.rect(cols[0] * mm, y_top - row_h, (cols[-1] - cols[0]) * mm, row_h, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#064e3b"))
    c.setFont(font, 8.5)
    for idx, label in enumerate(headers):
        c.drawString((cols[idx] + 1.8) * mm, y_top - 7.5 * mm, label)

    c.setStrokeColor(colors.HexColor("#cbd5e1"))
    for row in range(1, 17):
        y = y_top - row_h * (row + 1)
        c.rect(cols[0] * mm, y, (cols[-1] - cols[0]) * mm, row_h, fill=0, stroke=1)
        for x in cols[1:-1]:
            c.line(x * mm, y, x * mm, y + row_h)

    c.setFillColor(colors.HexColor("#f8fafc"))
    c.rect(16 * mm, 16 * mm, 178 * mm, 26 * mm, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont(font, 9)
    c.drawString(20 * mm, 35 * mm, "【主な経費科目の目安】")
    c.drawString(20 * mm, 27 * mm, "通信費（スマホ・回線按分） / 消耗品費（10万円未満PC・備品） / 新聞図書費 / 支払手数料 / 荷造運賃")
    c.drawString(20 * mm, 20 * mm, "□ 所得20万円超 → 所得税の確定申告が必要　□ 20万円以下でも住民税の申告確認を忘れずに")

    c.showPage()
    c.save()
    return output_path


def build_furusato_tracker_pdf(output_path: Path) -> Path:
    """ふるさと納税 寄付履歴＆ワンストップ特例管理A4シートPDFを生成する。"""
    font = _register_jp_font()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(output_path), pagesize=A4)
    _, height = A4

    _draw_tax_header(
        c,
        font,
        "ふるさと納税 寄付履歴＆ワンストップ特例管理シート（A4）",
        "控除上限額の残枠・5自治体カウント・申請書返送・翌年6月の住民税控除確認まで1枚で完結",
    )

    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont(font, 10)
    c.drawString(16 * mm, height - 35 * mm, "対象年：20____年　　控除上限目安：____________円　　現在の寄付合計：____________円（残枠：__________円）")

    cols = [16, 36, 74, 114, 138, 166, 194]
    headers = ["寄付日", "自治体名", "返礼品メモ", "寄付額(円)", "特例申請", "受領書/控除"]
    y_top = height - 44 * mm
    row_h = 12 * mm

    c.setFillColor(colors.HexColor("#ecfdf5"))
    c.rect(cols[0] * mm, y_top - row_h, (cols[-1] - cols[0]) * mm, row_h, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#064e3b"))
    c.setFont(font, 8.5)
    for idx, label in enumerate(headers):
        c.drawString((cols[idx] + 1.8) * mm, y_top - 7.8 * mm, label)

    c.setStrokeColor(colors.HexColor("#cbd5e1"))
    for row in range(1, 15):
        y = y_top - row_h * (row + 1)
        c.rect(cols[0] * mm, y, (cols[-1] - cols[0]) * mm, row_h, fill=0, stroke=1)
        for x in cols[1:-1]:
            c.line(x * mm, y, x * mm, y + row_h)

    c.setFillColor(colors.HexColor("#f8fafc"))
    c.rect(16 * mm, 16 * mm, 178 * mm, 32 * mm, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont(font, 9)
    c.drawString(20 * mm, 41 * mm, "【年末〜翌年6月 漏れ防止チェック】")
    c.drawString(20 * mm, 33 * mm, "□ 12/31までに決済完了　□ ワンストップ特例は5自治体以内（翌年1/10必着・オンライン申請可）")
    c.drawString(20 * mm, 26 * mm, "□ 医療費控除や副業で確定申告する場合は「全自治体分」を確定申告に含める")
    c.drawString(20 * mm, 19 * mm, "□ 翌年6月の「住民税決定通知書」で税額控除額（寄付合計−2,000円）が反映されているか確認")

    c.showPage()
    c.save()
    return output_path


def build_tax_checklist_pdf(output_path: Path) -> Path:
    """年末調整＆確定申告 必要書類完全チェックリストA4シートPDFを生成する。"""
    font = _register_jp_font()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(output_path), pagesize=A4)
    _, height = A4

    _draw_tax_header(
        c,
        font,
        "年末調整＆確定申告 必要書類完全チェックリスト（A4）",
        "控除証明書の取りこぼしを防ぎ、戻ってくる税金を確実に取り戻すための保管チェック表",
    )

    sections = [
        (
            "1. 基本書類・認証準備（全員共通）",
            [
                "□ 給与所得の源泉徴収票（勤務先から12〜1月配布・副業や転職先分もすべて）",
                "□ マイナンバーカード（または通知カード＋本人確認書類）＆利用者証明用パスワード",
                "□ 還付金の振込先口座（本人名義の銀行・支店・口座番号）",
                "□ e-Tax（マイナポータル連携）または申告書作成コーナーの動作確認",
            ],
        ),
        (
            "2. 保険・年金・住宅ローン関連の控除証明書（10〜11月に郵送・電子交付）",
            [
                "□ 生命保険料控除証明書（一般・介護医療・個人年金）",
                "□ 地震保険料控除証明書（火災保険に付帯している場合も確認）",
                "□ 小規模企業共済等掛金控除証明書（iDeCo・企業型DCマッチング拠出）",
                "□ 社会保険料控除証明書（国民年金・国民健康保険を自分で支払った場合）",
                "□ 住宅借入金等特別控除証明書＆年末残高証明書（住宅ローン1年目は確定申告必須）",
            ],
        ),
        (
            "3. 確定申告で還付を狙う追加書類（該当者のみ）",
            [
                "□ 医療費通知・病院/薬局の領収書・通院交通費メモ（世帯合算10万円超など）",
                "□ ふるさと納税の寄附金受領証明書（またはXMLデータ・6自治体以上/申告時）",
                "□ 副業・フリマ等の売上＆経費集計表、支払調書、領収書一式",
                "□ 株式・投資信託の特定口座年間取引報告書（損益通算・配当控除を使う場合）",
            ],
        ),
    ]

    y = height - 38 * mm
    for sec_title, items in sections:
        c.setFillColor(colors.HexColor("#ecfdf5"))
        c.rect(16 * mm, y - 7 * mm, 178 * mm, 8.5 * mm, fill=1, stroke=0)
        c.setFillColor(colors.HexColor("#065f46"))
        c.setFont(font, 10)
        c.drawString(19 * mm, y - 4.8 * mm, sec_title)
        y -= 13 * mm

        c.setFillColor(colors.HexColor("#0f172a"))
        c.setFont(font, 9)
        for item in items:
            c.drawString(20 * mm, y, item)
            y -= 8.5 * mm
        y -= 5 * mm

    c.setFillColor(colors.HexColor("#f8fafc"))
    c.rect(16 * mm, 16 * mm, 178 * mm, 24 * mm, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont(font, 9)
    c.drawString(20 * mm, 33 * mm, "【提出・還付メモ】")
    c.drawString(20 * mm, 25 * mm, "申告書提出日：20____年____月____日　　還付予定額：____________円")
    c.drawString(20 * mm, 19 * mm, "※還付申告は対象年の翌年1月1日から5年間提出できます（通常の確定申告は2/16〜3/15）。")

    c.showPage()
    c.save()
    return output_path


def build_income_wall_tracker_pdf(output_path: Path) -> Path:
    """年収の壁（103・106・130万）月別シフト＆累計収入管理表A4シートPDFを生成する。"""
    font = _register_jp_font()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(output_path), pagesize=A4)
    _, height = A4

    _draw_tax_header(
        c,
        font,
        "年収の壁（103万・106万・130万）月別累計管理表（A4）",
        "1月〜12月の支給額と残枠を毎月見える化し、年末の「うっかり壁超え」を完全防止",
    )

    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont(font, 10)
    c.drawString(16 * mm, height - 35 * mm, "対象年：20____年　目標上限（壁）：________万円　月平均目安：________円　時給：________円")

    cols = [16, 34, 62, 92, 124, 158, 194]
    headers = ["月", "勤務時間(h)", "総支給額(円)", "交通費(円)", "年初からの累計", "壁までの残枠"]
    y_top = height - 44 * mm
    row_h = 13.5 * mm

    c.setFillColor(colors.HexColor("#ecfdf5"))
    c.rect(cols[0] * mm, y_top - row_h, (cols[-1] - cols[0]) * mm, row_h, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#064e3b"))
    c.setFont(font, 8.5)
    for idx, label in enumerate(headers):
        c.drawString((cols[idx] + 1.8) * mm, y_top - 8.5 * mm, label)

    c.setStrokeColor(colors.HexColor("#cbd5e1"))
    for month in range(1, 13):
        y = y_top - row_h * (month + 1)
        c.rect(cols[0] * mm, y, (cols[-1] - cols[0]) * mm, row_h, fill=0, stroke=1)
        for x in cols[1:-1]:
            c.line(x * mm, y, x * mm, y + row_h)
        c.setFillColor(colors.HexColor("#0f172a"))
        c.setFont(font, 9.5)
        c.drawString((cols[0] + 4) * mm, y + 4.5 * mm, f"{month}月")

    c.setFillColor(colors.HexColor("#f8fafc"))
    c.rect(16 * mm, 16 * mm, 178 * mm, 28 * mm, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont(font, 9)
    c.drawString(20 * mm, 37 * mm, "【注意点メモ】")
    c.drawString(20 * mm, 29 * mm, "・所得税の壁は「1月〜12月の支給日ベース」（12月分給与が翌年1月払いなら翌年カウント）")
    c.drawString(20 * mm, 22 * mm, "・社会保険（106万/130万）は交通費込み・見込み年収判定になる場合があるため勤務先規定も確認")

    c.showPage()
    c.save()
    return output_path


def build_all_tax_pdf_products(output_dir: Path) -> list[Path]:
    """第2弾：確定申告・副業・節税A4ワークシート5点セットを生成する。"""
    return [
        build_medical_deduction_pdf(output_dir / "medical_deduction_sheet_a4.pdf"),
        build_side_job_ledger_pdf(output_dir / "side_job_ledger_a4.pdf"),
        build_furusato_tracker_pdf(output_dir / "furusato_tracker_a4.pdf"),
        build_tax_checklist_pdf(output_dir / "tax_documents_checklist_a4.pdf"),
        build_income_wall_tracker_pdf(output_dir / "income_wall_tracker_a4.pdf"),
    ]


def build_booth_tax_release_pack(output_dir: Path) -> tuple[Path, Path]:
    """BOOTH第2弾（500円・確定申告＆節税パック）のZIPとコピペ出品原稿を生成する。"""
    import zipfile

    tax_pdf_dir = output_dir / "tax_pdfs"
    pdfs = build_all_tax_pdf_products(tax_pdf_dir)
    pack_dir = output_dir / "booth_pack_tax"
    pack_dir.mkdir(parents=True, exist_ok=True)

    readme_text = (
        "確定申告・副業・節税 完全整理A4ワークシート 5点セット（PDF）\n"
        "========================================================\n"
        "ご購入ありがとうございます。\n"
        "ご家庭のプリンターやコンビニプリント（A4サイズ）、iPad（GoodNotes等）でそのまま使えます。\n\n"
        "【収録ファイル（全5点・A4縦）】\n"
        "1. medical_deduction_sheet_a4.pdf : 医療費控除 領収書まとめ＆還付チェックシート\n"
        "2. side_job_ledger_a4.pdf         : 副業・フリーランス 売上＆経費仕分け台帳\n"
        "3. furusato_tracker_a4.pdf        : ふるさと納税 寄付履歴＆ワンストップ特例管理シート\n"
        "4. tax_documents_checklist_a4.pdf : 年末調整＆確定申告 必要書類完全チェックリスト\n"
        "5. income_wall_tracker_a4.pdf     : 年収の壁（103・106・130万）月別累計管理表\n\n"
        "【連動無料Webツール（全35種）】\n"
        "https://hoshiyomi365.github.io/micro-tool-factory/\n\n"
        "【利用規約】\n"
        "・個人利用の範囲で何度でも印刷・複製してご使用いただけます。\n"
        "・データの再配布・転売・自作発言はご遠慮ください。\n"
    )

    zip_path = pack_dir / "kakutei_shinkoku_a4_worksheets_5set.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for pdf in pdfs:
            zf.write(pdf, arcname=pdf.name)
        zf.writestr("README.txt", readme_text)

    listing_md = """# BOOTH 第2弾 出品用コピペ原稿（確定申告・副業・節税パック）

## 商品名（そのままコピー）
【印刷してすぐ使える】確定申告・医療費控除・副業経費・ふるさと納税・年収の壁 完全整理A4ワークシート5点セット（PDF）

## 推奨価格
500 円（税込）

## カテゴリ目安
電子書籍 / 実用・テンプレート / 素材データ

## タグ（コピー用）
確定申告, 医療費控除, 副業, ふるさと納税, 年末調整, 年収の壁, テンプレート, PDF, ワークシート, GoodNotes

## 商品説明文（そのままコピー）
年末調整から春の確定申告まで、「領収書がバラバラ」「ふるさと納税の残枠がわからない」「副業20万円ルールや年収の壁を超えないか不安」を一気に解消する**A4印刷用PDFワークシート5点セット**です。

e-Tax（確定申告書等作成コーナー）へ入力する前の下書き・整理シートとして、自宅プリンターやコンビニ印刷、iPad（GoodNotes等）ですぐに使えます。

### 収録内容（PDF 5点・すべてA4サイズ）
1. **医療費控除 領収書まとめ＆還付チェックシート**
   - 家族全員の病院・薬局・通院交通費と保険補てん額を1枚に集約。
2. **副業・フリーランス 売上＆経費仕分け台帳**
   - 毎月の売上・必要経費・所得を書き出し、20万円ルールの判定と確定申告漏れを防止。
3. **ふるさと納税 寄付履歴＆ワンストップ特例管理シート**
   - 控除上限残枠・5自治体カウント・申請書返送・翌年6月の住民税確認まで1枚管理。
4. **年末調整＆確定申告 必要書類完全チェックリスト**
   - 控除証明書・源泉徴収票・マイナンバー・還付口座の取りこぼしをゼロに。
5. **年収の壁（103万・106万・130万）月別累計管理表**
   - 1月〜12月の支給額・累計・残枠を毎月記録し、年末のうっかり壁超えを防止。

### 連動無料Webツール（登録不要・全35種）
医療費控除の還付金めやす、副業税額、ふるさと納税上限、年収の壁シフト計算などの無料ツールと組み合わせて使えます：
https://hoshiyomi365.github.io/micro-tool-factory/

### 注意事項
- デジタルデータ（ZIP形式・PDF5点＋README）のダウンロード販売です。紙の発送はありません。
- 本シートは整理用テンプレートであり、個別の税務判断は国税庁・税理士等の公式情報をご確認ください。
- 再配布・転売はご遠慮ください。
"""
    listing_path = pack_dir / "booth_tax_listing_copy.md"
    listing_path.write_text(listing_md, encoding="utf-8")
    return zip_path, listing_path


def build_booth_complete_bundle_pack(output_dir: Path) -> tuple[Path, Path]:
    """BOOTH第3弾（680円・全部入り10点セットバンドル）のZIPと出品原稿を生成する。"""
    import zipfile

    pdfs_basic = build_all_pdf_products(output_dir)
    pdfs_tax = build_all_tax_pdf_products(output_dir / "tax_pdfs")
    pack_dir = output_dir / "booth_pack_complete"
    pack_dir.mkdir(parents=True, exist_ok=True)

    readme_text = (
        "【全部入り10点セット】くらし・家計・確定申告・副業・習慣化 A4実用ワークシート完全版（PDF）\n"
        "====================================================================\n"
        "ご購入ありがとうございます。\n"
        "第1弾（くらし5点セット・300円）と第2弾（確定申告＆節税5点セット・500円）を\n"
        "すべて収録したお得な全部入りコンプリートパックです。\n\n"
        "【収録ファイル（全10点・A4縦）】\n"
        "--- くらし・家計・習慣（5点） ---\n"
        "1. subscription_audit_sheet_a4.pdf : サブスク棚卸し＆固定費見直しワークシート\n"
        "2. exam_reverse_schedule_a4.pdf    : 資格試験 逆算勉強スケジュール管理シート\n"
        "3. moving_checklist_a4.pdf         : 引っ越し手続き＆荷造り完全チェックリスト\n"
        "4. monthly_budget_sheet_a4.pdf     : 固定費・変動費・先取り貯蓄 月次家計シート\n"
        "5. habit_tracker_30days_a4.pdf     : 30日間 習慣化＆読書・運動トラッカー\n\n"
        "--- 確定申告・副業・節税（5点） ---\n"
        "6. medical_deduction_sheet_a4.pdf  : 医療費控除 領収書まとめ＆還付チェックシート\n"
        "7. side_job_ledger_a4.pdf          : 副業・フリーランス 売上＆経費仕分け台帳\n"
        "8. furusato_tracker_a4.pdf         : ふるさと納税 寄付履歴＆ワンストップ特例管理シート\n"
        "9. tax_documents_checklist_a4.pdf  : 年末調整＆確定申告 必要書類完全チェックリスト\n"
        "10. income_wall_tracker_a4.pdf     : 年収の壁（103・106・130万）月別累計管理表\n\n"
        "【連動無料Webツール（全35種）】\n"
        "https://hoshiyomi365.github.io/micro-tool-factory/\n\n"
        "【利用規約】\n"
        "・個人利用の範囲で何度でも印刷・複製してご使用いただけます。\n"
        "・データの再配布・転売・自作発言はご遠慮ください。\n"
    )

    zip_path = pack_dir / "complete_a4_worksheets_10set.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for pdf in pdfs_basic + pdfs_tax:
            zf.write(pdf, arcname=pdf.name)
        zf.writestr("README.txt", readme_text)

    listing_md = """# BOOTH 第3弾 出品用コピペ原稿（全部入り10点セット・680円）

## 商品名（そのままコピー）
【全部入り10点セット・120円お得】家計・固定費・確定申告・副業・習慣化 A4実用ワークシート完全版（PDF）

## 推奨価格
680 円（税込）※単体合計800円より120円お得

## カテゴリ目安
素材（その他）

## タグ（コピー用）
家計簿, 確定申告, テンプレート, PDF, ワークシート, 副業, ふるさと納税, 医療費控除, 習慣トラッカー, GoodNotes

## 商品説明文（そのままコピー）
当ショップで公開中の **第1弾「くらしの実用5点セット（300円）」** と **第2弾「確定申告＆節税5点セット（500円）」** をすべてまとめた、**全10点コンプリートパック（120円お得）** です。

1年を通じた「家計管理・固定費削減・確定申告・副業経費・ふるさと納税・資格勉強・習慣化・引っ越し」まで、A4印刷＆iPad（GoodNotes等）でこれ1つで完結します。

### 収録内容（全10点・A4サイズPDF）
【家計・暮らし・習慣（5点）】
1. サブスク棚卸し＆固定費見直しワークシート
2. 資格試験 逆算勉強スケジュール管理シート
3. 引っ越し手続き＆荷造り完全チェックリスト
4. 固定費・変動費・先取り貯蓄 月次家計シート
5. 30日間 習慣化＆読書・運動トラッカー

【確定申告・副業・節税（5点）】
6. 医療費控除 領収書まとめ＆還付チェックシート
7. 副業・フリーランス 売上＆経費仕分け台帳
8. ふるさと納税 寄付履歴＆ワンストップ特例管理シート
9. 年末調整＆確定申告 必要書類完全チェックリスト
10. 年収の壁（103万・106万・130万）月別累計管理表

### 連動無料Webツール（登録不要・全35種）
https://hoshiyomi365.github.io/micro-tool-factory/

### 注意事項
- デジタルデータ（ZIP形式・PDF10点＋README）のダウンロード販売です。
- 個人利用の範囲で何度でも印刷してご利用いただけます。再配布・転売はご遠慮ください。
"""
    listing_path = pack_dir / "booth_complete_listing_copy.md"
    listing_path.write_text(listing_md, encoding="utf-8")
    return zip_path, listing_path
