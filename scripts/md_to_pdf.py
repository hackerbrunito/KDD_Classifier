#!/usr/bin/env python3
"""Convert Markdown report to PDF with embedded images.

This script uses markdown2 and weasyprint to create a professional PDF
with proper formatting and embedded images.
"""

import sys
from pathlib import Path

try:
    import markdown2
    from weasyprint import HTML
except ImportError:
    print("Installing required packages...")
    import subprocess
    subprocess.run(["uv", "add", "markdown2", "weasyprint"], check=True)
    import markdown2
    from weasyprint import HTML


def markdown_to_pdf(md_path: str, pdf_path: str):
    """Convert Markdown file to PDF.

    Args:
        md_path: Path to input Markdown file
        pdf_path: Path to output PDF file
    """
    print(f"Converting {md_path} to PDF...")

    # Read markdown
    with open(md_path, 'r', encoding='utf-8') as f:
        md_content = f.read()

    # Convert to HTML
    html_content = markdown2.markdown(
        md_content,
        extras=['tables', 'fenced-code-blocks', 'header-ids']
    )

    # Add CSS styling
    css = """
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif;
            line-height: 1.6;
            max-width: 800px;
            margin: 40px auto;
            padding: 0 20px;
            color: #333;
        }
        h1 {
            color: #2c3e50;
            border-bottom: 2px solid #3498db;
            padding-bottom: 10px;
        }
        h2 {
            color: #34495e;
            margin-top: 30px;
            border-bottom: 1px solid #bdc3c7;
            padding-bottom: 5px;
        }
        h3 {
            color: #7f8c8d;
            margin-top: 20px;
        }
        table {
            border-collapse: collapse;
            width: 100%;
            margin: 20px 0;
        }
        th, td {
            border: 1px solid #ddd;
            padding: 12px;
            text-align: left;
        }
        th {
            background-color: #3498db;
            color: white;
            font-weight: bold;
        }
        tr:nth-child(even) {
            background-color: #f2f2f2;
        }
        code {
            background-color: #f4f4f4;
            padding: 2px 6px;
            border-radius: 3px;
            font-family: 'Courier New', monospace;
        }
        pre {
            background-color: #f4f4f4;
            padding: 15px;
            border-radius: 5px;
            overflow-x: auto;
        }
        img {
            max-width: 100%;
            height: auto;
            margin: 20px 0;
        }
        blockquote {
            border-left: 4px solid #3498db;
            margin: 20px 0;
            padding-left: 20px;
            color: #7f8c8d;
        }
        .page-break {
            page-break-after: always;
        }
    </style>
    """

    # Create full HTML
    full_html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <title>KDD Classifier - Comparative Report</title>
        {css}
    </head>
    <body>
        {html_content}
    </body>
    </html>
    """

    # Convert to PDF
    HTML(string=full_html, base_url=str(Path(md_path).parent)).write_pdf(pdf_path)

    print(f"✓ PDF created successfully: {pdf_path}")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        md_path = sys.argv[1]
        pdf_path = sys.argv[2] if len(sys.argv) > 2 else md_path.replace('.md', '.pdf')
    else:
        md_path = "reports/COMPARATIVE_REPORT.md"
        pdf_path = "reports/COMPARATIVE_REPORT.pdf"

    markdown_to_pdf(md_path, pdf_path)
