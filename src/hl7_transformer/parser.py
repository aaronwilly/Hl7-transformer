"""Parser for HL7 mapping rules."""

from typing import Dict, Any, Optional


def parse_mapping_line(line: str) -> Optional[Dict[str, Any]]:
    """Parse a mapping line into sources, targets, and rules.
    
    Format: [source1];[source2],target1,target2 | RULE=value
    
    Example:
        "[OBR.1.2];[OBR.1.3];[OBR.1.4],CSV.10 | FORMAT={2} {0} {1}"
    
    Args:
        line: The mapping rule line to parse
        
    Returns:
        Dictionary with keys: sources, targets, rules, original_line
        Returns None if line is empty, a comment, or invalid
    """
    if not line or line.strip().startswith("#"):
        return None
    
    parts = [p.strip() for p in line.split("|")]
    mapping = parts[0]
    hints = parts[1:] if len(parts) > 1 else []
    
    if "," not in mapping:
        return None
    
    lhs, rhs = [x.strip() for x in mapping.split(",", 1)]
    sources = [s.strip("[] ").strip() for s in lhs.split(";") if s.strip()]
    targets = [t.strip() for t in rhs.split(",") if t.strip()]
    
    rules = _parse_rules(hints)
    
    return {
        "sources": sources,
        "targets": targets,
        "rules": rules,
        "original_line": line
    }


def _parse_rules(hints: list[str]) -> Dict[str, Any]:
    """Parse transformation rules from hint strings.
    
    Args:
        hints: List of rule strings in format "RULE=value"
        
    Returns:
        Dictionary of parsed rules
    """
    rules = {}
    for h in hints:
        h = h.strip()
        if h.startswith("FORMAT="):
            rules["FORMAT"] = h.replace("FORMAT=", "", 1).strip()
        elif h.startswith("PREFIX="):
            rules["PREFIX"] = h.replace("PREFIX=", "", 1).strip()
        elif h.startswith("SUFFIX="):
            rules["SUFFIX"] = h.replace("SUFFIX=", "", 1).strip()
        elif h.startswith("SPLIT_IF_LEN="):
            try:
                rules["SPLIT_IF_LEN"] = int(h.replace("SPLIT_IF_LEN=", "", 1).strip())
            except ValueError:
                pass  # Skip invalid integer
        elif h.startswith("JOIN="):
            rules["JOIN"] = h.replace("JOIN=", "", 1).strip()
    
    return rules

