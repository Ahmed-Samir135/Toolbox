import csv
import io
import re

NAME = 'SQL Generator'
SPEC = ('', 'eTable name', 'tCSV with column names • generates SQL with text values')


def sql(table, data):
    rows = list(csv.reader(io.StringIO(data), strict=True))
    if len(rows)<2:
        raise ValueError("Include a CSV header and at least one row")
    cols = rows.pop(0)
    if not cols or len(set(cols)) != len(cols) or not all(re.fullmatch("[A-Za-z_][A-Za-z_0-9]*", n) for n in [table,*cols]):
        raise ValueError("Use simple table and unique column names")
    lines = []
    for i,row in enumerate(rows,2):
        if len(row)!=len(cols):
            raise ValueError(f"Wrong column count in record {i}")
        values = ", ".join("'" + v.replace("'","''") + "'" for v in row)
        lines.append(f"INSERT INTO {table} ({', '.join(cols)}) VALUES ({values});")
    return "\n".join(lines)


def process(mode, table, data):
    return sql(table.strip(),data)
