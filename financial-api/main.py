# ============================================================
# Financial Data REST API
# Tech Stack: FastAPI + Pandas + Pydantic
# Author: Asil Kamepalli
# Purpose: Portfolio project demonstrating REST API development
# ============================================================

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import pandas as pd
import os

# ─────────────────────────────────────────
# 1. CREATE THE APP
# ─────────────────────────────────────────
app = FastAPI(
    title="Financial Data API",
    description="REST API serving stock market data. Portfolio project by Asil Kamepalli.",
    version="1.0.0"
)

# ─────────────────────────────────────────
# 2. LOAD DATA FROM CSV
# This runs once when server starts
# ─────────────────────────────────────────
DATA_FILE = os.path.join("data", "stocks.csv")

def load_data():
    df = pd.read_csv(DATA_FILE)
    df.columns = df.columns.str.strip().str.lower()
    df["symbol"] = df["symbol"].str.upper()
    return df

df = load_data()

# ─────────────────────────────────────────
# 3. DATA MODEL (schema for POST requests)
# Pydantic validates incoming data automatically
# ─────────────────────────────────────────
class Stock(BaseModel):
    symbol: str
    company: str
    sector: str
    price: float
    open: float
    high: float
    low: float
    volume: int
    market_cap: int

# ─────────────────────────────────────────
# 4. ENDPOINTS
# ─────────────────────────────────────────

# ROOT — Welcome message
@app.get("/")
def root():
    return {
        "message": "Welcome to the Financial Data API",
        "developer": "Asil Kamepalli",
        "tip": "Go to /docs for interactive documentation"
    }

# GET ALL STOCKS — with optional sector filter
# Examples:
#   /stocks            → all stocks
#   /stocks?sector=Technology  → only tech stocks
@app.get("/stocks")
def get_all_stocks(sector: str = None):
    global df
    if sector:
        filtered = df[df["sector"].str.lower() == sector.lower()]
        if filtered.empty:
            raise HTTPException(status_code=404, detail=f"No stocks found in sector: {sector}")
        return {"sector": sector, "count": len(filtered), "stocks": filtered.to_dict(orient="records")}
    return {"total_stocks": len(df), "stocks": df.to_dict(orient="records")}

# GET ONE STOCK BY SYMBOL
# Example: /stocks/AAPL
@app.get("/stocks/{symbol}")
def get_stock(symbol: str):
    global df
    result = df[df["symbol"] == symbol.upper()]
    if result.empty:
        raise HTTPException(status_code=404, detail=f"Stock '{symbol.upper()}' not found")
    return result.to_dict(orient="records")[0]

# GET STOCK SUMMARY — calculated statistics
# Example: /stocks/SCHW/summary
@app.get("/stocks/{symbol}/summary")
def get_stock_summary(symbol: str):
    global df
    result = df[df["symbol"] == symbol.upper()]
    if result.empty:
        raise HTTPException(status_code=404, detail=f"Stock '{symbol.upper()}' not found")
    stock = result.iloc[0]
    daily_range = round(float(stock["high"]) - float(stock["low"]), 2)
    price_vs_open = round(float(stock["price"]) - float(stock["open"]), 2)
    price_change_pct = round((price_vs_open / float(stock["open"])) * 100, 2)
    market_cap_billions = round(float(stock["market_cap"]) / 1_000_000_000, 2)
    return {
        "symbol": stock["symbol"],
        "company": stock["company"],
        "sector": stock["sector"],
        "current_price": stock["price"],
        "open_price": stock["open"],
        "daily_high": stock["high"],
        "daily_low": stock["low"],
        "daily_range": daily_range,
        "price_change_from_open": price_vs_open,
        "price_change_percent": f"{price_change_pct}%",
        "volume": f"{int(stock['volume']):,}",
        "market_cap_billions": f"${market_cap_billions}B"
    }

# GET TOP N STOCKS BY PRICE
# Example: /stocks/top/5
@app.get("/stocks/top/{n}")
def get_top_stocks(n: int):
    global df
    if n <= 0:
        raise HTTPException(status_code=400, detail="N must be a positive number")
    top = df.sort_values("price", ascending=False).head(n)
    return {
        "top_n": n,
        "ranked_by": "price descending",
        "stocks": top[["symbol", "company", "sector", "price"]].to_dict(orient="records")
    }

# GET SECTOR SUMMARY
# Example: /sectors
@app.get("/sectors")
def get_sector_summary():
    global df
    summary = df.groupby("sector").agg(
        stock_count=("symbol", "count"),
        avg_price=("price", lambda x: round(x.mean(), 2)),
        highest_price=("price", "max"),
        lowest_price=("price", "min")
    ).reset_index()
    return {"total_sectors": len(summary), "sectors": summary.to_dict(orient="records")}

# ADD A NEW STOCK (POST)
# Body: JSON with stock fields
@app.post("/stocks", status_code=201)
def add_stock(stock: Stock):
    global df
    if stock.symbol.upper() in df["symbol"].values:
        raise HTTPException(status_code=400, detail=f"Stock '{stock.symbol.upper()}' already exists")
    new_row = {
        "symbol": stock.symbol.upper(), "company": stock.company,
        "sector": stock.sector, "price": stock.price, "open": stock.open,
        "high": stock.high, "low": stock.low, "volume": stock.volume,
        "market_cap": stock.market_cap
    }
    df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
    return {"message": "Stock added successfully", "stock": new_row}