"""Reusable minimal OpenXML (.xlsx) workbook writer with styles and formulas."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape
import zipfile


def col_letter(idx: int) -> str:
    """Convert 1-based column index to Excel column letters (1 -> A, 27 -> AA)."""
    letters: list[str] = []
    while idx > 0:
        idx, rem = divmod(idx - 1, 26)
        letters.append(chr(65 + rem))
    return "".join(reversed(letters))


@dataclass
class FormulaCell:
    """Represents an Excel formula cell with an optional precomputed cached value."""

    formula: str
    cached_value: float | int | str | None = None
    style: int = 0


@dataclass
class StyledCell:
    """Represents a literal cell with an explicit style index."""

    value: Any
    style: int = 0


# Style indices defined in _STYLES_XML:
STYLE_DEFAULT = 0
STYLE_HEADER = 1
STYLE_TITLE = 2
STYLE_SUBTITLE = 3
STYLE_INT = 4
STYLE_DEC2 = 5
STYLE_PCT = 6
STYLE_CURRENCY_INR = 7
STYLE_CURRENCY_GBP = 8
STYLE_KPI_LABEL = 9
STYLE_KPI_VALUE_INT = 10
STYLE_KPI_VALUE_PCT = 11
STYLE_KPI_VALUE_DEC = 12

_CONTENT_TYPES_TEMPLATE = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
  <Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>
  {sheet_overrides}
</Types>
"""

_ROOT_RELS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
</Relationships>
"""

_STYLES_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <numFmts count="5">
    <numFmt numFmtId="164" formatCode="#,##0"/>
    <numFmt numFmtId="165" formatCode="#,##0.00"/>
    <numFmt numFmtId="166" formatCode="0.0%"/>
    <numFmt numFmtId="167" formatCode="[$₹-4009]#,##0"/>
    <numFmt numFmtId="168" formatCode="[$£-809]#,##0.00"/>
  </numFmts>
  <fonts count="5">
    <font><sz val="10"/><name val="Calibri"/></font>
    <font><b/><sz val="10"/><color rgb="FFFFFFFF"/><name val="Calibri"/></font>
    <font><b/><sz val="14"/><color rgb="FF1E3A5F"/><name val="Calibri"/></font>
    <font><i/><sz val="10"/><color rgb="FF4B5563"/><name val="Calibri"/></font>
    <font><b/><sz val="10"/><color rgb="FF111827"/><name val="Calibri"/></font>
  </fonts>
  <fills count="5">
    <fill><patternFill patternType="none"/></fill>
    <fill><patternFill patternType="gray125"/></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FF1E3A5F"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFF3F4F6"/></patternFill></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FFEFF6FF"/></patternFill></fill>
  </fills>
  <borders count="2">
    <border><left/><right/><top/><bottom/><diagonal/></border>
    <border>
      <left style="thin"><color rgb="FFD1D5DB"/></left>
      <right style="thin"><color rgb="FFD1D5DB"/></right>
      <top style="thin"><color rgb="FFD1D5DB"/></top>
      <bottom style="thin"><color rgb="FFD1D5DB"/></bottom>
    </border>
  </borders>
  <cellStyleXfs count="1">
    <xf numFmtId="0" fontId="0" fillId="0" borderId="0"/>
  </cellStyleXfs>
  <cellXfs count="13">
    <xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>
    <xf numFmtId="0" fontId="1" fillId="2" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment vertical="center"/></xf>
    <xf numFmtId="0" fontId="2" fillId="0" borderId="0" xfId="0" applyFont="1"/>
    <xf numFmtId="0" fontId="3" fillId="0" borderId="0" xfId="0" applyFont="1"/>
    <xf numFmtId="164" fontId="0" fillId="0" borderId="1" xfId="0" applyNumberFormat="1" applyBorder="1"/>
    <xf numFmtId="165" fontId="0" fillId="0" borderId="1" xfId="0" applyNumberFormat="1" applyBorder="1"/>
    <xf numFmtId="166" fontId="0" fillId="0" borderId="1" xfId="0" applyNumberFormat="1" applyBorder="1"/>
    <xf numFmtId="167" fontId="0" fillId="0" borderId="1" xfId="0" applyNumberFormat="1" applyBorder="1"/>
    <xf numFmtId="168" fontId="0" fillId="0" borderId="1" xfId="0" applyNumberFormat="1" applyBorder="1"/>
    <xf numFmtId="0" fontId="4" fillId="3" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1"/>
    <xf numFmtId="164" fontId="4" fillId="4" borderId="1" xfId="0" applyNumberFormat="1" applyFont="1" applyFill="1" applyBorder="1"/>
    <xf numFmtId="166" fontId="4" fillId="4" borderId="1" xfId="0" applyNumberFormat="1" applyFont="1" applyFill="1" applyBorder="1"/>
    <xf numFmtId="165" fontId="4" fillId="4" borderId="1" xfId="0" applyNumberFormat="1" applyFont="1" applyFill="1" applyBorder="1"/>
  </cellXfs>
</styleSheet>
"""


def _render_cell(ref: str, item: Any) -> str:
    style = 0
    if isinstance(item, FormulaCell):
        style = item.style
        formula_xml = f"<f>{escape(item.formula)}</f>"
        if item.cached_value is not None:
            if isinstance(item.cached_value, (int, float)):
                return f'<c r="{ref}" s="{style}">{formula_xml}<v>{item.cached_value}</v></c>'
            return f'<c r="{ref}" s="{style}" t="str">{formula_xml}<v>{escape(str(item.cached_value))}</v></c>'
        return f'<c r="{ref}" s="{style}">{formula_xml}</c>'

    if isinstance(item, StyledCell):
        style = item.style
        val = item.value
    else:
        val = item

    if val is None or val == "":
        return f'<c r="{ref}" s="{style}"/>' if style else ""
    if isinstance(val, bool):
        return f'<c r="{ref}" s="{style}" t="b"><v>{1 if val else 0}</v></c>'
    if isinstance(val, (int, float)):
        return f'<c r="{ref}" s="{style}"><v>{val}</v></c>'
    return f'<c r="{ref}" s="{style}" t="inlineStr"><is><t>{escape(str(val))}</t></is></c>'


def _render_sheet_xml(rows: list[list[Any]], col_widths: list[float] | None = None, freeze_row: int | None = None) -> str:
    cols_xml = ""
    if col_widths:
        col_defs = "".join(
            f'<col min="{i}" max="{i}" width="{w:.1f}" customWidth="1"/>'
            for i, w in enumerate(col_widths, start=1)
        )
        cols_xml = f"<cols>{col_defs}</cols>"

    views_xml = ""
    if freeze_row:
        views_xml = (
            "<sheetViews><sheetView workbookViewId=\"0\">"
            f'<pane ySplit="{freeze_row}" topLeftCell="A{freeze_row + 1}" activePane="bottomLeft" state="frozen"/>'
            "</sheetView></sheetViews>"
        )

    row_xml_parts: list[str] = []
    for r_idx, row in enumerate(rows, start=1):
        cells = []
        for c_idx, item in enumerate(row, start=1):
            cell_xml = _render_cell(f"{col_letter(c_idx)}{r_idx}", item)
            if cell_xml:
                cells.append(cell_xml)
        row_xml_parts.append(f'<row r="{r_idx}">{"".join(cells)}</row>')

    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        f"{views_xml}{cols_xml}<sheetData>{''.join(row_xml_parts)}</sheetData>"
        "</worksheet>"
    )


def write_xlsx(
    output_path: str | Path,
    sheets: list[dict[str, Any]],
) -> Path:
    """Write a multi-sheet .xlsx workbook.

    Each item in `sheets` accepts:
      - name: str
      - rows: list[list[Any]]
      - col_widths: optional list[float]
      - freeze_row: optional int
    """
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    sheet_overrides = "\n  ".join(
        f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        for i in range(1, len(sheets) + 1)
    )
    content_types = _CONTENT_TYPES_TEMPLATE.format(sheet_overrides=sheet_overrides)

    sheet_tags = "\n    ".join(
        f'<sheet name="{escape(s["name"][:31])}" sheetId="{i}" r:id="rId{i}"/>'
        for i, s in enumerate(sheets, start=1)
    )
    workbook_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">\n'
        f"  <sheets>\n    {sheet_tags}\n  </sheets>\n"
        '  <calcPr calcId="191029" fullCalcOnLoad="1"/>\n'
        "</workbook>\n"
    )

    wb_rels_tags = "\n  ".join(
        f'<Relationship Id="rId{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{i}.xml"/>'
        for i in range(1, len(sheets) + 1)
    )
    styles_rel_id = len(sheets) + 1
    wb_rels_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
        f"  {wb_rels_tags}\n"
        f'  <Relationship Id="rId{styles_rel_id}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>\n'
        "</Relationships>\n"
    )

    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", _ROOT_RELS)
        zf.writestr("xl/workbook.xml", workbook_xml)
        zf.writestr("xl/_rels/workbook.xml.rels", wb_rels_xml)
        zf.writestr("xl/styles.xml", _STYLES_XML)
        for i, s in enumerate(sheets, start=1):
            xml = _render_sheet_xml(
                s["rows"],
                col_widths=s.get("col_widths"),
                freeze_row=s.get("freeze_row"),
            )
            zf.writestr(f"xl/worksheets/sheet{i}.xml", xml)

    return out
