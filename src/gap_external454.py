"""WMT contextual research only; date-only disclosures, no verified archived versions."""
import json
from gap_vintage import CUTOFF, stamp


def review(asof=CUTOFF):
    cutoff=stamp(CUTOFF)
    day=min(stamp(asof),cutoff).astimezone(cutoff.tzinfo).date().isoformat()
    out: dict=dict(switching=None,affluent_share_gain=None,committee_eligible=False,
                   status='WITHHELD',sources=[])
    if day>'2024-08-06':
        out.update(online_grocery_pct=37,yoy_bps=150,
                   scope='US online grocery sales, Q2 2024, Walmart excluding Sams Club',
                   research_family='Brick Meets Click survey sponsored by Mercatus')
        out['sources'].append(['2024-08-06','https://www.brickmeetsclick.com/presses/walmart-captures-a-record-37-of-u-s-egrocery-sales-in-q2-2024'])
    if day>'2024-09-30':
        out.update(first_half_2024_online_grocery=dict(
            household_income_usd_min=200000,monthly_active_user_mix_pct=8,
            orders_per_month=2.02,frequency_change='down over 10% YoY'))
        out['sources'].append(['2024-09-30','https://mercatus.com/newsroom/affluent-households-key-to-walmarts-strong-1h24-egrocery-performance'])
    return out


if __name__=='__main__':
    print(json.dumps(review(),indent=2))
