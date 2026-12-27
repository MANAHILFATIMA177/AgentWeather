# AgentWeather

24-hour weather and air-quality forecasting for Islamabad, with a LangGraph agent layer.

## Status
Step 1: data collection.

## Setup
    pip install -r requirements.txt
    copy .env.example to .env and add your keys

## Run
    python -m src.backfill      # past data
    python -m src.fetch_live    # one live record
    pytest
