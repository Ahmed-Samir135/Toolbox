# Sidebar order. SPEC contains the mode list followed by field labels.
# Prefix each label with e (entry), t (text editor) or f (file path).
from . import (
    json_formatter,
    json_compare,
    xml_converter,
    api_tester,
    log_analyzer,
    base64_tool,
    jwt_decoder,
    sql_generator,
    excel_compare,
    uuid_generator,
    data_masking,
    timestamp,
    screenshot,
)

MODULES = (
    json_formatter,
    json_compare,
    xml_converter,
    api_tester,
    log_analyzer,
    base64_tool,
    jwt_decoder,
    sql_generator,
    excel_compare,
    uuid_generator,
    data_masking,
    timestamp,
    screenshot,
)
FEATURES = {module.NAME: module for module in MODULES}
TOOLS = {name: module.SPEC for name, module in FEATURES.items()}
defaults = {name: module.DEFAULT for name, module in FEATURES.items() if hasattr(module, "DEFAULT")}


def process(tool, mode, fields):
    return FEATURES[tool].process(mode, *fields)
