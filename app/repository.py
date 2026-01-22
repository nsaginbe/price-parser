class GoogleSheetsRepository:
    def __init__(self, service, spreadsheet_id: str, sheet_name: str):
        self.service = service
        self.spreadsheet_id = spreadsheet_id
        self.sheet_name = sheet_name

    def read_all(self):
        ranges = [
            f"{self.sheet_name}!C3:D",   # calendar
            f"{self.sheet_name}!F4:F",   # categories
            f"{self.sheet_name}!G3:P3",  # tariffs
            f"{self.sheet_name}!G4:P",   # prices
        ]

        resp = self.service.spreadsheets().values().batchGet(
            spreadsheetId=self.spreadsheet_id,
            ranges=ranges,
            valueRenderOption="FORMATTED_VALUE"
        ).execute()

        calendar_raw, categories_raw, tariffs_raw, prices_raw = [
            r.get("values", []) for r in resp["valueRanges"]
        ]

        return self._parse(calendar_raw, categories_raw, tariffs_raw, prices_raw)

    def _parse(self, calendar_raw, categories_raw, tariffs_raw, prices_raw):
        # calendar
        calendar = []
        for row in calendar_raw:
            if len(row) < 2:
                break
            calendar.append((row[0], row[1]))

        # tariffs
        tariffs = [t for t in tariffs_raw[0] if t]

        # categories
        categories = [c[0] for c in categories_raw if c and c[0]]

        # prices matrix
        prices = {}
        for col_idx, tariff in enumerate(tariffs):
            prices[tariff] = {}
            for row_idx, category in enumerate(categories):
                try:
                    value = prices_raw[row_idx][col_idx]
                except IndexError:
                    value = ""
                prices[tariff][category] = value  # ВСЕГДА строка

        return calendar, prices
