from datetime import datetime, timezone

NAME = 'Timestamp'
SPEC = ('Current time|Seconds|Milliseconds|ISO 8601', 'eTime to convert • select the input format above')


def process(mode, source):
    if mode=="Current time":
        d=datetime.now(timezone.utc)
    elif mode=="ISO 8601":
        d=datetime.fromisoformat(source.strip())
        if d.tzinfo is None:
            raise ValueError("Include a UTC offset or Z")
    else:
        d=datetime.fromtimestamp(float(source)/(1000 if mode=="Milliseconds" else 1),timezone.utc)
    return f"UTC      {d.astimezone(timezone.utc).isoformat()}\nLocal    {d.astimezone().isoformat()}\nSeconds  {d.timestamp()}\nMillis   {round(d.timestamp()*1000)}"
