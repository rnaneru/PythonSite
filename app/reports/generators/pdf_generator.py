"""Генерация PDF из HTML-шаблонов (Jinja2 + WeasyPrint)."""

from io import BytesIO
from pathlib import Path
from typing import Any

from jinja2 import Environment, FileSystemLoader, select_autoescape
from weasyprint import HTML

TEMPLATES_DIR = Path(__file__).resolve().parents[1] / "templates"


class PDFGenerator:
    def __init__(self, templates_dir: Path = TEMPLATES_DIR):
        self.env = Environment(
            loader=FileSystemLoader(str(templates_dir)),
            autoescape=select_autoescape(["html"]),
        )
        self.templates_dir = templates_dir

    def generate_from_template(self, template_name: str, context: dict[str, Any]) -> BytesIO:
        template = self.env.get_template(template_name)
        html_content = template.render(**context)
        # base_url нужен, чтобы <link href="styles.css"> искался в templates/.
        pdf_bytes = HTML(string=html_content, base_url=str(self.templates_dir)).write_pdf()
        output = BytesIO(pdf_bytes)
        output.seek(0)
        return output
