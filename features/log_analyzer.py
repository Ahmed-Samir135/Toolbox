import re

NAME = 'Log Analyzer'
SPEC = ('', 'eFilter by text or transaction ID (optional)', 'tLog lines')


def process(mode, query, log):
    lines = [line for line in log.splitlines() if query.casefold() in line.casefold()]
    counts = {k:sum(bool(re.search(r"\b"+k+r"\b",line,re.I)) for line in lines)
              for k in ["ERROR","WARN(?:ING)?","INFO","DEBUG","FATAL","EXCEPTION"]}
    summary = "   ".join(f"{k.split('(')[0]} {v}" for k,v in counts.items())
    return f"{len(lines)} lines   {summary}\n\n"+"\n".join(lines)
