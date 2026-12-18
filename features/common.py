import json


def pretty(x):
    return json.dumps(x, ensure_ascii=False, indent=2, allow_nan=False)


def differences(a, b, path="$"):
    if type(a) is type(b) and isinstance(a, (dict, list)):
        if isinstance(a, list):
            a, b = dict(enumerate(a)), dict(enumerate(b))
        for k in dict.fromkeys([*a, *b]):
            p = f"{path}[{json.dumps(k)}]"
            if k not in a:
                yield f"+ {p}  {pretty(b[k])}"
            elif k not in b:
                yield f"- {p}  {pretty(a[k])}"
            else:
                yield from differences(a[k], b[k], p)
    elif type(a) is not type(b) or a != b:
        yield f"~ {path}  {pretty(a)} → {pretty(b)}"
