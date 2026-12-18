import json
import re
import time
from urllib import request, error

NAME = 'API Tester'
SPEC = ('GET|HEAD|POST|PUT|PATCH|DELETE', 'eEndpoint URL', 'tHeaders as JSON', 'tBody • ignored for GET and HEAD')


class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def api(method, url, headers, body):
    if not re.match(r"^https?://", url, re.I):
        raise ValueError("Enter an HTTP or HTTPS URL")
    h = json.loads(headers or "{}")
    if not isinstance(h,dict) or not all(isinstance(v,str) for v in h.values()):
        raise ValueError("Headers must be a JSON object of strings")
    data = body.encode() if body and method not in ("GET","HEAD") else None
    req = request.Request(url,data,h,method=method)
    start = time.monotonic()
    try:
        response = request.build_opener(NoRedirect).open(req,timeout=15)
    except error.HTTPError as exc:
        response = exc
    with response as r:
        raw = r.read(1000001)
        s = raw[:1000000].decode(r.headers.get_content_charset() or "utf-8","replace")
        if len(raw)>1000000:
            s += "\n[Truncated at 1 MB]"
        return f"HTTP {r.status} {r.reason}   ·   {(time.monotonic()-start)*1000:.0f} ms\n{r.headers}\n{s}"


def process(mode, url, headers, body):
    return api(mode,url.strip(),headers.strip(),body)
