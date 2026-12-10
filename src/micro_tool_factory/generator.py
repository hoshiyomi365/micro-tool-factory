"""データ駆動の静的Webミニツールジェネレーター（SEO構造化データ・アフィリエイト枠対応）。"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

import yaml
from jinja2 import Template
from pydantic import BaseModel, Field

from micro_tool_factory.image_factory import build_site_ogp_image


class ToolInput(BaseModel):
    """ツールの入力フィールド定義。"""

    id: str
    label: str
    unit: str
    default: float
    min: float = 0.0
    step: float = 1.0


class FaqItem(BaseModel):
    """SEO向けFAQ項目。"""

    q: str
    a: str


class ToolSpec(BaseModel):
    """1つの実用ミニツールの完全仕様。"""

    slug: str
    title: str
    category: str
    description: str
    keywords: list[str]
    calculator_id: str
    inputs: list[ToolInput]
    recommendation_label: str
    recommendation_query: str
    faq: list[FaqItem] = Field(default_factory=list)


class SiteConfig(BaseModel):
    """サイト基本設定。"""

    name: str
    tagline: str
    base_url: str
    language: str = "ja"
    google_site_verification: str = ""


class AffiliateConfig(BaseModel):
    """アフィリエイト・広告ID設定（空欄時は安全な通常リンク表示）。"""

    rakuten_affiliate_id: str = ""
    amazon_associate_tag: str = ""
    adsense_client_id: str = ""


class DigitalStoreConfig(BaseModel):
    """柱2（BOOTH / Gumroad 等）のデジタル商品導線設定。"""

    booth_shop_url: str = ""
    featured_product_title: str = ""
    featured_product_price_jpy: int = 300
    tax_product_url: str = ""
    tax_product_title: str = "確定申告・医療費控除・副業経費・ふるさと納税・年収の壁 完全整理A4ワークシート5点セット（PDF）"
    tax_product_price_jpy: int = 500
    complete_product_url: str = ""
    complete_product_title: str = "【全部入り10点セット】家計・固定費・確定申告・副業・習慣化 A4実用ワークシート完全版（PDF）"
    complete_product_price_jpy: int = 680


class MonetizationConfig(BaseModel):
    """収益化設定全体。"""

    site: SiteConfig
    affiliate: AffiliateConfig
    digital_store: DigitalStoreConfig


class BuildResult(BaseModel):
    """サイトビルド結果サマリー。"""

    output_dir: str
    pages_generated: int
    built_at: datetime


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def load_tools(path: Path | None = None) -> list[ToolSpec]:
    """config/tools.yaml からツール定義一覧を読み込む。"""
    target = path or (_repo_root() / "config" / "tools.yaml")
    raw = yaml.safe_load(target.read_text(encoding="utf-8"))
    return [ToolSpec.model_validate(item) for item in raw["tools"]]


def load_monetization(path: Path | None = None) -> MonetizationConfig:
    """config/monetization.yaml を読み込み、環境変数が設定されていれば安全に上書きする。"""
    target = path or (_repo_root() / "config" / "monetization.yaml")
    raw = yaml.safe_load(target.read_text(encoding="utf-8"))
    cfg = MonetizationConfig.model_validate(raw)
    # GitHub Actions Variables/Secrets またはローカル環境変数からの注入に対応
    if os.getenv("GOOGLE_SITE_VERIFICATION"):
        cfg.site.google_site_verification = os.environ["GOOGLE_SITE_VERIFICATION"].strip()
    if os.getenv("RAKUTEN_AFFILIATE_ID"):
        cfg.affiliate.rakuten_affiliate_id = os.environ["RAKUTEN_AFFILIATE_ID"].strip()
    if os.getenv("AMAZON_ASSOCIATE_TAG"):
        cfg.affiliate.amazon_associate_tag = os.environ["AMAZON_ASSOCIATE_TAG"].strip()
    if os.getenv("ADSENSE_CLIENT_ID"):
        cfg.affiliate.adsense_client_id = os.environ["ADSENSE_CLIENT_ID"].strip()
    if os.getenv("BOOTH_SHOP_URL"):
        cfg.digital_store.booth_shop_url = os.environ["BOOTH_SHOP_URL"].strip()
    if os.getenv("BOOTH_TAX_PRODUCT_URL"):
        cfg.digital_store.tax_product_url = os.environ["BOOTH_TAX_PRODUCT_URL"].strip()
    if os.getenv("BOOTH_COMPLETE_PRODUCT_URL"):
        cfg.digital_store.complete_product_url = os.environ["BOOTH_COMPLETE_PRODUCT_URL"].strip()
    return cfg


def build_affiliate_links(query: str, aff: AffiliateConfig) -> dict[str, str]:
    """楽天・Amazonの検索URL（ID設定済みならアフィリエイト付き）を生成する。"""
    encoded = quote(query)
    rakuten_base = f"https://search.rakuten.co.jp/search/mall/{encoded}/"
    if aff.rakuten_affiliate_id.strip():
        rakuten_url = (
            f"https://hb.afl.rakuten.co.jp/hgc/{aff.rakuten_affiliate_id.strip()}/"
            f"?pc={quote(rakuten_base, safe='')}"
        )
    else:
        rakuten_url = rakuten_base

    amazon_url = f"https://www.amazon.co.jp/s?k={encoded}"
    if aff.amazon_associate_tag.strip():
        amazon_url += f"&tag={quote(aff.amazon_associate_tag.strip())}"

    return {"rakuten": rakuten_url, "amazon": amazon_url}


_COMMON_CSS = """
:root {
  --bg: #f8fafc;
  --surface: #ffffff;
  --text: #0f172a;
  --muted: #475569;
  --accent: #2563eb;
  --accent-soft: #eff6ff;
  --border: #e2e8f0;
  --radius: 12px;
}
* { box-sizing: border-box; }
body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, "Hiragino Sans", "Yu Gothic", sans-serif;
  background: var(--bg);
  color: var(--text);
  line-height: 1.65;
}
.container { max-width: 860px; margin: 0 auto; padding: 20px 16px 56px; }
header { margin-bottom: 24px; border-bottom: 1px solid var(--border); padding-bottom: 14px; }
header a { color: var(--text); text-decoration: none; font-weight: 700; font-size: 1.15rem; }
.tagline { color: var(--muted); font-size: 0.92rem; margin: 4px 0 0; }
.card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 20px;
  margin-bottom: 18px;
}
.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 14px; }
.tool-card { display: block; text-decoration: none; color: inherit; transition: border-color 0.15s; }
.tool-card:hover { border-color: var(--accent); }
.badge {
  display: inline-block;
  font-size: 0.75rem;
  padding: 2px 8px;
  border-radius: 999px;
  background: var(--accent-soft);
  color: var(--accent);
  font-weight: 600;
  margin-bottom: 8px;
}
.field { margin-bottom: 14px; }
.field label { display: block; font-weight: 600; font-size: 0.92rem; margin-bottom: 4px; }
.field-row { display: flex; align-items: center; gap: 8px; }
.field input {
  width: 100%;
  padding: 10px 12px;
  font-size: 1rem;
  border: 1px solid var(--border);
  border-radius: 8px;
}
.unit { color: var(--muted); font-size: 0.9rem; white-space: nowrap; }
.result-box {
  background: var(--accent-soft);
  border: 1px solid #bfdbfe;
  border-radius: var(--radius);
  padding: 16px;
  margin-top: 16px;
}
.result-main { font-size: 1.55rem; font-weight: 800; color: var(--accent); margin: 4px 0 10px; }
.result-sub { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 8px; font-size: 0.92rem; }
.cta-row { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 12px; }
.btn {
  display: inline-block;
  padding: 10px 14px;
  border-radius: 8px;
  text-decoration: none;
  font-weight: 600;
  font-size: 0.9rem;
  background: var(--accent);
  color: #fff;
}
.btn-outline { background: #fff; color: var(--accent); border: 1px solid var(--accent); }
.faq-item { border-top: 1px solid var(--border); padding-top: 12px; margin-top: 12px; }
.faq-q { font-weight: 700; margin: 0 0 4px; }
footer { color: var(--muted); font-size: 0.82rem; margin-top: 32px; text-align: center; }
"""

_CALCULATORS_JS = """
function fmtJPY(n) {
  return Math.round(n).toLocaleString('ja-JP') + ' 円';
}

function getVal(id) {
  const el = document.getElementById('in-' + id);
  return el ? parseFloat(el.value) || 0 : 0;
}

const CALCULATORS = {
  nisa_compound() {
    const m = getVal('monthly');
    const r = getVal('rate') / 100 / 12;
    const months = Math.max(1, Math.round(getVal('years') * 12));
    const principal = m * months;
    const total = r > 0 ? m * ((Math.pow(1 + r, months) - 1) / r) : principal;
    const gain = total - principal;
    return {
      mainLabel: '将来の想定資産額',
      mainValue: fmtJPY(total),
      subs: [
        ['積立元本合計', fmtJPY(principal)],
        ['非課税運用益', fmtJPY(gain)],
        ['元本倍率', (principal > 0 ? (total / principal).toFixed(2) : '0.00') + ' 倍']
      ]
    };
  },
  furusato_limit() {
    const income = getVal('income') * 10000;
    const spouse = getVal('spouse') >= 1 ? 1 : 0;
    const deps = Math.max(0, Math.round(getVal('dependents')));
    const deduction = 480000 + spouse * 380000 + deps * 380000 + income * 0.28;
    const taxable = Math.max(0, income - deduction);
    const limit = Math.max(0, Math.min(income * 0.025, taxable * 0.024 + 2000));
    return {
      mainLabel: 'ふるさと納税 控除上限めやす',
      mainValue: fmtJPY(limit),
      subs: [
        ['自己負担額', '2,000 円'],
        ['安全ライン（9割目安）', fmtJPY(limit * 0.9)],
        ['課税所得概算', fmtJPY(taxable)]
      ]
    };
  },
  mortgage_calc() {
    const p = getVal('principal') * 10000;
    const r = getVal('rate') / 100 / 12;
    const n = Math.max(1, Math.round(getVal('years') * 12));
    const monthly = r > 0 ? p * (r * Math.pow(1 + r, n)) / (Math.pow(1 + r, n) - 1) : p / n;
    const total = monthly * n;
    const interest = total - p;
    return {
      mainLabel: '毎月の返済額（元利均等）',
      mainValue: fmtJPY(monthly),
      subs: [
        ['総支払額', fmtJPY(total)],
        ['総支払利息', fmtJPY(interest)],
        ['年間返済額', fmtJPY(monthly * 12)]
      ]
    };
  },
  electricity_cost() {
    const kwhDay = (getVal('watts') / 1000) * getVal('hours');
    const unit = getVal('unit_price');
    const dayCost = kwhDay * unit;
    return {
      mainLabel: '1ヶ月の電気代（30日換算）',
      mainValue: fmtJPY(dayCost * 30),
      subs: [
        ['1日の電気代', fmtJPY(dayCost)],
        ['1年間の電気代', fmtJPY(dayCost * 365)],
        ['1日の消費電力量', kwhDay.toFixed(2) + ' kWh']
      ]
    };
  },
  subscription_audit() {
    const monthly = getVal('video') + getVal('cloud') + getVal('other');
    return {
      mainLabel: 'サブスク年間コスト合計',
      mainValue: fmtJPY(monthly * 12),
      subs: [
        ['月額合計', fmtJPY(monthly)],
        ['10年累計コスト', fmtJPY(monthly * 120)],
        ['2割見直し時の年間節約', fmtJPY(monthly * 12 * 0.2)]
      ]
    };
  },
  point_net_price() {
    const price = getVal('price');
    const ship = getVal('shipping');
    const rate = getVal('point_rate') / 100;
    const points = Math.floor(price * rate);
    const net = price + ship - points;
    return {
      mainLabel: 'ポイント考慮後の実質価格',
      mainValue: fmtJPY(net),
      subs: [
        ['支払総額（送料込）', fmtJPY(price + ship)],
        ['獲得見込ポイント', points.toLocaleString('ja-JP') + ' pt'],
        ['実質割引率', (price + ship > 0 ? ((points / (price + ship)) * 100).toFixed(1) : '0.0') + ' %']
      ]
    };
  },
  exam_study_pace() {
    const totalWork = getVal('total_units') * Math.max(1, getVal('rounds'));
    const days = Math.max(1, getVal('days_left'));
    const activeDays = Math.max(1, Math.floor(days * 0.85));
    const perDay = Math.ceil(totalWork / activeDays);
    return {
      mainLabel: '1日あたりの必要ノルマ',
      mainValue: perDay.toLocaleString('ja-JP') + ' ページ/問',
      subs: [
        ['総学習量（周回込）', Math.round(totalWork).toLocaleString('ja-JP')],
        ['実稼働日数（予備日15%確保）', activeDays + ' 日'],
        ['1週間ノルマ', (perDay * 7).toLocaleString('ja-JP') + ' ページ/問']
      ]
    };
  },
  hourly_overtime() {
    const hourly = getVal('base_hours') > 0 ? getVal('monthly_salary') / getVal('base_hours') : 0;
    const otRate = hourly * 1.25;
    const otPay = otRate * getVal('overtime_hours');
    return {
      mainLabel: '月の残業代めやす（1.25倍）',
      mainValue: fmtJPY(otPay),
      subs: [
        ['基礎時給', fmtJPY(hourly)],
        ['残業1時間あたり', fmtJPY(otRate)],
        ['残業込の月収目安', fmtJPY(getVal('monthly_salary') + otPay)]
      ]
    };
  },
  bill_splitter() {
    const total = getVal('total');
    const h = Math.max(0, Math.round(getVal('high_count')));
    const m = Math.max(0, Math.round(getVal('mid_count')));
    const weight = h * 1.3 + m * 1.0;
    if (weight <= 0) {
      return { mainLabel: '1人あたり', mainValue: '人数を入力してください', subs: [] };
    }
    const base = total / weight;
    const midPay = Math.ceil(base / 100) * 100;
    const highPay = Math.ceil((base * 1.3) / 100) * 100;
    const collected = highPay * h + midPay * m;
    return {
      mainLabel: '通常メンバー 1人あたり',
      mainValue: fmtJPY(midPay),
      subs: [
        ['多めメンバー（1.3倍）', h > 0 ? fmtJPY(highPay) : '該当なし'],
        ['集金合計', fmtJPY(collected)],
        ['端数余り（お釣り）', fmtJPY(collected - total)]
      ]
    };
  },
  moving_boxes() {
    const people = Math.max(1, Math.round(getVal('people')));
    const level = Math.min(3, Math.max(1, Math.round(getVal('volume_level'))));
    const books = Math.max(0, Math.round(getVal('books_boxes')));
    const boxes = people * (8 + level * 4) + books;
    const truck = boxes <= 20 ? '軽トラック / 1.5t' : boxes <= 40 ? '2t ショート' : boxes <= 60 ? '2t ロング' : '3t〜4t トラック';
    return {
      mainLabel: '必要な段ボール目安',
      mainValue: boxes + ' 箱',
      subs: [
        ['余裕込み推奨枚数', (boxes + 5) + ' 箱'],
        ['トラックサイズ目安', truck],
        ['うち本・食器用Sサイズ目安', Math.max(books, Math.ceil(boxes * 0.3)) + ' 箱']
      ]
    };
  },
  ideco_tax_save() {
    const annual = getVal('monthly') * 12;
    const saveYear = annual * (getVal('tax_rate') / 100);
    const years = Math.max(1, Math.round(getVal('years')));
    return {
      mainLabel: '年間の所得税・住民税 節税めやす',
      mainValue: fmtJPY(saveYear),
      subs: [
        ['年間掛金合計', fmtJPY(annual)],
        [years + '年間の累計節税額', fmtJPY(saveYear * years)],
        ['実質的な年間負担額', fmtJPY(annual - saveYear)]
      ]
    };
  },
  emergency_fund() {
    const target = getVal('monthly_expense') * getVal('target_months') * 10000;
    const current = getVal('current_save') * 10000;
    const gap = Math.max(0, target - current);
    const mSave = getVal('monthly_save') * 10000;
    const months = gap === 0 ? 0 : (mSave > 0 ? Math.ceil(gap / mSave) : 999);
    return {
      mainLabel: '生活防衛資金の目標額',
      mainValue: fmtJPY(target),
      subs: [
        ['あと必要な金額', fmtJPY(gap)],
        ['達成までの目安期間', months === 0 ? '達成済み' : (months >= 999 ? '積立額を入力' : months + ' ヶ月（約' + (months / 12).toFixed(1) + '年）')],
        ['現在の達成率', (target > 0 ? Math.min(100, (current / target) * 100).toFixed(1) : '0.0') + ' %']
      ]
    };
  },
  car_cost_calc() {
    const parkingYear = getVal('parking_month') * 12;
    const fixed = getVal('annual_fixed');
    const km = Math.max(1, getVal('annual_km'));
    const fuelYear = km * getVal('fuel_per_km');
    const totalYear = parkingYear + fixed + fuelYear;
    return {
      mainLabel: '車の年間維持費合計',
      mainValue: fmtJPY(totalYear),
      subs: [
        ['1ヶ月あたりの維持費', fmtJPY(totalYear / 12)],
        ['1kmあたりの実質コスト', Math.round(totalYear / km).toLocaleString('ja-JP') + ' 円/km'],
        ['うち年間燃料代', fmtJPY(fuelYear)]
      ]
    };
  },
  bonus_take_home() {
    const gross = getVal('gross') * 10000;
    const social = gross * (getVal('social_rate') / 100);
    const tax = (gross - social) * (getVal('tax_rate') / 100);
    const net = Math.max(0, gross - social - tax);
    return {
      mainLabel: 'ボーナス手取りめやす',
      mainValue: fmtJPY(net),
      subs: [
        ['社会保険料（概算）', fmtJPY(social)],
        ['源泉所得税（概算）', fmtJPY(tax)],
        ['手取り率', (gross > 0 ? ((net / gross) * 100).toFixed(1) : '0.0') + ' %']
      ]
    };
  },
  water_heater_cost() {
    const litersDay = getVal('minutes') * getVal('flow_rate') * Math.max(1, getVal('people'));
    // 水道代 約0.25円/L + 都市ガス給湯（水温+25℃想定）約0.55円/L = 約0.80円/L
    const dayCost = litersDay * 0.80;
    return {
      mainLabel: '1ヶ月のシャワー水道・ガス代（30日）',
      mainValue: fmtJPY(dayCost * 30),
      subs: [
        ['1日の使用水量', Math.round(litersDay).toLocaleString('ja-JP') + ' L'],
        ['1日の水道＋ガス代', fmtJPY(dayCost)],
        ['1年間の水道＋ガス代', fmtJPY(dayCost * 365)]
      ]
    };
  },
  ev_vs_gas() {
    const dist = getVal('distance');
    const mpg = Math.max(0.1, getVal('mpg'));
    const liters = dist / mpg;
    const cost = liters * getVal('gas_price');
    return {
      mainLabel: 'ガソリン代合計',
      mainValue: fmtJPY(cost),
      subs: [
        ['必要給油量', liters.toFixed(1) + ' L'],
        ['1kmあたりの燃料代', (dist > 0 ? (cost / dist).toFixed(1) : '0.0') + ' 円/km'],
        ['往復（2倍距離）の燃料代', fmtJPY(cost * 2)]
      ]
    };
  },
  unit_price_compare() {
    const unitA = getVal('qty_a') > 0 ? (getVal('price_a') / getVal('qty_a')) * 100 : 0;
    const unitB = getVal('qty_b') > 0 ? (getVal('price_b') / getVal('qty_b')) * 100 : 0;
    const winner = unitA === unitB ? 'どちらも同じ単価' : (unitA < unitB ? '商品Aのほうがお得' : '商品Bのほうがお得');
    const diffPct = Math.max(unitA, unitB) > 0 ? (Math.abs(unitA - unitB) / Math.max(unitA, unitB) * 100).toFixed(1) : '0.0';
    return {
      mainLabel: 'お得判定結果',
      mainValue: winner,
      subs: [
        ['商品A（100単位あたり）', unitA.toFixed(1) + ' 円'],
        ['商品B（100単位あたり）', unitB.toFixed(1) + ' 円'],
        ['単価の差', '約 ' + diffPct + ' % 安い']
      ]
    };
  },
  rice_water_calc() {
    const gou = getVal('gou');
    const rawG = gou * 150;
    const waterMl = gou * 200 * getVal('water_ratio');
    const cookedG = gou * 330;
    return {
      mainLabel: '必要な水の量（目安）',
      mainValue: Math.round(waterMl).toLocaleString('ja-JP') + ' ml',
      subs: [
        ['生米の重さ', Math.round(rawG).toLocaleString('ja-JP') + ' g'],
        ['炊き上がり重量', Math.round(cookedG).toLocaleString('ja-JP') + ' g'],
        ['お茶碗（150g）換算', (cookedG / 150).toFixed(1) + ' 杯分']
      ]
    };
  },
  coffee_ratio_calc() {
    const totalMl = getVal('cups') * getVal('ml_per_cup');
    const ratio = Math.max(1, getVal('ratio'));
    const beansG = totalMl / ratio;
    return {
      mainLabel: '必要なコーヒー豆の量',
      mainValue: beansG.toFixed(1) + ' g',
      subs: [
        ['注ぐお湯の総量', Math.round(totalMl) + ' ml'],
        ['最初の蒸らし湯量（30秒）', Math.round(beansG * 2) + ' ml'],
        ['メジャースプーン（10g）目安', (beansG / 10).toFixed(1) + ' 杯']
      ]
    };
  },
  freelance_hourly() {
    const target = getVal('target_income') * 10000;
    const billableHoursYear = getVal('hours_per_week') * 46 * (getVal('billable_rate') / 100);
    const reqHourly = billableHoursYear > 0 ? target / billableHoursYear : 0;
    return {
      mainLabel: '設定すべき最低時給単価',
      mainValue: fmtJPY(reqHourly) + ' / 時',
      subs: [
        ['年間請求可能時間（46週）', Math.round(billableHoursYear).toLocaleString('ja-JP') + ' 時間'],
        ['1日（8h換算）の基準単価', fmtJPY(reqHourly * 8)],
        ['月間目標売上（12分割）', fmtJPY(target / 12)]
      ]
    };
  },
  reading_time_calc() {
    const pages = getVal('pages');
    const pagesDay = Math.max(0.1, getVal('mins_per_day') * getVal('pages_per_min'));
    const days = Math.ceil(pages / pagesDay);
    const booksYear = days > 0 ? (365 / days).toFixed(1) : '0.0';
    return {
      mainLabel: '1冊を読み終える目安日数',
      mainValue: days + ' 日',
      subs: [
        ['1日に読めるページ数', Math.round(pagesDay) + ' ページ'],
        ['このペースの年間読破数', '約 ' + booksYear + ' 冊/年'],
        ['合計所要時間', (pages / Math.max(0.1, getVal('pages_per_min')) / 60).toFixed(1) + ' 時間']
      ]
    };
  },
  meeting_cost_calc() {
    const people = Math.max(1, Math.round(getVal('attendees')));
    const hours = getVal('minutes') / 60;
    const oneCost = people * hours * getVal('hourly_cost');
    return {
      mainLabel: '1回の会議コスト',
      mainValue: fmtJPY(oneCost),
      subs: [
        ['延べ消費人時', (people * hours).toFixed(1) + ' 人時'],
        ['週1定例時の年間コスト（50回）', fmtJPY(oneCost * 50)],
        ['15分短縮したときの年間節約', fmtJPY(oneCost * 50 * (15 / Math.max(15, getVal('minutes'))))]
      ]
    };
  },
  bmi_ideal_weight() {
    const h = getVal('height_cm') / 100;
    const w = getVal('weight_kg');
    const bmi = h > 0 ? w / (h * h) : 0;
    const stdW = 22 * h * h;
    const beautyW = 20 * h * h;
    const judge = bmi < 18.5 ? '低体重' : bmi < 25 ? '普通体重' : bmi < 30 ? '肥満(1度)' : '肥満(2度以上)';
    return {
      mainLabel: '現在のBMI（判定: ' + judge + '）',
      mainValue: bmi.toFixed(1),
      subs: [
        ['標準体重（BMI 22）', stdW.toFixed(1) + ' kg'],
        ['美容体重（BMI 20）', beautyW.toFixed(1) + ' kg'],
        ['標準体重との差', (w - stdW >= 0 ? '+' : '') + (w - stdW).toFixed(1) + ' kg']
      ]
    };
  },
  bmr_tdee_calc() {
    const bmr = 10 * getVal('weight_kg') + 6.25 * getVal('height_cm') - 5 * getVal('age') - 78;
    const tdee = bmr * getVal('activity');
    return {
      mainLabel: '1日の総消費カロリー（TDEE）',
      mainValue: Math.round(tdee).toLocaleString('ja-JP') + ' kcal',
      subs: [
        ['基礎代謝（BMR目安）', Math.round(bmr).toLocaleString('ja-JP') + ' kcal'],
        ['緩やかな減量目安（-300kcal）', Math.round(tdee - 300).toLocaleString('ja-JP') + ' kcal'],
        ['しっかり減量目安（-500kcal）', Math.round(tdee - 500).toLocaleString('ja-JP') + ' kcal']
      ]
    };
  },
  protein_intake_calc() {
    const g = getVal('weight_kg') * getVal('factor');
    return {
      mainLabel: '1日の必要たんぱく質目安',
      mainValue: Math.round(g) + ' g / 日',
      subs: [
        ['1食あたり目安（3食分割）', Math.round(g / 3) + ' g'],
        ['鶏むね肉（100g=22g）換算', Math.round((g / 22) * 100) + ' g'],
        ['プロテイン（1杯20g）換算', (g / 20).toFixed(1) + ' 杯分']
      ]
    };
  },
  salary_take_home() {
    const gross = getVal('annual_income') * 10000;
    const bonusMonths = Math.max(0, getVal('bonus_months'));
    const care = getVal('age_40_plus') >= 1 ? 0.008 : 0;
    const socialRate = Math.min(0.165, 0.146 + care);
    const social = gross * socialRate;
    const empDed = Math.min(1950000, Math.max(550000, gross * 0.2 + 440000));
    const taxable = Math.max(0, gross - social - empDed - 480000);
    const incRate = taxable <= 1950000 ? 0.05 : taxable <= 3300000 ? 0.10 : taxable <= 6950000 ? 0.20 : 0.23;
    const incTax = taxable * incRate * 1.021;
    const resTax = taxable * 0.10;
    const net = Math.max(0, gross - social - incTax - resTax);
    const divMonths = 12 + bonusMonths;
    const netMonthly = divMonths > 0 ? net / divMonths : net / 12;
    return {
      mainLabel: '手取り年収めやす',
      mainValue: fmtJPY(net),
      subs: [
        ['手取り月収目安（賞与別）', fmtJPY(netMonthly)],
        ['社会保険料＋税金（年間）', fmtJPY(social + incTax + resTax)],
        ['手取り率', (gross > 0 ? ((net / gross) * 100).toFixed(1) : '0.0') + ' %']
      ]
    };
  },
  medical_deduction() {
    const paid = getVal('medical_paid');
    const ins = getVal('insurance_received');
    const taxable = getVal('taxable_income') * 10000;
    const netMedical = Math.max(0, paid - ins);
    const threshold = Math.min(100000, taxable * 0.05);
    const ded = Math.min(2000000, Math.max(0, netMedical - threshold));
    const incRate = taxable <= 1950000 ? 0.05 : taxable <= 3300000 ? 0.10 : taxable <= 6950000 ? 0.20 : 0.23;
    const incomeRefund = ded * incRate * 1.021;
    const residentSave = ded * 0.10;
    return {
      mainLabel: '所得税還付＋住民税軽減の合計めやす',
      mainValue: fmtJPY(incomeRefund + residentSave),
      subs: [
        ['医療費控除の対象額', fmtJPY(ded)],
        ['所得税の還付目安', fmtJPY(incomeRefund)],
        ['翌年度の住民税軽減目安', fmtJPY(residentSave)]
      ]
    };
  },
  part_time_wall() {
    const wage = Math.max(1, getVal('hourly_wage'));
    const wall = getVal('target_wall') * 10000;
    const weeks = Math.max(1, getVal('weeks_per_month'));
    const maxMonthly = wall / 12;
    const hoursMonth = maxMonthly / wage;
    const hoursWeek = hoursMonth / weeks;
    return {
      mainLabel: '壁を超えない1ヶ月の労働時間上限',
      mainValue: hoursMonth.toFixed(1) + ' 時間 / 月',
      subs: [
        ['1週間あたりの上限目安', hoursWeek.toFixed(1) + ' 時間 / 週'],
        ['毎月の収入上限目安', fmtJPY(maxMonthly)],
        ['年間上限時間（12ヶ月）', Math.floor(wall / wage).toLocaleString('ja-JP') + ' 時間']
      ]
    };
  },
  retirement_tax() {
    const pay = getVal('retirement_pay') * 10000;
    const years = Math.max(1, Math.round(getVal('service_years')));
    const ded = years <= 20 ? Math.max(800000, years * 400000) : 8000000 + (years - 20) * 700000;
    const taxable = Math.max(0, (pay - ded) * 0.5);
    const incRate = taxable <= 1950000 ? 0.05 : taxable <= 3300000 ? 0.10 : taxable <= 6950000 ? 0.20 : 0.23;
    const incTax = taxable * incRate * 1.021;
    const resTax = taxable * 0.10;
    const net = Math.max(0, pay - incTax - resTax);
    return {
      mainLabel: '退職金の手取りめやす',
      mainValue: fmtJPY(net),
      subs: [
        ['退職所得控除（非課税枠）', fmtJPY(ded)],
        ['課税退職所得（1/2後）', fmtJPY(taxable)],
        ['所得税＋住民税 合計', fmtJPY(incTax + resTax)]
      ]
    };
  },
  unemployment_benefit() {
    const monthly = getVal('monthly_salary') * 10000;
    const days = Math.max(1, Math.round(getVal('benefit_days')));
    const dailyWage = (monthly * 6) / 180;
    const rate = dailyWage < 5110 ? 0.80 : dailyWage < 12580 ? 0.65 : 0.50;
    const dailyBenefit = Math.min(8635, Math.max(2295, dailyWage * rate));
    const total = dailyBenefit * days;
    return {
      mainLabel: '失業保険 受給総額めやす（非課税）',
      mainValue: fmtJPY(total),
      subs: [
        ['基本手当日額めやす', fmtJPY(dailyBenefit)],
        ['28日（約1ヶ月）あたりの受給額', fmtJPY(dailyBenefit * 28)],
        ['所定給付日数', days + ' 日分']
      ]
    };
  },
  education_fund() {
    const age = Math.min(17, Math.max(0, Math.round(getVal('child_age'))));
    const target = getVal('target_fund') * 10000;
    const current = getVal('current_save') * 10000;
    const remYears = Math.max(1, 18 - age);
    const remMonths = remYears * 12;
    const gap = Math.max(0, target - current);
    const monthlyReq = gap / remMonths;
    const childAllowanceMonth = age < 3 ? 15000 : 10000;
    const netOutOfPocket = Math.max(0, monthlyReq - childAllowanceMonth);
    return {
      mainLabel: '18歳までに必要な毎月積立額',
      mainValue: fmtJPY(monthlyReq) + ' / 月',
      subs: [
        ['残り積立期間', remYears + ' 年（' + remMonths + ' ヶ月）'],
        ['あと必要な総額', fmtJPY(gap)],
        ['児童手当充当後の実質手出し', fmtJPY(netOutOfPocket) + ' / 月']
      ]
    };
  },
  side_job_tax() {
    const rev = getVal('revenue');
    const exp = getVal('expenses');
    const rate = getVal('marginal_tax_rate') / 100;
    const profit = Math.max(0, rev - exp);
    const needFile = profit > 200000 ? '確定申告が必要（20万円超）' : '所得税の確定申告は原則不要（住民税は要申告）';
    const incTax = profit * rate * 1.021;
    const resTax = profit * 0.10;
    return {
      mainLabel: '副業所得（売上−経費）',
      mainValue: fmtJPY(profit),
      subs: [
        ['申告の目安判定', needFile],
        ['追加の所得税＋住民税めやす', fmtJPY(incTax + resTax)],
        ['税引き後の副業手残り', fmtJPY(Math.max(0, profit - incTax - resTax))]
      ]
    };
  },
  net_profit_margin() {
    const sell = getVal('sell_price');
    const cost = getVal('cost_price');
    const feeRate = getVal('fee_rate') / 100;
    const ship = getVal('shipping');
    const fee = Math.floor(sell * feeRate);
    const profit = sell - cost - fee - ship;
    const margin = sell > 0 ? (profit / sell) * 100 : 0;
    const breakEven = feeRate < 1 ? Math.ceil((cost + ship) / (1 - feeRate)) : 0;
    return {
      mainLabel: '1品あたりの純利益（手残り）',
      mainValue: fmtJPY(profit),
      subs: [
        ['利益率', margin.toFixed(1) + ' %'],
        ['販売手数料', fmtJPY(fee)],
        ['赤字にならない最低販売価格', fmtJPY(breakEven)]
      ]
    };
  },
  rent_ratio() {
    const takeHome = getVal('take_home') * 10000;
    const rent = getVal('target_rent') * 10000;
    const mult = getVal('initial_months');
    const ratio = takeHome > 0 ? (rent / takeHome) * 100 : 0;
    const judge = ratio <= 25 ? 'ゆとりあり（貯蓄しやすい）' : ratio <= 30 ? '標準ライン' : 'やや高め（固定費注意）';
    return {
      mainLabel: '検討家賃の手取り比率（' + judge + '）',
      mainValue: ratio.toFixed(1) + ' %',
      subs: [
        ['理想の安全家賃（手取り25%）', fmtJPY(takeHome * 0.25)],
        ['上限めやす家賃（手取り30%）', fmtJPY(takeHome * 0.30)],
        ['引っ越し初期費用めやす', fmtJPY(rent * mult)]
      ]
    };
  },
  sleep_cycle_calc() {
    const wakeTotal = ((Math.round(getVal('wake_hour')) % 24) + 24) % 24 * 60 + ((Math.round(getVal('wake_min')) % 60) + 60) % 60;
    const fall = Math.max(0, Math.round(getVal('fall_asleep_min')));
    function fmtTime(mins) {
      const m = ((mins % 1440) + 1440) % 1440;
      return String(Math.floor(m / 60)).padStart(2, '0') + ':' + String(m % 60).padStart(2, '0');
    }
    const bed5 = fmtTime(wakeTotal - 450 - fall);
    const bed4 = fmtTime(wakeTotal - 360 - fall);
    const bed6 = fmtTime(wakeTotal - 540 - fall);
    return {
      mainLabel: 'おすすめの就寝時刻（7.5時間・5サイクル）',
      mainValue: bed5,
      subs: [
        ['短めスッキリ（6時間・4サイクル）', bed4],
        ['たっぷり休息（9時間・6サイクル）', bed6],
        ['入眠時間込みの布団入り目安', '起床 ' + fmtTime(wakeTotal) + ' に向けて ' + bed5]
      ]
    };
  }
};

let LAST_RESULT = { title: '', label: '', value: '' };

function runCalc(calcId) {
  const fn = CALCULATORS[calcId];
  if (!fn) return;
  const out = fn();
  LAST_RESULT = { title: document.title.split(' | ')[0], label: out.mainLabel, value: out.mainValue };
  document.getElementById('res-label').textContent = out.mainLabel;
  document.getElementById('res-value').textContent = out.mainValue;
  const subEl = document.getElementById('res-subs');
  subEl.innerHTML = out.subs
    .map(([k, v]) => `<div><span style="color:#475569">${k}:</span> <strong>${v}</strong></div>`)
    .join('');
}

function shareResultX() {
  const text = `${LAST_RESULT.title}で試算しました！\n${LAST_RESULT.label}：${LAST_RESULT.value}\n\n登録不要・無料の計算ツールはこちら👇`;
  const url = 'https://twitter.com/intent/tweet?text=' + encodeURIComponent(text) + '&url=' + encodeURIComponent(window.location.href);
  window.open(url, '_blank', 'noopener,noreferrer');
}

function copyResultText(btn) {
  const text = `${LAST_RESULT.title}｜${LAST_RESULT.label}：${LAST_RESULT.value} (${window.location.href})`;
  if (navigator.clipboard) {
    navigator.clipboard.writeText(text).then(() => {
      const orig = btn.textContent;
      btn.textContent = 'コピーしました！';
      setTimeout(() => { btn.textContent = orig; }, 1800);
    });
  }
}
"""

_INDEX_TMPL = Template(
    """<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{{ site.name }} | 無料・登録不要の実用計算ツール</title>
  <meta name="description" content="{{ site.tagline }}" />
  <link rel="canonical" href="{{ base_url }}/" />
  {% if site.google_site_verification %}<meta name="google-site-verification" content="{{ site.google_site_verification }}" />{% endif %}
  <meta property="og:title" content="{{ site.name }}" />
  <meta property="og:description" content="{{ site.tagline }}" />
  <meta property="og:type" content="website" />
  <meta property="og:image" content="{{ base_url }}/assets/ogp.png" />
  <meta name="twitter:card" content="summary_large_image" />
  {% if affiliate.adsense_client_id %}<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={{ affiliate.adsense_client_id }}" crossorigin="anonymous"></script>{% endif %}
  <style>{{ css }}</style>
</head>
<body>
  <div class="container">
    <header>
      <a href="./index.html">{{ site.name }}</a>
      <p class="tagline">{{ site.tagline }}（全{{ tools | length }}ツール収録）</p>
    </header>

    <div class="card" style="padding:14px 16px;">
      <input id="tool-search" type="search" placeholder="キーワードで絞り込み（例：年収、医療費控除、ふるさと納税、NISA、電気代…）" oninput="filterTools()" style="width:100%;padding:10px 12px;border:1px solid #cbd5e1;border-radius:8px;font-size:0.95rem;" />
      <div class="cta-row" style="margin-top:10px;">
        <button type="button" class="btn" onclick="setCat('')">すべて ({{ tools | length }})</button>
        {% for cat in categories %}
        <button type="button" class="btn btn-outline" onclick="setCat('{{ cat }}')">{{ cat }}</button>
        {% endfor %}
      </div>
    </div>

    <section class="card" style="border-color:#bfdbfe;background:#f8fbff;padding:16px 18px;">
      <span class="badge" style="background:#2563eb;color:#fff;">いまよく使われている注目ツール</span>
      <div class="cta-row" style="margin-top:6px;">
        {% for feat in featured_tools %}
        <a class="btn btn-outline" style="font-size:0.84rem;padding:7px 11px;" href="./tools/{{ feat.slug }}.html">{{ feat.title }}</a>
        {% endfor %}
      </div>
    </section>

    <section class="grid" id="tool-grid">
      {% for t in tools %}
      <a class="card tool-card" data-cat="{{ t.category }}" data-text="{{ t.title }} {{ t.description }} {{ t.keywords | join(' ') }}" href="./tools/{{ t.slug }}.html">
        <span class="badge">{{ t.category }}</span>
        <h2 style="font-size:1.05rem;margin:0 0 6px;">{{ t.title }}</h2>
        <p style="font-size:0.88rem;color:#475569;margin:0;">{{ t.description }}</p>
      </a>
      {% endfor %}
    </section>
    <script>
      let activeCat = '';
      function setCat(c) { activeCat = c; filterTools(); }
      function filterTools() {
        const q = (document.getElementById('tool-search').value || '').toLowerCase().trim();
        document.querySelectorAll('#tool-grid .tool-card').forEach(el => {
          const catOk = !activeCat || el.dataset.cat === activeCat;
          const textOk = !q || el.dataset.text.toLowerCase().includes(q);
          el.style.display = (catOk && textOk) ? 'block' : 'none';
        });
      }
    </script>

    <section class="card" style="margin-top:20px;">
      <h2 style="font-size:1.05rem;margin:0 0 6px;">印刷して使えるA4ワークシート（PDFテンプレート）</h2>
      <p style="font-size:0.9rem;color:#475569;margin:0;">{{ store.featured_product_title }}（{{ store.featured_product_price_jpy }}円）</p>
      {% if store.booth_shop_url %}
      <div class="cta-row">
        {% if store.complete_product_url %}
        <a class="btn" href="{{ store.complete_product_url }}" target="_blank" rel="noopener noreferrer">★全部入り10点セット（{{ store.complete_product_price_jpy }}円・120円お得）</a>
        {% endif %}
        <a class="btn btn-outline" href="{{ store.booth_shop_url }}" target="_blank" rel="noopener noreferrer">第1弾：くらし5点セット（{{ store.featured_product_price_jpy }}円）</a>
        {% if store.tax_product_url %}
        <a class="btn btn-outline" href="{{ store.tax_product_url }}" target="_blank" rel="noopener noreferrer">第2弾：確定申告5点セット（{{ store.tax_product_price_jpy }}円）</a>
        {% endif %}
      </div>
      {% else %}
      <p style="font-size:0.85rem;color:#64748b;margin:8px 0 0;">※BOOTH公開URLを config/monetization.yaml に設定すると購入ボタンが表示されます。</p>
      {% endif %}
    </section>

    <footer>
      <p>&copy; {{ year }} {{ site.name }} | 本サイトの計算結果は一般的な目安です。 | <a href="./privacy.html" style="color:#475569;">プライバシーポリシー・免責・PR表記</a></p>
    </footer>
  </div>
</body>
</html>
"""
)

_TOOL_TMPL = Template(
    """<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{{ tool.title }} | {{ site.name }}</title>
  <meta name="description" content="{{ tool.description }}" />
  <meta name="keywords" content="{{ tool.keywords | join(', ') }}" />
  <link rel="canonical" href="{{ base_url }}/tools/{{ tool.slug }}.html" />
  <meta property="og:title" content="{{ tool.title }} | {{ site.name }}" />
  <meta property="og:description" content="{{ tool.description }}" />
  <meta property="og:type" content="article" />
  <meta property="og:image" content="{{ base_url }}/assets/ogp.png" />
  <meta name="twitter:card" content="summary_large_image" />
  {% if affiliate.adsense_client_id %}<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client={{ affiliate.adsense_client_id }}" crossorigin="anonymous"></script>{% endif %}
  <script type="application/ld+json">{{ json_ld }}</script>
  {% if faq_json_ld %}<script type="application/ld+json">{{ faq_json_ld }}</script>{% endif %}
  <style>{{ css }}</style>
</head>
<body>
  <div class="container">
    <header>
      <a href="../index.html">&larr; {{ site.name }}</a>
      <p class="tagline">{{ tool.category }} / 無料・登録不要</p>
    </header>

    <main class="card">
      <span class="badge">{{ tool.category }}</span>
      <h1 style="font-size:1.35rem;margin:0 0 8px;">{{ tool.title }}</h1>
      <p style="color:#475569;margin:0 0 18px;">{{ tool.description }}</p>

      {% for inp in tool.inputs %}
      <div class="field">
        <label for="in-{{ inp.id }}">{{ inp.label }}</label>
        <div class="field-row">
          <input id="in-{{ inp.id }}" type="number" value="{{ inp.default }}" min="{{ inp.min }}" step="{{ inp.step }}" oninput="runCalc('{{ tool.calculator_id }}')" />
          <span class="unit">{{ inp.unit }}</span>
        </div>
      </div>
      {% endfor %}

      <div class="result-box" aria-live="polite">
        <div id="res-label" style="font-size:0.9rem;font-weight:600;">計算結果</div>
        <div id="res-value" class="result-main">-</div>
        <div id="res-subs" class="result-sub"></div>
        <div class="cta-row" style="margin-top:14px;">
          <button type="button" class="btn btn-outline" style="cursor:pointer;font-size:0.82rem;padding:7px 12px;" onclick="shareResultX()">Xで結果をシェア</button>
          <button type="button" class="btn btn-outline" style="cursor:pointer;font-size:0.82rem;padding:7px 12px;" onclick="copyResultText(this)">結果をコピー</button>
          <button type="button" class="btn btn-outline" style="cursor:pointer;font-size:0.82rem;padding:7px 12px;" onclick="window.print()">印刷 / PDF保存</button>
        </div>
      </div>
    </main>

    {% if cta_url %}
    <section class="card" style="border:2px solid #2563eb;background:#f8fbff;">
      <span class="badge" style="background:#2563eb;color:#fff;">次のステップ｜A4印刷・GoodNotes対応</span>
      <h2 style="font-size:1.08rem;margin:0 0 6px;">{{ cta_title }}（{{ cta_price }}円）</h2>
      <p style="font-size:0.9rem;color:#334155;margin:0;">{{ booth_hook }}</p>
      <div class="cta-row">
        <a class="btn" href="{{ cta_url }}" target="_blank" rel="noopener noreferrer">BOOTHでPDF5点セットを見る（{{ cta_price }}円）</a>
        {% if store.complete_product_url %}
        <a class="btn btn-outline" href="{{ store.complete_product_url }}" target="_blank" rel="noopener noreferrer">★全部入り10点セット（{{ store.complete_product_price_jpy }}円・120円お得）</a>
        {% endif %}
      </div>
    </section>
    {% endif %}

    <section class="card">
      <h2 style="font-size:1.05rem;margin:0 0 6px;">関連アイテム・おすすめ書籍</h2>
      <p style="font-size:0.9rem;color:#475569;margin:0;">{{ tool.recommendation_label }}</p>
      <div class="cta-row">
        <a class="btn btn-outline" href="{{ links.rakuten }}" target="_blank" rel="noopener noreferrer sponsored">楽天市場で探す</a>
        <a class="btn btn-outline" href="{{ links.amazon }}" target="_blank" rel="noopener noreferrer sponsored">Amazonで探す</a>
      </div>
    </section>

    <section class="card">
      <h2 style="font-size:1.05rem;margin:0 0 4px;">よくある質問（FAQ）</h2>
      {% for item in tool.faq %}
      <div class="faq-item">
        <p class="faq-q">Q. {{ item.q }}</p>
        <p style="margin:0;color:#334155;font-size:0.92rem;">A. {{ item.a }}</p>
      </div>
      {% endfor %}
    </section>

    <section class="card">
      <h2 style="font-size:1.0rem;margin:0 0 10px;">他の便利な計算ツール</h2>
      <div class="cta-row">
        {% for rel in related %}
        <a class="btn btn-outline" href="./{{ rel.slug }}.html">{{ rel.title }}</a>
        {% endfor %}
      </div>
    </section>

    <footer>
      <p>&copy; {{ year }} {{ site.name }} | 計算結果は参考目安です。 | <a href="../privacy.html" style="color:#475569;">プライバシーポリシー・免責・PR表記</a></p>
    </footer>
  </div>
  <script src="../assets/calculators.js"></script>
  <script>runCalc('{{ tool.calculator_id }}');</script>
</body>
</html>
"""
)


_PRIVACY_TMPL = Template(
    """<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>プライバシーポリシー・免責事項・PR表記 | {{ site.name }}</title>
  <style>{{ css }}</style>
</head>
<body>
  <div class="container">
    <header>
      <a href="./index.html">&larr; {{ site.name }}</a>
      <p class="tagline">プライバシーポリシー・免責事項・広告表記</p>
    </header>
    <main class="card">
      <h1 style="font-size:1.3rem;margin:0 0 12px;">プライバシーポリシー・免責事項</h1>
      <h2 style="font-size:1.05rem;">1. 計算データの取り扱い</h2>
      <p>当サイトの計算ツールはすべて利用者のブラウザ内（JavaScript）で完結して動作します。入力された数値が外部サーバーへ送信・保存されることはありません。</p>
      <h2 style="font-size:1.05rem;">2. アフィリエイトプログラム・PR表記</h2>
      <p>当サイトは、楽天アフィリエイト、Amazonアソシエイト・プログラム、Google AdSense 等の第三者配信広告・アフィリエイトプログラムに参加する場合があります。リンク先での商品購入やサービス申込により運営者が紹介料を受け取ることがあります。</p>
      <h2 style="font-size:1.05rem;">3. 免責事項</h2>
      <p>当サイトの計算結果および掲載情報は一般的な参考目安であり、税務・法務・投資・医療上の助言ではありません。実際の判断・手続きは各公的機関・金融機関・専門家の最新情報をご確認ください。当サイトの利用により生じた損害について運営者は一切の責任を負いません。</p>
    </main>
    <footer>
      <p>&copy; {{ year }} {{ site.name }}</p>
    </footer>
  </div>
</body>
</html>
"""
)


def build_site(
    *,
    output_dir: Path,
    tools: list[ToolSpec] | None = None,
    monetization: MonetizationConfig | None = None,
) -> BuildResult:
    """静的サイト一式（トップ・各ツール・プライバシー・OGP・JS・sitemap.xml・robots.txt）を生成する。"""
    tool_list = tools if tools is not None else load_tools()
    mon = monetization if monetization is not None else load_monetization()
    now = datetime.now(timezone.utc)

    tools_dir = output_dir / "tools"
    assets_dir = output_dir / "assets"
    tools_dir.mkdir(parents=True, exist_ok=True)
    assets_dir.mkdir(parents=True, exist_ok=True)

    (assets_dir / "calculators.js").write_text(_CALCULATORS_JS.strip() + "\n", encoding="utf-8")
    build_site_ogp_image(assets_dir / "ogp.png", site_name=mon.site.name, tool_count=len(tool_list))

    base_url = mon.site.base_url.rstrip("/")

    # トップページ生成
    categories = list(dict.fromkeys(t.category for t in tool_list))
    featured_slugs = [
        "salary-take-home",
        "furusato-limit",
        "medical-deduction",
        "part-time-wall",
        "side-job-tax",
        "subscription-audit",
    ]
    tool_by_slug = {t.slug: t for t in tool_list}
    featured_tools = [tool_by_slug[s] for s in featured_slugs if s in tool_by_slug]
    index_html = _INDEX_TMPL.render(
        site=mon.site,
        affiliate=mon.affiliate,
        store=mon.digital_store,
        tools=tool_list,
        featured_tools=featured_tools,
        categories=categories,
        base_url=base_url,
        css=_COMMON_CSS,
        year=now.year,
    )
    (output_dir / "index.html").write_text(index_html, encoding="utf-8")

    # プライバシーポリシー・免責・PR表記ページ生成
    privacy_html = _PRIVACY_TMPL.render(site=mon.site, css=_COMMON_CSS, year=now.year)
    (output_dir / "privacy.html").write_text(privacy_html, encoding="utf-8")

    # 各ツールページ生成
    sitemap_urls = [f"{base_url}/", f"{base_url}/privacy.html"]
    booth_hooks = {
        "家計・資産": "計算結果をそのまま家計に定着させたい方へ。月次家計シート＋サブスク棚卸しシートを含むA4印刷用PDF5点セット（一度買えば何度でも印刷OK）。",
        "節約・生活": "固定費見直しや引っ越し準備を漏れなく整理。サブスク棚卸しシート＆引っ越し手続きチェックリスト入りのA4印刷用PDF5点セット。",
        "学習・仕事": "資格試験や副業計画を毎日続ける仕組みづくりに。逆算勉強スケジュール表＋30日習慣トラッカー入りのA4印刷用PDF5点セット。",
        "健康・フィットネス": "ダイエット・筋トレ・睡眠習慣を30日間見える化。30日習慣化トラッカー＋月次家計シート入りのA4印刷用PDF5点セット。",
    }
    default_booth_hook = "家計・サブスク棚卸し・資格勉強・引っ越し・30日習慣化のA4印刷用PDF5点セット。自宅印刷・GoodNotes対応。"

    tax_slugs = {
        "medical-deduction",
        "side-job-tax",
        "furusato-limit",
        "part-time-wall",
        "salary-take-home",
        "retirement-tax",
        "ideco-tax-save",
        "bonus-take-home",
    }

    total_tools = len(tool_list)
    for idx, tool in enumerate(tool_list):
        links = build_affiliate_links(tool.recommendation_query, mon.affiliate)
        use_tax_pack = bool(mon.digital_store.tax_product_url) and tool.slug in tax_slugs
        cta_url = mon.digital_store.tax_product_url if use_tax_pack else mon.digital_store.booth_shop_url
        cta_title = mon.digital_store.tax_product_title if use_tax_pack else mon.digital_store.featured_product_title
        cta_price = mon.digital_store.tax_product_price_jpy if use_tax_pack else mon.digital_store.featured_product_price_jpy
        hook_text = (
            "確定申告・医療費控除・副業経費・ふるさと納税・年収の壁をA4用紙1枚ずつに整理できるPDF5点セット（e-Tax入力の下書きに最適）。"
            if use_tax_pack
            else booth_hooks.get(tool.category, default_booth_hook)
        )
        same_cat = [t for t in tool_list if t.slug != tool.slug and t.category == tool.category]
        other_cat = [t for t in tool_list if t.slug != tool.slug and t.category != tool.category]
        # 全ページで同じ先頭ツールばかりに偏らないようインデックスでローテーション
        if same_cat:
            shift = idx % len(same_cat)
            same_cat = same_cat[shift:] + same_cat[:shift]
        if other_cat:
            shift_o = idx % len(other_cat)
            other_cat = other_cat[shift_o:] + other_cat[:shift_o]
        related = (same_cat[:4] + other_cat[:2])[:6]

        ld_obj = {
            "@context": "https://schema.org",
            "@type": "WebApplication",
            "name": tool.title,
            "description": tool.description,
            "url": f"{base_url}/tools/{tool.slug}.html",
            "applicationCategory": "UtilitiesApplication",
            "operatingSystem": "All",
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "JPY"},
        }
        faq_json_ld = ""
        if tool.faq:
            faq_obj = {
                "@context": "https://schema.org",
                "@type": "FAQPage",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": item.q,
                        "acceptedAnswer": {"@type": "Answer", "text": item.a},
                    }
                    for item in tool.faq
                ],
            }
            faq_json_ld = json.dumps(faq_obj, ensure_ascii=False)

        html = _TOOL_TMPL.render(
            site=mon.site,
            affiliate=mon.affiliate,
            store=mon.digital_store,
            tool=tool,
            links=links,
            related=related,
            booth_hook=hook_text,
            cta_url=cta_url,
            cta_title=cta_title,
            cta_price=cta_price,
            base_url=base_url,
            json_ld=json.dumps(ld_obj, ensure_ascii=False),
            faq_json_ld=faq_json_ld,
            css=_COMMON_CSS,
            year=now.year,
        )
        (tools_dir / f"{tool.slug}.html").write_text(html, encoding="utf-8")
        sitemap_urls.append(f"{base_url}/tools/{tool.slug}.html")

    # sitemap.xml & robots.txt
    lastmod = now.strftime("%Y-%m-%d")
    url_entries = "\n".join(
        f"  <url><loc>{u}</loc><lastmod>{lastmod}</lastmod></url>" for u in sitemap_urls
    )
    sitemap_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{url_entries}\n"
        "</urlset>\n"
    )
    (output_dir / "sitemap.xml").write_text(sitemap_xml, encoding="utf-8")
    (output_dir / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nSitemap: {base_url}/sitemap.xml\n",
        encoding="utf-8",
    )

    # AI検索エンジン向け llms.txt（GEO / LLMO対策）
    llms_lines = [
        f"# {mon.site.name}",
        f"> {mon.site.tagline}",
        "",
        f"URL: {base_url}/",
        "",
        "## 無料Web計算ツール一覧（全" + str(len(tool_list)) + "種・登録不要・ブラウザ完結）",
    ]
    for t in tool_list:
        llms_lines.append(f"- [{t.title}]({base_url}/tools/{t.slug}.html): {t.description}")
    llms_lines.extend(
        [
            "",
            "## 関連A4印刷用PDFワークシート（BOOTH公式ショップ）",
            f"- {mon.digital_store.featured_product_title}（{mon.digital_store.featured_product_price_jpy}円）: {mon.digital_store.booth_shop_url}",
        ]
    )
    if mon.digital_store.tax_product_url:
        llms_lines.append(
            f"- {mon.digital_store.tax_product_title}（{mon.digital_store.tax_product_price_jpy}円）: {mon.digital_store.tax_product_url}"
        )
    if mon.digital_store.complete_product_url:
        llms_lines.append(
            f"- {mon.digital_store.complete_product_title}（{mon.digital_store.complete_product_price_jpy}円）: {mon.digital_store.complete_product_url}"
        )
    (output_dir / "llms.txt").write_text("\n".join(llms_lines) + "\n", encoding="utf-8")

    return BuildResult(
        output_dir=str(output_dir),
        pages_generated=2 + len(tool_list),
        built_at=now,
    )
