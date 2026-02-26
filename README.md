# 1週間天気予報アプリ

ユーザーが指定した地域と開始日（省略時は今日）をもとに、1週間分の天気予報を表示するCLIアプリです。

## 必要環境

- Python 3.10+
- インターネット接続（Open-Meteo APIを利用）

## 使い方

```bash
python3 weather_forecast_app.py <地域名> [--start-date YYYY-MM-DD]
```

### 例

```bash
# 今日から1週間（東京）
python3 weather_forecast_app.py Tokyo

# 2026-03-01から1週間（大阪）
python3 weather_forecast_app.py Osaka --start-date 2026-03-01
```

## 仕様

- 地域名から緯度経度を解決（Open-Meteo Geocoding API）
- 指定日から7日間の予報を取得（Open-Meteo Forecast API）
- 各日の天気概要、最高/最低気温を日本語で表示
- 日付フォーマットが不正な場合はエラーメッセージを表示
