#!/usr/bin/env python3
"""Render a minimal reproduction of the revision-notes table bug."""

import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path


HTML = """<!doctype html>
<meta charset="utf-8">
<style>
  @page { size: A4; margin: 65px 0 50px; }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { font-family: sans-serif; }
  .content { padding: 20px 35px; }
  .styled-table {
    width: 100%; border-collapse: collapse; margin: 14px 0;
    font-size: 10pt; overflow: hidden; break-inside: avoid;
  }
  .styled-table th, .styled-table td { padding: 9px 14px; text-align: left; }
  EXTRA_CSS
</style>
<div class="content">
  <table class="styled-table">
    <thead><tr><th>Topic</th><th>Reference</th></tr></thead>
    <tbody>TABLE_ROWS</tbody>
  </table>
</div>
"""

ONE_COLUMN = """
  .styled-table { table-layout: fixed; }
  .styled-table td:last-child { overflow-wrap: anywhere; }
"""
FIX = """
  .styled-table { table-layout: fixed; }
  .styled-table th, .styled-table td { overflow-wrap: anywhere; }
"""
SHORT = "ECON-1.2"
LONG = "ISBN" + "9876543210" * 14 + "ENDID"
PDF_CASES = {
    "short": ("<tr><td>Elasticity</td><td>REFERENCE_ID</td></tr>", SHORT),
    "unbroken": ("<tr><td>Elasticity</td><td>REFERENCE_ID</td></tr>", LONG),
    "opposite-column": (
        "<tr><td>Elasticity</td><td>Glossary</td></tr>"
        "<tr><td>REFERENCE_ID</td><td>Price change</td></tr>", LONG,
    ),
}
NS = {"pdf": "http://www.w3.org/1999/xhtml"}
INSET_PT = 35 * 72 / 96


def check_pdf(pdf, identifier):
    bbox = subprocess.check_output(["pdftotext", "-bbox", str(pdf), "-"])
    pages = ET.fromstring(bbox).findall(".//pdf:page", NS)
    if len(pages) != 1:
        return f"expected one page, found {len(pages)}"
    page = pages[0]
    width = float(page.attrib["width"])
    height = float(page.attrib["height"])
    if abs(width - 595.28) > 1 or abs(height - 841.89) > 1:
        return f"expected A4, found {width:.2f} x {height:.2f} pt"
    words = page.findall(".//pdf:word", NS)
    content = "".join(word.text or "" for word in words)
    required = {"row label": "Elasticity", "complete identifier": identifier}
    missing = [label for label, value in required.items() if value not in content]
    overflows = [
        word for word in words
        if float(word.attrib["xMin"]) < INSET_PT - 1
        or float(word.attrib["xMax"]) > width - INSET_PT + 1
    ]
    failures = [f"missing {label}" for label in missing]
    if overflows:
        failures.append(f"{len(overflows)} text box(es) outside the content margins")
    return "; ".join(failures) or None


def main():
    for command in ("weasyprint", "pdftotext"):
        if not shutil.which(command):
            raise SystemExit(f"Required command not found: {command}")
    expected = {
        ("short", "before"), ("short", "one-column"), ("short", "after"),
        ("unbroken", "one-column"), ("unbroken", "after"), ("opposite-column", "after"),
    }
    passed = set()
    with tempfile.TemporaryDirectory(prefix="saiyan-pdf-") as temp:
        for case, (rows, identifier) in PDF_CASES.items():
            for version, css in (("before", ""), ("one-column", ONE_COLUMN), ("after", FIX)):
                body = HTML.replace("EXTRA_CSS", css).replace("TABLE_ROWS", rows.replace("REFERENCE_ID", identifier))
                pdf = Path(temp) / f"{case}-{version}.pdf"
                subprocess.run(["weasyprint", "-", str(pdf)], input=body, text=True, check=True)
                failure = check_pdf(pdf, identifier)
                print(f"{case} / {version}: {failure or 'PASS'}", flush=True)
                if not failure:
                    passed.add((case, version))
    if passed != expected:
        raise SystemExit(f"Unexpected comparison: missing={expected - passed}, extra={passed - expected}")


if __name__ == "__main__":
    main()
