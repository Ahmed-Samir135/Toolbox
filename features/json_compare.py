import json
from .common import differences

NAME = 'JSON Compare'
SPEC = ('', 'tOriginal JSON', 'tUpdated JSON')


def process(mode, original, updated):
    return "\n".join(differences(json.loads(original),json.loads(updated))) or "No differences"
