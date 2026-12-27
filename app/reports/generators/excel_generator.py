"""Экспорт в Excel с форматированием (xlsxwriter)."""

from decimal import Decimal
from io import BytesIO

import xlsxwriter


class ExcelGenerator:
    @staticmethod
    def generate(data: list[dict], headers: list[str], sheet_name: str = "Отчет") -> BytesIO:
        output = BytesIO()
        workbook = xlsxwriter.Workbook(output)
        worksheet = workbook.add_worksheet(sheet_name)

        header_format = workbook.add_format(
            {"bold": True, "bg_color": "#D9E1F2", "border": 1, "align": "center"}
        )
        money_format = workbook.add_format({"num_format": "#,##0.00"})
        int_format = workbook.add_format({"num_format": "#,##0"})

        for col, header in enumerate(headers):
            worksheet.write(0, col, header, header_format)

        for row_idx, row in enumerate(data, start=1):
            for col_idx, header in enumerate(headers):
                value = row.get(header, "")
                # xlsxwriter не принимает Decimal — приводим к float.
                if isinstance(value, Decimal):
                    value = float(value)
                if "amount" in header or "price" in header:
                    worksheet.write(row_idx, col_idx, value, money_format)
                elif "count" in header or "quantity" in header:
                    worksheet.write(row_idx, col_idx, value, int_format)
                else:
                    worksheet.write(row_idx, col_idx, value)

        for col_idx, header in enumerate(headers):
            max_length = max(
                [len(str(header))] + [len(str(row.get(header, ""))) for row in data]
            )
            worksheet.set_column(col_idx, col_idx, max_length + 2)

        workbook.close()
        output.seek(0)
        return output
