import base64

NAME = 'Base64 Tool'
SPEC = ('Encode|Decode', 'tUTF-8 text or Base64')


def process(mode, source):
    if mode=="Encode":
        return base64.b64encode(source.encode()).decode()
    return base64.b64decode("".join(source.split()),validate=True).decode()
