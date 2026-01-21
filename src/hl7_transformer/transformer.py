"""Transformation engine for executing HL7 mapping rules."""

from typing import Dict, List, Any

from .parser import parse_mapping_line


def apply_format(values: List[str], fmt: str) -> str:
    """Apply format string to reorder and join values.
    
    Args:
        values: List of source values
        fmt: Python format string (e.g., "{2} {0} {1}")
        
    Returns:
        Formatted string
        
    Example:
        >>> apply_format(["Mark", "Gundogan", "Jr"], "{2} {0} {1}")
        'Jr Mark Gundogan'
    """
    return fmt.format(*values)


def split_if_len(value: str, n: int) -> List[str]:
    """Split value into individual characters if length matches n.
    
    Args:
        value: String value to split
        n: Expected length
        
    Returns:
        List of characters if length matches, otherwise list with single value
    """
    return list(value) if len(value) == n else [value]


def execute_mapping_line(
    spec: Dict[str, Any],
    hl7: Dict[str, str],
    csv_out: Dict[str, str]
) -> List[str]:
    """Execute a single mapping rule and update csv_out.
    
    Args:
        spec: Parsed mapping specification
        hl7: HL7 input data dictionary
        csv_out: Output dictionary to update
        
    Returns:
        List of transformation steps for logging/debugging
    """
    if not spec:
        return []
    
    sources = spec["sources"]
    targets = spec["targets"]
    rules = spec["rules"]
    
    steps = []
    values = [hl7.get(s, "") for s in sources]
    steps.append(f"Sources: {sources} → Values: {values}")
    
    # Apply FORMAT rule
    if "FORMAT" in rules:
        value = apply_format(values, rules["FORMAT"])
        csv_out[targets[0]] = value
        steps.append(f"Applied FORMAT={rules['FORMAT']} → {value}")
        steps.append(f"Set {targets[0]} = {value}")
        return steps
    
    # Apply PREFIX rule
    if "PREFIX" in rules and len(sources) == 1 and len(targets) == 1:
        val = values[0]
        result = f"{rules['PREFIX']}{val}"
        csv_out[targets[0]] = result
        steps.append(f"Applied PREFIX={rules['PREFIX']} → {result}")
        steps.append(f"Set {targets[0]} = {result}")
        return steps
    
    # Apply SUFFIX rule
    if "SUFFIX" in rules and len(sources) == 1 and len(targets) == 1:
        val = values[0]
        result = f"{val}{rules['SUFFIX']}"
        csv_out[targets[0]] = result
        steps.append(f"Applied SUFFIX={rules['SUFFIX']} → {result}")
        steps.append(f"Set {targets[0]} = {result}")
        return steps
    
    # Apply SPLIT_IF_LEN rule
    if "SPLIT_IF_LEN" in rules and len(sources) == 1 and len(targets) >= 2:
        parts = split_if_len(values[0], rules["SPLIT_IF_LEN"])
        steps.append(f"Split '{values[0]}' (len={len(values[0])}) → {parts}")
        for i, t in enumerate(targets):
            csv_out[t] = parts[i] if i < len(parts) else ""
            steps.append(f"Set {t} = {parts[i] if i < len(parts) else ''}")
        return steps
    
    # Default behaviors
    join_char = rules.get("JOIN", " ")
    
    if len(sources) > 1 and len(targets) == 1:
        # Many sources → One target: Join with separator
        result = join_char.join(v for v in values if v)
        csv_out[targets[0]] = result
        steps.append(f"Joined values with '{join_char}' → {result}")
        steps.append(f"Set {targets[0]} = {result}")
    elif len(sources) == 1 and len(targets) > 1:
        # One source → Many targets: Broadcast value
        for t in targets:
            csv_out[t] = values[0]
            steps.append(f"Broadcast {values[0]} → {t}")
    else:
        # Same number: Map positionally
        for v, t in zip(values, targets):
            csv_out[t] = v
            steps.append(f"Set {t} = {v}")
    
    return steps


def process_mappings(
    mapping_lines: List[str],
    hl7_data: Dict[str, str]
) -> tuple[Dict[str, str], List[Dict[str, Any]]]:
    """Process all mapping lines against HL7 data.
    
    Args:
        mapping_lines: List of mapping rule strings
        hl7_data: HL7 input data dictionary
        
    Returns:
        Tuple of (csv_output, execution_log)
    """
    csv_out = {}
    execution_log = []
    
    for line in mapping_lines:
        spec = parse_mapping_line(line)
        if not spec:
            continue
        
        steps = execute_mapping_line(spec, hl7_data, csv_out)
        execution_log.append({
            "rule": line,
            "spec": spec,
            "steps": steps
        })
    
    return csv_out, execution_log

