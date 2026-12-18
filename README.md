# Integration Developer Toolbox

A Windows desktop app with 13 tools for working with API requests, payloads, logs, and spreadsheets. Built with Python and Tkinter. No third-party packages are required.

![JSON Formatter in light mode showing an order before and after indentation](screenshots/json-formatter.png)

## Run on Windows

Use Python 3 with Tkinter. The app has been tested with WinPython 3.13.18. From PowerShell, run the following commands.

```powershell
git clone https://github.com/Ahmed-Samir135/Toolbox.git
cd Toolbox
python toolbox.py
```

If Python isn't on your PATH, run `& "C:\path\to\python.exe" toolbox.py` with your actual interpreter path. The included [Launch.cmd](Launch.cmd) looks for a specific WinPython folder layout. Adjust its paths if your copy lives elsewhere.

## Compare two API responses

1. Select **JSON Compare** and paste the original and updated responses into their respective editors.
2. Press **Ctrl + Enter** or click **Process**.
3. Review the paths in the output. A tilde (`~`) marks a changed value, `+` an addition, and `-` a removal. Array positions start at zero.
4. Select **Copy output** to share the differences.

![JSON Compare in dark mode showing two changes to an order](screenshots/json-compare.png)

Drag the divider to resize the editors. Switch themes at the bottom of the sidebar.

## Tools

| Tool | What it does |
| --- | --- |
| JSON Formatter | Indents or compacts JSON. |
| JSON Compare | Compares nested fields and array elements by position. |
| XML Converter | Converts XML to a JSON tree and converts that tree back to XML. |
| API Tester | Sends GET, HEAD, POST, PUT, PATCH, or DELETE requests with optional JSON headers. |
| Log Analyzer | Filters lines by text or transaction ID and counts log levels. |
| Base64 Tool | Encodes and decodes UTF-8 text. |
| JWT Decoder | Displays the header and payload without verifying the signature. |
| SQL Generator | Turns CSV with column headers into INSERT statements with quoted text values. |
| Excel Compare | Compares worksheet names, cell values, and formulas in .xlsx files. Formatting is ignored. |
| UUID Generator | Generates up to 10,000 random UUIDs at a time. |
| Data Masking | Replaces values for matching JSON keys throughout nested objects and arrays. |
| Screenshot | Choose Rectangle or Full screen and click New snip. Drag to select on the primary Windows display. Esc cancels. Copy the preview to the clipboard or save a full-resolution PNG. |
| Timestamp | Converts Unix seconds, milliseconds, or ISO 8601 timestamps to UTC and local time. |

**Data handling.** The API Tester sends requests to the URL you enter. Check the destination and headers before sending. Other tools process inputs locally. Review masked output before sharing it, since only the keys you specify are masked.

## Development

[toolbox.py](toolbox.py) contains the shared interface. Each tool has its own module in [features](features/), registered in [features/__init__.py](features/__init__.py).

Run `python smoke_test.py` from the project folder to test all 13 tools and the GUI. The tests require a graphical desktop and use a temporary local HTTP server.

See the [changelog](CHANGELOG.md) for project history.
