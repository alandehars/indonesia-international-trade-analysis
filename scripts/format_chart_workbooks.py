"""Label generated PowerPoint chart workbooks while preserving their data ranges."""

import json
import posixpath
import sys
from io import BytesIO
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile


SPREADSHEET = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
CHART = "http://schemas.openxmlformats.org/drawingml/2006/chart"
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
ET.register_namespace("x", SPREADSHEET)


def cell_tag(name):
    return f"{{{SPREADSHEET}}}{name}"


def related_part(archive, part, rid):
    folder, name = posixpath.split(part)
    rels = ET.fromstring(archive.read(posixpath.join(folder, "_rels", name + ".rels")))
    target, = (node.attrib["Target"] for node in rels if node.attrib["Id"] == rid)
    if target.startswith("/"):
        return target.lstrip("/")
    return posixpath.normpath(posixpath.join(folder, target))


def workbook_part(deck, slide):
    slide_part = f"ppt/slides/slide{slide}.xml"
    slide_xml = ET.fromstring(deck.read(slide_part))
    chart_node, = slide_xml.iter(f"{{{CHART}}}chart")
    chart_part = related_part(deck, slide_part, chart_node.attrib[f"{{{REL}}}id"])
    chart_xml = ET.fromstring(deck.read(chart_part))
    data_node, = chart_xml.iter(f"{{{CHART}}}externalData")
    return related_part(deck, chart_part, data_node.attrib[f"{{{REL}}}id"])


def label_cell(reference, label):
    cell = ET.Element(cell_tag("c"), {"r": reference, "t": "inlineStr"})
    inline = ET.SubElement(cell, cell_tag("is"))
    ET.SubElement(inline, cell_tag("t")).text = label
    return cell


def decorate_workbook(content, font, category, source):
    work = BytesIO()
    style_part = "xl/styles.xml"
    sheet_part = "xl/worksheets/sheet1.xml"
    with ZipFile(BytesIO(content)) as original, ZipFile(work, "w", compression=ZIP_DEFLATED) as output:
        styles = ET.fromstring(original.read(style_part))
        for font_node in styles.find(cell_tag("fonts")):
            name_node = font_node.find(cell_tag("name"))
            if name_node is None:
                name_node = ET.SubElement(font_node, cell_tag("name"))
            name_node.set("val", font)

        sheet = ET.fromstring(original.read(sheet_part))
        data = sheet.find(cell_tag("sheetData"))
        header = data.find(cell_tag("row"))
        if not any(c.get("r") == "A1" for c in header):
            header.insert(0, label_cell("A1", category))
        row_number = int(data[-1].attrib["r"]) + 2
        note = ET.SubElement(data, cell_tag("row"), {"r": str(row_number)})
        note.append(label_cell(f"A{row_number}", source))

        updated = {style_part: styles, sheet_part: sheet}
        for name in original.namelist():
            output.writestr(name, ET.tostring(updated[name], encoding="utf-8", xml_declaration=True)
                            if name in updated else original.read(name))
    return work.getvalue()


def main():
    candidate, output_path, font, category = sys.argv[1:]
    sources = json.load(sys.stdin)
    with ZipFile(candidate) as original, ZipFile(output_path, "w", compression=ZIP_DEFLATED) as output:
        edits = {workbook_part(original, slide): source for slide, source in sources.items()}
        for name in original.namelist():
            content = original.read(name)
            if name in edits:
                content = decorate_workbook(content, font, category, edits[name])
            output.writestr(name, content)


if __name__ == "__main__":
    main()
