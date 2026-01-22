import os

from fastapi import FastAPI, Query
from datetime import datetime, date

from app.parser import select_best_tariff
from app.repository import GoogleSheetsRepository
from app.service import get_sheets_service
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

SPREADSHEET_ID = os.getenv("SPREADSHEET_ID")
SHEET_NAME = os.getenv("SHEET_NAME")

service = get_sheets_service("key.json")
repo = GoogleSheetsRepository(
    service=service,
    spreadsheet_id=SPREADSHEET_ID,
    sheet_name=SHEET_NAME
)

def format_date(value: str) -> date:
    return datetime.strptime(value, "%d.%m.%Y").date()

@app.get("/prices")
def get_prices(
    date_from: str = Query(..., example="01.01.2026"),
    date_to: str = Query(..., example="31.01.2026")
):
    date_from = format_date(date_from)
    date_to = format_date(date_to)

    calendar, prices = repo.read_all()

    tariffs_in_range = [
        tariff
        for date_str, tariff in calendar
        if date_from <= datetime.strptime(date_str, "%d.%m.%y").date() <= date_to
    ]

    best_tariff, min_price = select_best_tariff(tariffs_in_range, prices)

    return {
        "tariff_name": best_tariff,
        "categories": [
            {
                "category_name": category.strip(),
                "price": price
            }
            for category, price in prices[best_tariff].items()
        ],
        "min_price": min_price
    }
