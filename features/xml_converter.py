import json
from xml.etree import ElementTree as ET
from .common import pretty

NAME = 'XML Converter'
SPEC = ('XML → JSON|JSON → XML', 'tXML or JSON produced by this converter')


def xml_node(e):
    return dict(tag=e.tag, attributes=e.attrib, text=e.text,
                children=[xml_node(c) for c in e], tail=e.tail)


def element(d):
    e = ET.Element(d["tag"], d.get("attributes", {}))
    e.text, e.tail = d.get("text"), d.get("tail")
    e.extend(element(c) for c in d.get("children", []))
    return e


def process(mode, source):
    if mode=="XML → JSON":
        return pretty(xml_node(ET.fromstring(source)))
    s = ET.tostring(element(json.loads(source)),encoding="unicode")
    ET.fromstring(s)
    return s
