import base64
import json
from .common import pretty

NAME = 'JWT Decoder'
SPEC = ('', 'tJWT • read claims only, signature not verified')


def process(mode, token):
    header,payload,_ = token.strip().split(".")
    def decode(s):
        return json.loads(base64.urlsafe_b64decode(s+"="*(-len(s)%4)))
    return "Signature NOT verified\n"+pretty(dict(header=decode(header),payload=decode(payload)))
