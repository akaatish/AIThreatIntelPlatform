"""Reproducible synthetic observations for offline analysis."""

from datetime import date, timedelta
from random import Random

import pandas as pd

LEVELS = ["Critical", "High", "Medium", "Low"]
COLORS = ["#FF738C", "#FFB563", "#849BFF", "#43D9BC"]


def observations():
    rng = Random(42)
    rows = []
    for n in range(1, 121):
        kind, value = [
            ("IPv4", f"192.0.2.{n}"),
            ("Domain", f"relay-{n}.example"),
            ("URL", f"https://portal-{n}.example/login"),
        ][n % 3]
        severity = rng.choices(LEVELS, weights=[1, 3, 5, 4])[0]
        campaign = rng.choice(["Copper Finch", "Polar Reed", "Violet Bay"])
        for day in rng.sample(range(30), rng.randint(1, 7)):
            rows.append(
                (
                    date(2025, 6, 1) + timedelta(days=day),
                    value,
                    kind,
                    severity,
                    campaign,
                )
            )
    return pd.DataFrame(
        rows, columns=["Date", "Indicator", "Type", "Severity", "Campaign"]
    )


def select(frame, days, kind, levels, campaign, query):
    start = frame.Date.max() - timedelta(days=days - 1)
    mask = frame.Date >= start
    if kind != "All":
        mask &= frame.Type == kind
    if campaign != "All":
        mask &= frame.Campaign == campaign
    if levels:
        mask &= frame.Severity.isin(levels)
    mask &= frame.Indicator.str.contains(query.strip(), case=False, regex=False)
    return frame.loc[mask]


def summarize(frame):
    return (
        frame.groupby(["Indicator", "Type", "Severity", "Campaign"], as_index=False)
        .agg(Sightings=("Date", "size"), Last_seen=("Date", "max"))
        .sort_values(["Last_seen", "Sightings"], ascending=False)
    )
