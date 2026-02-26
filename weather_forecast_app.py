#!/usr/bin/env python3
"""指定地域の指定日から1週間の天気予報を表示するCLIアプリ。"""

from __future__ import annotations

import argparse
import datetime as dt
from dataclasses import dataclass
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import urlopen
import json


WMO_CODES: dict[int, str] = {
    0: "快晴",
    1: "晴れ",
    2: "薄曇り",
    3: "曇り",
    45: "霧",
    48: "霧氷",
    51: "弱い霧雨",
    53: "霧雨",
    55: "強い霧雨",
    56: "弱い着氷性霧雨",
    57: "強い着氷性霧雨",
    61: "弱い雨",
    63: "雨",
    65: "強い雨",
    66: "弱い着氷性の雨",
    67: "強い着氷性の雨",
    71: "弱い雪",
    73: "雪",
    75: "強い雪",
    77: "雪粒",
    80: "弱いにわか雨",
    81: "にわか雨",
    82: "激しいにわか雨",
    85: "弱いにわか雪",
    86: "激しいにわか雪",
    95: "雷雨",
    96: "雷雨と雹",
    99: "激しい雷雨と雹",
}


@dataclass
class Location:
    name: str
    latitude: float
    longitude: float
    country: str | None = None


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="指定した地域と日付から1週間分の天気予報を表示します。"
    )
    parser.add_argument("region", help="地域名 (例: Tokyo, Osaka, Sapporo)")
    parser.add_argument(
        "--start-date",
        default=dt.date.today().isoformat(),
        help="開始日 (YYYY-MM-DD)。省略時は今日。",
    )
    return parser


def parse_date(start_date: str) -> dt.date:
    try:
        return dt.date.fromisoformat(start_date)
    except ValueError as exc:
        raise ValueError("開始日は YYYY-MM-DD 形式で指定してください。") from exc


def fetch_json(url: str) -> dict[str, Any]:
    try:
        with urlopen(url, timeout=15) as response:
            return json.load(response)
    except HTTPError as exc:
        raise RuntimeError(f"HTTPエラーが発生しました: {exc.code} {exc.reason}") from exc
    except URLError as exc:
        raise RuntimeError(f"ネットワークエラーが発生しました: {exc.reason}") from exc


def resolve_location(region: str) -> Location:
    geocode_url = (
        "https://geocoding-api.open-meteo.com/v1/search"
        f"?name={quote(region)}&count=1&language=ja&format=json"
    )
    payload = fetch_json(geocode_url)
    results = payload.get("results") or []
    if not results:
        raise ValueError(f"地域 '{region}' が見つかりませんでした。")

    item = results[0]
    return Location(
        name=item.get("name", region),
        latitude=item["latitude"],
        longitude=item["longitude"],
        country=item.get("country"),
    )


def fetch_weekly_forecast(location: Location, start_date: dt.date) -> dict[str, Any]:
    end_date = start_date + dt.timedelta(days=6)
    forecast_url = (
        "https://api.open-meteo.com/v1/forecast"
        f"?latitude={location.latitude}&longitude={location.longitude}"
        f"&start_date={start_date.isoformat()}&end_date={end_date.isoformat()}"
        "&daily=weather_code,temperature_2m_max,temperature_2m_min"
        "&timezone=auto"
    )
    data = fetch_json(forecast_url)

    if "daily" not in data:
        raise RuntimeError("天気予報データの取得に失敗しました。")

    return data["daily"]


def format_weather(code: int) -> str:
    return WMO_CODES.get(code, f"不明({code})")


def print_forecast(location: Location, start_date: dt.date, daily: dict[str, Any]) -> None:
    country_suffix = f", {location.country}" if location.country else ""
    print(f"\n📍 地域: {location.name}{country_suffix}")
    print(f"🗓️  開始日: {start_date.isoformat()} から7日間\n")

    dates = daily.get("time", [])
    max_temps = daily.get("temperature_2m_max", [])
    min_temps = daily.get("temperature_2m_min", [])
    weather_codes = daily.get("weather_code", [])

    for date_str, max_temp, min_temp, code in zip(dates, max_temps, min_temps, weather_codes):
        description = format_weather(code)
        print(f"{date_str}: {description} / 最高 {max_temp}°C 最低 {min_temp}°C")


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    try:
        start_date = parse_date(args.start_date)
        location = resolve_location(args.region)
        daily = fetch_weekly_forecast(location, start_date)
        print_forecast(location, start_date, daily)
        return 0
    except ValueError as exc:
        print(f"入力エラー: {exc}")
    except RuntimeError as exc:
        print(f"実行エラー: {exc}")

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
