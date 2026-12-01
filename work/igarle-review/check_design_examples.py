"""用标准库复算设计边界与公开源诊断的回归例。"""

import json
import unittest
from bisect import bisect_left
from datetime import date, datetime, time, timedelta
from fractions import Fraction
from unittest.mock import patch

import check_public_pilot as pilot


def discovery_endpoint(total_roots, missed_root_days):
    if total_roots < 20:
        return "常规参考不足"
    missed = len(missed_root_days)
    if missed >= 6 and 20 * missed >= total_roots and len(set(missed_root_days)) >= 5:
        return "常规"
    return "附加"


def attribute_roots(previous_cutoff, cutoffs, releases):
    """按计划截止归属，重复披露取同一根最早可得时刻。"""
    first_seen = {}
    for root, timestamp in releases:
        first_seen[root] = min(first_seen.get(root, timestamp), timestamp)
    by_cutoff = {cutoff: set() for cutoff in cutoffs}
    for root, timestamp in first_seen.items():
        index = bisect_left(cutoffs, timestamp)
        if timestamp > previous_cutoff and index < len(cutoffs):
            by_cutoff[cutoffs[index]].add(root)
    return by_cutoff


def expected_crps(forecast, truth):
    """离散 CRPS 为 E|X-y| − E|X-X'|/2，再按真实结果取期望。"""
    error = sum(px * py * abs(x - y) for x, px in forecast for y, py in truth)
    spread = sum(px * pz * abs(x - z) for x, px in forecast for z, pz in forecast)
    return error - spread / 2


class DesignExamples(unittest.TestCase):
    def test_discovery(self):
        for total, misses, expected in [
            (19, [], "常规参考不足"), (100, [], "附加"),
            (100, [1, 2, 3, 4], "附加"), (100, [1, 2, 3, 4, 5], "附加"),
            (100, [1, 2, 3, 4, 5, 5], "常规"), (100, [1, 2, 3, 4, 4, 4], "附加"),
            (120, [1, 2, 3, 4, 5, 5], "常规"), (121, [1, 2, 3, 4, 5, 5], "附加"),
        ]:
            with self.subTest(total=total, misses=misses):
                self.assertEqual(discovery_endpoint(total, misses), expected)
        rule_hits = set(range(96))
        # 相同总命中数也可能丢失一条规则组已命中的根。
        self.assertTrue(rule_hits <= set(range(100)))
        self.assertFalse(rule_hits <= set(range(1, 97)))

    def test_independent_calendars(self):
        monday = datetime(2026, 11, 30)
        days = [monday + timedelta(days=i) for i in range(5)]
        opening = [datetime.combine(d, time(9, 10)) for d in days]
        intraday = [
            datetime.combine(day, cutoff)
            for day in days
            for cutoff in (time(9, 10), time(12, 25), time(15, 25))
        ]
        friday = monday - timedelta(days=3)
        previous_open = datetime.combine(friday, time(9, 10))
        previous_shadow = datetime.combine(friday, time(12, 25))  # 提前收盘
        releases = [
            ("旧根", previous_open), ("日内公告", monday.replace(hour=10, minute=30)),
            ("日内公告", opening[1]), ("恰在截止", opening[1]),
            ("迟一分钟", opening[1] + timedelta(minutes=1)),
        ]
        def evaluate(calendars):
            return {
                name: attribute_roots(previous, cutoffs, releases)
                for name, previous, cutoffs in calendars
            }

        official = ("正式", previous_open, opening)
        shadow = ("影子", previous_shadow, intraday)
        both = evaluate([shadow, official])
        self.assertEqual(both["正式"], evaluate([official])["正式"])
        self.assertEqual(both["影子"][intraday[1]], {"日内公告"})
        self.assertEqual(both["正式"][opening[1]], {"日内公告", "恰在截止"})
        self.assertEqual(both["正式"][opening[2]], {"迟一分钟"})
        submitted = {t: roots for t, roots in both["正式"].items() if t != opening[1]}
        tuesday_roots = both["正式"][opening[1]]
        hits = tuesday_roots & submitted.get(opening[1], set())
        self.assertEqual((len(hits), len(tuesday_roots)), (0, 2))

    def test_forecast_score(self):
        baseline = [(-200, Fraction(1, 2)), (200, Fraction(1, 2))]
        truth = [(-200, Fraction(45, 100)), (200, Fraction(55, 100))]
        old, new = expected_crps(baseline, truth), expected_crps(truth, truth)
        self.assertEqual((old, new), (100, 99))
        improvement = (old - new) / 200
        self.assertEqual(improvement, Fraction(5, 1000))
        self.assertTrue(0 < improvement < Fraction(1, 100))

    def test_first_mature_policy_window(self):
        # 整数表示常规会话序号。第 i 场的三日标签在第 i+2 场收盘才可得。
        # 一股以 100 买入，第三日按 99 或 102 卖出，设费用和现金利息为零。
        paths = [(day + 2, "机械", 99 if day % 2 else 102) for day in range(1, 62)]

        def expected_gain(opening_session, policy, records):
            gains = [
                sale - 100 for end, version, sale in records
                if end < opening_session and version == policy and sale is not None
            ]
            if len(gains) < 60 or min(gains) > 0 or max(gains) <= 0:
                return None
            return Fraction(sum(gains), len(gains))

        missing_quote = [(3, "机械", None), *paths[1:]]
        only_gains = [(end, version, 102) for end, version, _ in paths]
        self.assertIsNone(expected_gain(62, "机械", paths))
        self.assertEqual(expected_gain(63, "机械", paths), Fraction(1, 2))
        self.assertIsNone(expected_gain(63, "人工续持", paths))
        self.assertIsNone(expected_gain(63, "机械", missing_quote))
        self.assertIsNone(expected_gain(63, "机械", only_gains))
        self.assertEqual(expected_gain(64, "机械", missing_quote), Fraction(1, 2))

    def test_personal_account_value(self):
        # 各份账是独立运行的反事实，费用按身份入账一次。
        def closing_wealth(net_trading, charges):
            return 1000 + net_trading - sum(dict(charges).values())
        subscription = ("本期订阅", 20)
        inference = ("AI 调用", 2)
        ai = closing_wealth(12, [subscription, inference, inference])
        rule = closing_wealth(8, [subscription])
        cash = closing_wealth(0, [])
        self.assertEqual((ai, rule, cash), (990, 988, 1000))
        self.assertEqual((ai - rule, ai - cash), (2, -10))
        self.assertEqual(closing_wealth(0, [subscription, inference]) -
                         closing_wealth(0, [subscription]), -2)


class ReadonlyPilot(unittest.TestCase):
    @staticmethod
    def prices(steps):
        prices = [100.0]
        for i, step in enumerate(steps):
            prices.append(prices[-1] * (1 + (step if i % 2 == 0 else -step)))
        return prices

    def test_maturity_and_window(self):
        prices = self.prices([0.01] * 320)
        self.assertIsNone(pilot.forecasts(prices[:82]))
        self.assertEqual(len(pilot.forecasts(prices[:83])[0]), 60)
        base, _ = pilot.forecasts(prices)
        self.assertEqual(len(base), 252)
        self.assertAlmostEqual(base[0], prices[-252] / prices[-255] - 1)
        self.assertAlmostEqual(base[-1], prices[-1] / prices[-4] - 1)
        self.assertIsNone(pilot.forecasts(list(range(1, 101))))

    def test_volatility_bounds_and_direction(self):
        for early, late, expected_ratio in [(0.001, 0.03, 2.0), (0.03, 0.001, 0.5)]:
            prices = self.prices([early] * 90 + [late] * 20)
            base, adjusted = pilot.forecasts(prices)
            self.assertAlmostEqual(adjusted[0] / base[0], expected_ratio)
            self.assertEqual([x > 0 for x in base], [x > 0 for x in adjusted])
        prices = self.prices([0.00001] * 90 + [0.0002] * 20)
        base, adjusted = pilot.forecasts(prices)
        self.assertEqual(base, adjusted)  # 两段波动都低于 10 bp

    def test_crps_against_definition(self):
        for samples in [[-0.02, 0.02], [0.02, 0.02, -0.05, 0.0], [0.125]]:
            for actual in (-0.1, 0.0, 0.03):
                weight = Fraction(1, len(samples))
                expected = expected_crps([(x, weight) for x in samples], [(actual, 1)])
                self.assertAlmostEqual(pilot.crps(samples, actual), expected)

    def test_future_perturbation(self):
        start = date(2026, 1, 1)
        prices = self.prices([0.01] * 102)
        dates = [start + timedelta(days=i) for i in range(len(prices))]
        def run(values):
            snapshots = []
            compute = pilot.forecasts
            def record(history):
                pair = compute(history)
                snapshots.append(pair)
                return pair
            with patch.object(pilot, "forecasts", side_effect=record):
                totals = pilot.diagnose_nav(list(zip(dates, values)), dates[90], dates[-1])
            return snapshots, totals
        original, counts = run(prices)
        changed = prices.copy()
        changed[95] *= 1.05
        perturbed, _ = run(changed)
        self.assertEqual(original[:6], perturbed[:6])  # 第 90 到 95 日的预测均未见第 95 日 NAV
        self.assertNotEqual(original[6], perturbed[6])  # 第 96 日已可见
        self.assertEqual((counts["opportunities"], counts["scored"], counts["not_mature"]), (13, 11, 2))

    def test_source_rejections(self):
        with self.assertRaisesRegex(ValueError, "HTML"):
            pilot.fund_tables(b"<!DOCTYPE html><title>fund</title>")
        workbook = b'<Workbook xmlns="urn:schemas-microsoft-com:office:spreadsheet"/>'
        with self.assertRaisesRegex(ValueError, "Historical"):
            pilot.fund_tables(workbook)
        with self.assertRaises(ValueError):
            pilot.inspect_filing(json.dumps({"filings": {"recent": {"accessionNumber": []}}}))
        with self.assertRaisesRegex(ValueError, "字段"):
            list(pilot.table_records([["Ticker", "Market Value"]], {"Notional Value"}))


if __name__ == "__main__":
    unittest.main(verbosity=2)
