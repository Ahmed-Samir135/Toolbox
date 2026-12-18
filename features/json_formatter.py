import json
from .common import pretty

NAME = 'JSON Formatter'
SPEC = ('Indent|Compact', 'tJSON input')


def process(mode, source):
    x = json.loads(source)
    return pretty(x) if mode=="Indent" else json.dumps(x,ensure_ascii=False,separators=(",",":"),allow_nan=False)
