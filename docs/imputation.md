# Data sources and imputation

- AQI: a nearby AQICN station (within 50 km) has priority; otherwise the Open-Meteo model value is used. `aqi_source` records which one.
- Data is placed on a strict hourly grid.
- Gaps of up to 3 hours repeat the last known value.
- Longer gaps use the value from the same hour on the previous day.
- Anything still missing stays empty and is dropped before training.
- Only past values are used, so no future information leaks into the features.
- The `imputed` column marks affected rows.
- Known limit: history is model data (Open-Meteo), while live weather comes from OpenWeather.
