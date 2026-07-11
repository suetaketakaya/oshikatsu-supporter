"""遠征予算の判定ロジック。

金額計算をLLMに任せると幻覚のリスクがあるため、判定はすべて
この決定的な関数で行う。エージェントはこの結果を解説するだけ。
"""

from __future__ import annotations

from datetime import date, datetime

VERDICT_GO = "GO"
VERDICT_GO_WITH_BONUS = "GO_WITH_BONUS"
VERDICT_SAVING_PLAN = "SAVING_PLAN"
VERDICT_NO_GO = "NO_GO"


def get_today() -> dict:
    """今日の日付を返す。日付に関する計算・判断の前に必ず呼ぶこと。

    Returns:
        dict: {"today": "YYYY-MM-DD"} 形式の今日の日付。
    """
    return {"today": date.today().isoformat()}


def _parse_date(value: str) -> date:
    return datetime.strptime(value, "%Y-%m-%d").date()


def months_between(today: date, event: date) -> int:
    """今日からイベント当日までに給料日(月替わり)が何回来るかを数える。"""
    if event <= today:
        return 0
    return (event.year - today.year) * 12 + (event.month - today.month)


def assess_affordability(
    event_date: str,
    ticket_yen: int,
    transport_yen: int,
    lodging_yen: int,
    goods_yen: int,
    misc_yen: int,
    monthly_income_yen: int,
    monthly_expenses_yen: int,
    current_savings_yen: int,
    bonus_date: str,
    bonus_amount_yen: int,
    today: str,
) -> dict:
    """遠征の総費用と家計状況から「行けるかどうか」を厳密に判定する。

    金額の計算・判定はすべてこの関数が行う。自分で暗算してはいけない。
    不明な費用項目は 0 を渡すこと。ボーナスがない場合は bonus_date に
    空文字列 "" 、bonus_amount_yen に 0 を渡すこと。

    Args:
        event_date: イベント開催日 (YYYY-MM-DD)。
        ticket_yen: チケット代(円)。
        transport_yen: 交通費・往復(円)。
        lodging_yen: 宿泊費(円)。
        goods_yen: グッズ予算(円)。
        misc_yen: 現地飲食などその他費用(円)。
        monthly_income_yen: 月の手取り収入(円)。
        monthly_expenses_yen: 月の生活支出(円)。
        current_savings_yen: 今すぐ推し活に使える貯金(円)。
        bonus_date: 次のボーナス支給日 (YYYY-MM-DD)。ない場合は ""。
        bonus_amount_yen: ボーナスのうち推し活に回せる額(円)。ない場合は 0。
        today: 今日の日付 (YYYY-MM-DD)。get_today ツールの結果を渡す。

    Returns:
        dict: verdict (GO / GO_WITH_BONUS / SAVING_PLAN / NO_GO) と、
            総費用・不足額・必要な月額積立などの内訳。
    """
    today_d = _parse_date(today)
    event_d = _parse_date(event_date)

    total_cost = ticket_yen + transport_yen + lodging_yen + goods_yen + misc_yen
    monthly_surplus = monthly_income_yen - monthly_expenses_yen
    months = months_between(today_d, event_d)
    savable_until_event = max(monthly_surplus, 0) * months

    bonus_in_time = 0
    if bonus_date and bonus_amount_yen > 0:
        bonus_d = _parse_date(bonus_date)
        if today_d < bonus_d <= event_d:
            bonus_in_time = bonus_amount_yen

    available_without_bonus = current_savings_yen + savable_until_event
    available_with_bonus = available_without_bonus + bonus_in_time
    shortfall = max(total_cost - available_with_bonus, 0)

    if event_d <= today_d:
        verdict = VERDICT_GO if current_savings_yen >= total_cost else VERDICT_NO_GO
    elif available_without_bonus >= total_cost:
        verdict = VERDICT_GO
    elif available_with_bonus >= total_cost:
        verdict = VERDICT_GO_WITH_BONUS
    else:
        # 月の余剰を全部積み立てても届かないなら、積立プランは成立しない
        verdict = VERDICT_SAVING_PLAN if monthly_surplus > 0 else VERDICT_NO_GO

    required_monthly_saving = 0
    if months > 0:
        needed = total_cost - current_savings_yen - bonus_in_time
        required_monthly_saving = max(-(-needed // months), 0)  # 切り上げ

    return {
        "verdict": verdict,
        "total_cost_yen": total_cost,
        "cost_breakdown": {
            "ticket_yen": ticket_yen,
            "transport_yen": transport_yen,
            "lodging_yen": lodging_yen,
            "goods_yen": goods_yen,
            "misc_yen": misc_yen,
        },
        "months_until_event": months,
        "monthly_surplus_yen": monthly_surplus,
        "available_without_bonus_yen": available_without_bonus,
        "available_with_bonus_yen": available_with_bonus,
        "bonus_counted_yen": bonus_in_time,
        "shortfall_yen": shortfall,
        "required_monthly_saving_yen": required_monthly_saving,
        "feasible_by_saving": (
            monthly_surplus >= required_monthly_saving and required_monthly_saving > 0
        ),
    }
