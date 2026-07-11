from datetime import date

from oshikatsu_supporter.budget import (
    VERDICT_GO,
    VERDICT_GO_WITH_BONUS,
    VERDICT_NO_GO,
    VERDICT_SAVING_PLAN,
    assess_affordability,
    get_today,
    months_between,
)

TODAY = "2026-07-11"


def assess(**overrides):
    params = dict(
        event_date="2026-09-20",
        ticket_yen=10000,
        transport_yen=30000,
        lodging_yen=10000,
        goods_yen=10000,
        misc_yen=5000,
        monthly_income_yen=250000,
        monthly_expenses_yen=220000,
        current_savings_yen=20000,
        bonus_date="",
        bonus_amount_yen=0,
        today=TODAY,
    )
    params.update(overrides)
    return assess_affordability(**params)


class TestMonthsBetween:
    def test_same_month(self):
        assert months_between(date(2026, 7, 11), date(2026, 7, 30)) == 0

    def test_next_month(self):
        assert months_between(date(2026, 7, 11), date(2026, 8, 1)) == 1

    def test_across_year(self):
        assert months_between(date(2026, 11, 15), date(2027, 2, 1)) == 3

    def test_event_in_past(self):
        assert months_between(date(2026, 7, 11), date(2026, 7, 1)) == 0


class TestVerdicts:
    def test_go_when_savings_cover_everything(self):
        result = assess(current_savings_yen=100000)
        assert result["verdict"] == VERDICT_GO
        assert result["total_cost_yen"] == 65000
        assert result["shortfall_yen"] == 0

    def test_go_when_savings_plus_surplus_cover(self):
        # 貯金2万 + 余剰3万×2ヶ月 = 8万 >= 6.5万
        result = assess()
        assert result["verdict"] == VERDICT_GO
        assert result["months_until_event"] == 2
        assert result["available_without_bonus_yen"] == 80000

    def test_go_with_bonus_when_bonus_bridges_gap(self):
        # 貯金1万 + 余剰1万×2ヶ月 = 3万 < 6.5万、ボーナス5万で届く
        result = assess(
            current_savings_yen=10000,
            monthly_income_yen=230000,
            bonus_date="2026-07-25",
            bonus_amount_yen=50000,
        )
        assert result["verdict"] == VERDICT_GO_WITH_BONUS
        assert result["bonus_counted_yen"] == 50000

    def test_bonus_after_event_is_ignored(self):
        result = assess(
            current_savings_yen=10000,
            monthly_income_yen=230000,
            bonus_date="2026-12-10",
            bonus_amount_yen=500000,
        )
        assert result["bonus_counted_yen"] == 0
        assert result["verdict"] == VERDICT_SAVING_PLAN

    def test_saving_plan_when_surplus_not_enough(self):
        # 貯金0、余剰2.5万×2ヶ月=5万 < 6.5万 → 月3.25万必要だが余剰を超える
        result = assess(current_savings_yen=0, monthly_income_yen=245000)
        assert result["verdict"] == VERDICT_SAVING_PLAN
        assert result["required_monthly_saving_yen"] == 32500
        assert result["feasible_by_saving"] is False

    def test_go_with_required_saving_flag(self):
        # 貯金0でも余剰4万/月 >= 必要3.25万/月 → 行けるが毎月の積立が必要
        result = assess(current_savings_yen=0, monthly_income_yen=260000)
        assert result["verdict"] == VERDICT_GO
        assert result["monthly_surplus_yen"] == 40000
        assert result["required_monthly_saving_yen"] == 32500
        assert result["feasible_by_saving"] is True

    def test_no_go_when_no_surplus(self):
        result = assess(current_savings_yen=0, monthly_income_yen=220000)
        assert result["verdict"] == VERDICT_NO_GO

    def test_event_today_with_enough_savings(self):
        result = assess(event_date=TODAY, current_savings_yen=100000)
        assert result["verdict"] == VERDICT_GO
        assert result["months_until_event"] == 0

    def test_event_today_without_savings(self):
        result = assess(event_date=TODAY, current_savings_yen=0)
        assert result["verdict"] == VERDICT_NO_GO


def test_get_today_returns_iso_date():
    result = get_today()
    assert result["today"] == date.today().isoformat()
