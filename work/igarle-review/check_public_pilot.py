"""复算公开源取样和 IVV 历史 NAV 诊断。输入为本地原件，使用说明见附录 13。"""

import argparse
import csv
import hashlib
import json
import math
import re
import xml.etree.ElementTree as ET
from datetime import date, datetime
from pathlib import Path
from statistics import mean, stdev


def inspect_directory(raw):
    lines = raw.decode("utf-8-sig").splitlines()
    if not lines or not lines[-1].startswith("File Creation Time:"):
        raise ValueError("目录缺少生成时刻")
    result = {}
    for row in csv.DictReader(lines[:-1], delimiter="|"):
        symbol = row["Symbol"]
        if symbol in ("AAPL", "IVV"):
            if symbol in result or row["Test Issue"] != "N":
                raise ValueError(f"{symbol} 存在重复或测试证券记录")
            lot = int(row["Round Lot Size"])
            if lot <= 0 or not row["Listing Exchange"] or row["ETF"] not in {"Y", "N"}:
                raise ValueError(f"{symbol} 场地、整手或 ETF 字段无效")
            result[symbol] = [row["Listing Exchange"], row["ETF"], lot]
    if set(result) != {"AAPL", "IVV"}:
        raise ValueError("目录缺样例证券")
    return {"creation": lines[-1].split("|")[0], "listing_etf_lot": result}


def inspect_filing(raw):
    submissions = json.loads(raw)
    recent = submissions["filings"]["recent"]
    accession = "0000320193-24-000080"
    i = recent["accessionNumber"].index(accession)
    if submissions["cik"] != "0000320193" or recent["form"][i] != "8-K":
        raise ValueError("SEC 身份或申报类型不符")
    items = [item.strip() for item in recent["items"][i].split(",")]
    if "2.02" not in items:
        raise ValueError("申报不含业绩披露项")
    return {"accession": accession, "items": items, "accepted": recent["acceptanceDateTime"][i],
            "document": recent["primaryDocument"][i]}


def fund_tables(raw, expected_holdings_date=None):
    ns = {"ss": "urn:schemas-microsoft-com:office:spreadsheet"}
    if b"<!doctype html" in raw[:256].lower():
        raise ValueError("收到 HTML 网页，缺发行人工作簿")
    # 原件中的 S&P 等文字及链接带有裸 &。只在解析副本转义，保留原件摘要。
    xml, escaped = re.subn(rb"&(?!amp;|lt;|gt;|quot;|apos;|#(?:\d+|x[\da-fA-F]+);)", b"&amp;", raw)
    root = ET.fromstring(xml)
    if root.tag != "{%s}Workbook" % ns["ss"]:
        raise ValueError("未知工作簿格式")
    sheets = {}
    for sheet in root.findall("ss:Worksheet", ns):
        name = sheet.attrib["{%s}Name" % ns["ss"]]
        if name in ("Holdings", "Historical"):
            if name in sheets:
                raise ValueError(f"重复工作表 {name}")
            sheets[name] = [
                [cell.text or "" for cell in row.findall("ss:Cell/ss:Data", ns)]
                for row in sheet.findall("ss:Table/ss:Row", ns)
            ]
    if set(sheets) != {"Holdings", "Historical"}:
        raise ValueError("缺少 Holdings 或 Historical 工作表")
    holdings = sheets["Holdings"]
    if ["iShares Core S&P 500 ETF"] not in holdings:
        raise ValueError("工作簿基金身份不符")
    as_of = [row[1] for row in holdings if len(row) == 2 and row[0] == "Fund Holdings as of"]
    if len(as_of) != 1:
        raise ValueError("持仓日期缺失或不唯一")
    holding_date = datetime.strptime(as_of[0], "%b %d, %Y").date()
    if expected_holdings_date is not None and holding_date != expected_holdings_date:
        raise ValueError(f"持仓日为 {holding_date}，与指定的 {expected_holdings_date} 不符")
    headers = [i for i, row in enumerate(holdings) if row[:2] == ["Ticker", "Name"]]
    if len(headers) != 1:
        raise ValueError("持仓表头缺失或不唯一")
    rows = list(table_records(holdings[headers[0]:], {"Ticker", "Asset Class", "Market Value", "Notional Value"}))
    futures = [
        {"ticker": row["Ticker"], "market_value": float(row["Market Value"]),
         "notional_value": float(row["Notional Value"])} for row in rows if row["Asset Class"] == "Futures"
        and float(row["Market Value"]) == 0 and float(row["Notional Value"]) != 0
    ]
    series = {}
    for row in table_records(sheets["Historical"], {"As Of", "NAV per Share"}):
        day = datetime.strptime(row["As Of"], "%b %d, %Y").date()
        nav = float(row["NAV per Share"])
        if day in series or not math.isfinite(nav) or nav <= 0:
            raise ValueError(f"NAV 重复或无效 {day}")
        series[day] = nav
    if not rows or not series:
        raise ValueError("持仓或 NAV 为空")
    return {"as_of": holding_date.isoformat(),
            "holding_rows": len(rows), "nav_rows": len(series), "escaped_ampersands": escaped,
            "zero_market_value_futures_with_exposure": futures}, sorted(series.items())


def table_records(table, required_fields):
    if not table or not required_fields.issubset(table[0]) or len(set(table[0])) != len(table[0]):
        raise ValueError("表头缺必需字段或包含重复列")
    for row in table[1:]:
        if any(row):
            if len(row) != len(table[0]):
                raise ValueError("数据行与表头列数不符")
            yield dict(zip(table[0], row))


def forecasts(prior_navs):
    """仅接收当日之前的 NAV。最近 252 个已成熟的同窗起点。"""
    daily = [b / a - 1 for a, b in zip(prior_navs, prior_navs[1:])]
    if len(daily) < 82:  # 20 个日收益预热 + 60 个重叠三日样本
        return None
    current_vol = max(stdev(daily[-20:]), 0.001)
    base, scaled = [], []
    for start in range(max(21, len(prior_navs) - 254), len(prior_navs) - 2):
        gain = prior_navs[start + 2] / prior_navs[start - 1] - 1
        past_vol = max(stdev(daily[start - 21:start - 1]), 0.001)
        ratio = min(2.0, max(0.5, current_vol / past_vol))
        base.append(gain)
        scaled.append(max(-1.0, gain * ratio))
    if len(base) < 60 or min(base) > 0 or max(base) <= 0:
        return None
    return base, scaled


def crps(samples, actual):
    ordered = sorted(samples)
    n = len(ordered)
    dispersion = sum((2 * i + 1 - n) * x for i, x in enumerate(ordered)) / (n * n)
    return mean(abs(x - actual) for x in ordered) - dispersion


def diagnose_nav(series, start, end):
    available = [(d, x) for d, x in series if d <= end]
    navs = [x for _, x in available]
    result = {"opportunities": 0, "not_mature": 0, "no_baseline": 0, "scored": 0}
    losses = [[], []]
    period_format = "%Y-%m" if start.year == end.year else "%Y"
    gains_by_period = {}
    for i, (day, _) in enumerate(available):
        if day < start:
            continue
        result["opportunities"] += 1
        if i + 2 >= len(navs):
            result["not_mature"] += 1
            continue
        # 最多需要 252 个起点、各起点的 20 日波动及已过的三日终点。
        pair = forecasts(navs[max(0, i - 275):i])
        if pair is None:
            result["no_baseline"] += 1
            continue
        actual = navs[i + 2] / navs[i - 1] - 1
        for loss, forecast in zip(losses, pair):
            loss.append(10_000 * crps(forecast, actual))
        gains_by_period.setdefault(day.strftime(period_format), []).append(losses[0][-1] - losses[1][-1])
        result["scored"] += 1
    result["mean_crps_bp"] = [round(mean(loss), 4) if loss else None for loss in losses]
    gains = [a - b for a, b in zip(*losses)]
    result["mean_improvement_bp"] = round(mean(gains), 4) if gains else None
    result["by_origin_month" if start.year == end.year else "by_origin_year"] = {
        period: {"scored": len(values), "mean_improvement_bp": round(mean(values), 4)}
        for period, values in gains_by_period.items()
    }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("directory", "sec", "workbook"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--start", type=date.fromisoformat, default=date(2026, 9, 1))
    parser.add_argument("--end", type=date.fromisoformat, default=date(2026, 11, 30))
    parser.add_argument("--expected-holdings-date", type=date.fromisoformat,
                        help="核对持仓快照日期，与历史净值评分窗口分别指定")
    args = parser.parse_args()
    if args.end < args.start:
        parser.error("结束日期早于起始日期")
    raw = {name: getattr(args, name).read_bytes() for name in ("directory", "sec", "workbook")}
    fund, series = fund_tables(raw["workbook"], args.expected_holdings_date)
    print(json.dumps({
        "sha256": {name: hashlib.sha256(blob).hexdigest() for name, blob in raw.items()},
        "directory": inspect_directory(raw["directory"]), "sec": inspect_filing(raw["sec"]),
        "fund": fund, "diagnostic_window": [args.start.isoformat(), args.end.isoformat()],
        "nav_observation_diagnostic": diagnose_nav(series, args.start, args.end),
    }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
