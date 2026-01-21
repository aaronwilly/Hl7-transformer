"""Code generator for creating standalone Python transformation functions."""

from typing import List

from .parser import parse_mapping_line


def generate_python_code(mapping_lines: List[str]) -> str:
    """Generate standalone Python code for the given mapping rules.
    
    Args:
        mapping_lines: List of mapping rule strings
        
    Returns:
        Complete Python code as a string
    """
    code_lines = [
        "def transform_hl7_to_csv(hl7_data):",
        "    \"\"\"Auto-generated transformation function.\"\"\"",
        "    csv_out = {}",
        ""
    ]
    
    for line in mapping_lines:
        spec = parse_mapping_line(line)
        if not spec:
            continue
        
        sources = spec["sources"]
        targets = spec["targets"]
        rules = spec["rules"]
        
        code_lines.append(f"    # Rule: {line}")
        
        value_assignments = [f"hl7_data.get('{s}', '')" for s in sources]
        
        if "FORMAT" in rules:
            fmt = rules["FORMAT"]
            code_lines.append(
                f"    csv_out['{targets[0]}'] = '{fmt}'.format({', '.join(value_assignments)})"
            )
        elif "PREFIX" in rules and len(sources) == 1 and len(targets) == 1:
            code_lines.append(
                f"    csv_out['{targets[0]}'] = '{rules['PREFIX']}' + {value_assignments[0]}"
            )
        elif "SUFFIX" in rules and len(sources) == 1 and len(targets) == 1:
            code_lines.append(
                f"    csv_out['{targets[0]}'] = {value_assignments[0]} + '{rules['SUFFIX']}'"
            )
        elif "SPLIT_IF_LEN" in rules and len(sources) == 1:
            n = rules["SPLIT_IF_LEN"]
            code_lines.append(f"    _val = {value_assignments[0]}")
            code_lines.append(f"    _parts = list(_val) if len(_val) == {n} else [_val]")
            for i, t in enumerate(targets):
                code_lines.append(
                    f"    csv_out['{t}'] = _parts[{i}] if {i} < len(_parts) else ''"
                )
        else:
            join_char = rules.get("JOIN", " ")
            if len(sources) > 1 and len(targets) == 1:
                code_lines.append(
                    f"    csv_out['{targets[0]}'] = '{join_char}'.join(v for v in "
                    f"[{', '.join(value_assignments)}] if v)"
                )
            elif len(sources) == 1 and len(targets) > 1:
                for t in targets:
                    code_lines.append(f"    csv_out['{t}'] = {value_assignments[0]}")
            else:
                for v_assign, t in zip(value_assignments, targets):
                    code_lines.append(f"    csv_out['{t}'] = {v_assign}")
        
        code_lines.append("")
    
    code_lines.append("    return csv_out")
    
    return "\n".join(code_lines)

