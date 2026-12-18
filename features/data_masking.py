import json
from .common import pretty

NAME = 'Data Masking'
SPEC = ('', 'eExact JSON keys to mask, separated by commas', 'tJSON input')
DEFAULT = 'password, token, email, phone, authorization, api_key'


def mask(x, keys):
    if isinstance(x,dict):
        return {k:"***" if k.casefold() in keys else mask(v,keys) for k,v in x.items()}
    if isinstance(x,list):
        return [mask(v,keys) for v in x]
    return x


def process(mode, names, source):
    keys={k.strip().casefold() for k in names.split(",") if k.strip()}
    if not keys:
        raise ValueError("Specify at least one key")
    return pretty(mask(json.loads(source),keys))
