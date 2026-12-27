"""Экспорт в CSV. BOM в начале файла — чтобы Excel открывал кириллицу."""

import csv
from io import StringIO


class CSVGenerator:
    @staticmethod
    def generate(data: list[dict], headers: list[str]) -> StringIO:
        output = StringIO()
        output.write("\ufeff")
        writer = csv.DictWriter(output, fieldnames=headers)
        writer.writeheader()
        for row in data:
            writer.writerow(row)
        output.seek(0)
        return output
