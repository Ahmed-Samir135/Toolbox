import posixpath
import zipfile
from xml.etree import ElementTree as ET
from .common import differences

NAME = 'Excel Compare'
SPEC = ('', 'fOriginal .xlsx', 'fUpdated .xlsx • values and formulas only')


def workbook(path):
    cells = {}
    with zipfile.ZipFile(path.strip()) as z:
        if sum(i.file_size for i in z.infolist()) > 80000000:
            raise ValueError("Workbook exceeds 80 MB uncompressed")
        def read(name):
            return ET.fromstring(z.read(name))
        def rich(node):
            return "".join(t.text or "" for t in node.iterfind(".//{*}t"))
        shared = [rich(i) for i in read("xl/sharedStrings.xml")] if "xl/sharedStrings.xml" in z.namelist() else []
        links = {r.get("Id"):r.get("Target") for r in read("xl/_rels/workbook.xml.rels")}
        for sheet in read("xl/workbook.xml").findall(".//{*}sheet"):
            rid = next(v for k,v in sheet.items() if k.endswith("}id"))
            name = sheet.get("name")
            cells[name] = {}
            root = read(posixpath.normpath(posixpath.join("xl", links[rid])).lstrip("/"))
            for c in root.findall(".//{*}sheetData/{*}row/{*}c"):
                kind, v = c.get("t","n"), c.findtext("{*}v")
                if kind == "inlineStr":
                    kind, v = "str", rich(c)
                elif kind == "s":
                    kind, v = "str", shared[int(v)]
                elif kind == "n" and v is not None:
                    v = float(v) if any(x in v for x in ".eE") else int(v)
                f = c.find("{*}f")
                if v is not None or f is not None:
                    cells[name][c.get("r")] = [kind,v,f.text or f.attrib if f is not None else None]
    return cells


def process(mode, original, updated):
    return "\n".join(differences(workbook(original),workbook(updated))) or "No differences"
