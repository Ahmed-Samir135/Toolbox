import uuid

NAME = 'UUID Generator'
SPEC = ('', 'eNumber of random UUIDs (1–10000)')
DEFAULT = '1'


def process(mode, count):
    n=int(count)
    if not 1<=n<=10000:
        raise ValueError("Enter 1 to 10000")
    return "\n".join(str(uuid.uuid4()) for _ in range(n))
