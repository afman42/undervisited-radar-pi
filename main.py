#!/usr/bin/env python3
"""Rank likely Roblox breakouts using the prescribed logistic model."""

import json
import math
import os
from pathlib import Path
import statistics
import sys


INTERCEPT = -11.49552853013359
COEFFICIENTS = (
    -0.1940543753876276,
    0.44862888371509296,
    9.629566489896726,
    0.023951234472415445,
    -0.34066365724403275,
    0.03329741206132818,
    0.25230784690061586,
    0.2093951776231515,
    -0.3187862808167372,
    2.0110256963866098,
    1.3340108677949314,
    -0.24678380605870692,
    -2.025415506535111,
    1.3494784266114501,
    0.2354146953487292,
    -0.046710938884718764,
    0.5573492354863564,
)


def number(value):
    """Default missing, invalid, negative or nonfinite measurements to zero."""
    if isinstance(value, bool):
        return 0.0
    try:
        result = float(value)
    except (TypeError, ValueError, OverflowError):
        return 0.0
    return result if math.isfinite(result) and result >= 0 else 0.0


def mean(values):
    return sum(values) / len(values) if values else 0.0


def probability(game, visits):
    raw = game.get("daily_visits", [])
    daily = [number(value) for value in raw] if isinstance(raw, list) else []
    start = 0
    while start < len(daily) and daily[start] == 0:
        start += 1
    dv = daily[start:]
    n = len(dv)
    last3 = mean(dv[-3:])
    last7 = mean(dv[-7:])
    first3 = mean(dv[:3])
    med = statistics.median(dv) if dv else 0.0
    mx = max(dv, default=0.0)
    spike = mx / (med + 1)
    corr = lslope = 0.0
    ups = 0.5
    if n >= 3:
        center = (n - 1) / 2
        average = mean(dv)
        logs = [math.log1p(value) for value in dv]
        average_log = mean(logs)
        variance_x = sum((i - center) ** 2 for i in range(n))
        variance_y = sum((value - average) ** 2 for value in dv)
        if variance_x and variance_y:
            covariance = sum((i - center) * (value - average)
                             for i, value in enumerate(dv))
            corr = covariance / (math.sqrt(variance_x) * math.sqrt(variance_y))
        lslope = sum((i - center) * (value - average_log)
                     for i, value in enumerate(logs)) / variance_x
        ups = sum(right > left for left, right in zip(dv, dv[1:])) / (n - 1)
    elif n == 2:
        increasing = dv[1] > dv[0]
        corr = 1.0 if increasing else -1.0
        lslope = math.log1p(dv[1]) - math.log1p(dv[0])
        ups = 1.0 if increasing else 0.0

    ratio = (last3 + 1) / (first3 + 1)
    # Capping the exponent first avoids overflow without changing the cap.
    gd = math.exp(min(lslope, math.log(1.30))) if lslope > 0 else 1.0
    proj = visits
    rate = last3
    for _ in range(30):
        proj += rate
        rate *= gd

    favorites = number(game.get("favorites"))
    features = (
        math.log1p(visits),
        math.log1p(favorites),
        favorites / (visits + 1),
        number(game.get("avg_session_min")),
        math.log1p(number(game.get("days_since_release"))),
        n,
        math.log1p(last3),
        math.log1p(last7),
        math.log1p(first3),
        math.log(ratio),
        lslope,
        corr,
        math.log(spike),
        ups,
        math.log1p(proj),
        math.log1p(mx),
        math.log1p(med),
    )
    z = INTERCEPT
    for coefficient, feature in zip(COEFFICIENTS, features):
        z += coefficient * feature
    if math.isnan(z):
        raise ValueError("Undefined model score")
    if z >= 0:
        return 1 / (1 + math.exp(-z))
    exp_z = math.exp(z)
    return exp_z / (1 + exp_z)


def rank(snapshot):
    if not isinstance(snapshot, dict):
        return {"ranked": []}
    games = snapshot.get("games", [])
    if not isinstance(games, list):
        return {"ranked": []}
    candidates = {}
    for game in games:
        if not isinstance(game, dict):
            continue
        game_id = game.get("id")
        if not isinstance(game_id, str):
            continue
        visits = number(game.get("visits"))
        if visits >= 25000:
            continue
        p = probability(game, visits)
        if p >= 0.35:
            candidates[game_id] = max(p, candidates.get(game_id, 0.0))
    ranked = sorted(candidates, key=lambda game_id: (-candidates[game_id], game_id))
    return {"ranked": ranked[:10]}


def answer(text):
    """Keep malformed cases from preventing a valid JSON answer."""
    try:
        return rank(json.loads(text))
    except Exception:
        return {"ranked": []}


def main():
    input_dir = Path(os.environ.get("MAKEFUN_INPUT_DIR", "/input"))
    files = sorted(path for path in input_dir.glob("*.in") if path.is_file())
    if files:
        output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
        output_dir.mkdir(parents=True, exist_ok=True)
        for path in files:
            try:
                result = answer(path.read_text(encoding="utf-8"))
            except Exception:
                result = {"ranked": []}
            output_dir.joinpath(path.stem + ".out").write_text(
                json.dumps(result, separators=(",", ":"), allow_nan=False) + "\n",
                encoding="utf-8",
            )
    else:
        try:
            result = answer(sys.stdin.read())
        except Exception:
            result = {"ranked": []}
        print(json.dumps(result, separators=(",", ":"), allow_nan=False))


if __name__ == "__main__":
    main()
