"""Configuration and constants for HL7 Transformer."""

# Default mapping rules
DEFAULT_MAPPING_RULES = """[OBR.1.2];[OBR.1.3];[OBR.1.4],CSV.10 | FORMAT={2} {0} {1}
[PID.3],CSV.1 | PREFIX=IP_
[PID.3],CSV.1,CSV.2 | SPLIT_IF_LEN=2"""

# Default HL7 sample data
DEFAULT_HL7_DATA = """{
    "OBR.1.2": "Mark",
    "OBR.1.3": "Gundogan",
    "OBR.1.4": "Jr",
    "PID.3": "90"
}"""

# Default batch data
DEFAULT_BATCH_DATA = """{"OBR.1.2": "Mark", "OBR.1.3": "Yan", "OBR.1.4": "Jr", "PID.3": "90"}
{"OBR.1.2": "Alice", "OBR.1.3": "Smith", "OBR.1.4": "Dr", "PID.3": "45"}
{"OBR.1.2": "Bob", "OBR.1.3": "Jones", "PID.3": "12"}"""

# Supported transformation rules
SUPPORTED_RULES = {
    "FORMAT": "Reorder and format multiple sources",
    "PREFIX": "Add prefix to value",
    "SUFFIX": "Add suffix to value",
    "SPLIT_IF_LEN": "Split characters into multiple targets",
    "JOIN": "Join multiple sources with custom separator",
}

# Streamlit page config
PAGE_TITLE = "HL7 Field Mapper"
PAGE_LAYOUT = "wide"

