from fastapi import HTTPException


class GoogleSheetsRepository:
    def __init__(self, service, spreadsheet_id: str, sheet_name: str):
        if not spreadsheet_id or not sheet_name:
            raise RuntimeError("SPREADSHEET_ID or SHEET_NAME is not set")

        self.service = service
        self.spreadsheet_id = spreadsheet_id
        self.sheet_name = sheet_name

    def read_all(self):
        ranges = [
            f"{self.sheet_name}!C3:D",
            f"{self.sheet_name}!F4:F",
            f"{self.sheet_name}!G3:P3",
            f"{self.sheet_name}!G4:P",
        ]

        try:
            resp = (
                self.service.spreadsheets()
                .values()
                .batchGet(
                    spreadsheetId=self.spreadsheet_id,
                    ranges=ranges,
                    valueRenderOption="FORMATTED_VALUE",
                )
                .execute()
            )
        except Exception as e:
            raise HTTPException(
                status_code=502, detail=f"Failed to fetch data from Google Sheets: {e}"
            )

        value_ranges = resp.get("valueRanges", [])
        if len(value_ranges) != 4:
            raise HTTPException(
                status_code=500, detail="Unexpected Google Sheets response structure"
            )

        calendar_raw, categories_raw, tariffs_raw, prices_raw = [
            r.get("values", []) for r in value_ranges
        ]

        if not tariffs_raw or not tariffs_raw[0]:
            raise HTTPException(
                status_code=500, detail="No tariffs found in sheet header (G3:P3)"
            )

        return self._parse(calendar_raw, categories_raw, tariffs_raw, prices_raw)

    def _parse(self, calendar_raw, categories_raw, tariffs_raw, prices_raw):
        calendar = []
        for row in calendar_raw:
            if len(row) < 2:
                break
            calendar.append((row[0], row[1]))

        if not calendar:
            raise HTTPException(status_code=500, detail="Calendar table is empty")

        tariffs = [t for t in tariffs_raw[0] if t]
        categories = [c[0] for c in categories_raw if c and c[0]]

        prices = {}
        for col_idx, tariff in enumerate(tariffs):
            prices[tariff] = {}
            for row_idx, category in enumerate(categories):
                try:
                    value = prices_raw[row_idx][col_idx]
                except IndexError:
                    value = ""
                prices[tariff][category] = value

        return calendar, prices
