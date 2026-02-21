# Financial Data REST API

A REST API built with **FastAPI** and **Python** that serves stock market data.
Portfolio project by Asil Kamepalli demonstrating backend software engineering skills.

## Tech Stack
- **FastAPI** — REST API framework
- **Uvicorn** — ASGI server
- **Pandas** — Data processing
- **Pydantic** — Data validation

## Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Welcome message |
| GET | `/stocks` | All stocks (optional: ?sector=Technology) |
| GET | `/stocks/{symbol}` | Single stock by ticker |
| GET | `/stocks/{symbol}/summary` | Stats: range, % change, market cap |
| GET | `/stocks/top/{n}` | Top N stocks by price |
| GET | `/sectors` | Sector-level aggregated summary |
| POST | `/stocks` | Add a new stock |

## How to Run
```bash
pip install fastapi uvicorn pandas
uvicorn main:app --reload
```

Visit `http://127.0.0.1:8000/docs` for interactive Swagger documentation.

## Sample Response — /stocks/SCHW/summary
```json
{
  "symbol": "SCHW",
  "company": "Charles Schwab Corp",
  "sector": "Financial Services",
  "current_price": 72.8,
  "daily_range": 2.7,
  "price_change_percent": "1.82%",
  "market_cap_billions": "$131.0B"
}
```

## Future Improvements
- Connect to live market data (Alpha Vantage or Yahoo Finance API)
- Deploy on Azure App Service
- Add PostgreSQL database backend
- Add authentication (JWT tokens)
- Write unit tests with pytest