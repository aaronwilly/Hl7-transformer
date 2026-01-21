"""UI components for Streamlit tabs."""

import json
from typing import Dict, Any

import pandas as pd
import streamlit as st

from ..transformer import process_mappings
from ..parser import parse_mapping_line
from ..code_generator import generate_python_code
from ..config import DEFAULT_MAPPING_RULES, DEFAULT_HL7_DATA, DEFAULT_BATCH_DATA


def initialize_session_state():
    """Initialize Streamlit session state with default values."""
    if "mapping_rules" not in st.session_state:
        st.session_state.mapping_rules = DEFAULT_MAPPING_RULES
    
    if "hl7_data" not in st.session_state:
        st.session_state.hl7_data = DEFAULT_HL7_DATA
    
    if "batch_data" not in st.session_state:
        st.session_state.batch_data = DEFAULT_BATCH_DATA


def render_mapper_tab():
    """Render the main mapper tab."""
    col1, col2 = st.columns([1, 1])
    
    with col1:
        _render_mapping_rules_panel()
    
    with col2:
        hl7_data = _render_hl7_input_panel()
    
    _render_transform_button(hl7_data)


def _render_mapping_rules_panel():
    """Render the mapping rules input panel."""
    st.subheader("Mapping Rules")
    st.markdown("Define your transformation rules (one per line)")
    
    mapping_rules = st.text_area(
        "Mapping Rules",
        value=st.session_state.mapping_rules,
        height=300,
        label_visibility="collapsed",
        help="Format: [source1];[source2],target1,target2 | RULE=value"
    )
    st.session_state.mapping_rules = mapping_rules
    
    st.markdown("**Rule Syntax:**")
    st.code("""[source],target | RULE=value
[src1];[src2],target | FORMAT={1} {0}
[source],tgt1,tgt2 | SPLIT_IF_LEN=2
[source],target | PREFIX=value
[source],target | SUFFIX=value
[src1];[src2],target | JOIN=,""", language="text")
    
    # Validate rules
    parsed_rules = []
    for line in mapping_rules.split("\n"):
        spec = parse_mapping_line(line.strip())
        if spec:
            parsed_rules.append(spec)
    
    if parsed_rules:
        st.success(f"✓ Parsed {len(parsed_rules)} valid rules")
    else:
        st.warning("No valid rules parsed")


def _render_hl7_input_panel() -> Dict[str, Any]:
    """Render the HL7 input data panel."""
    st.subheader("HL7 Input Data")
    st.markdown("Provide HL7 field values as JSON")
    
    hl7_data_str = st.text_area(
        "HL7 Data (JSON)",
        value=st.session_state.hl7_data,
        height=300,
        label_visibility="collapsed",
        help="JSON object with HL7 field names as keys"
    )
    st.session_state.hl7_data = hl7_data_str
    
    try:
        hl7_data = json.loads(hl7_data_str)
        st.success(f"✓ Valid JSON with {len(hl7_data)} fields")
        return hl7_data
    except json.JSONDecodeError as e:
        st.error(f"Invalid JSON: {e}")
        return {}


def _render_transform_button(hl7_data: Dict[str, Any]):
    """Render the transform button and results."""
    if st.button("Transform", type="primary", use_container_width=True):
        mapping_rules = st.session_state.mapping_rules
        parsed_rules = [
            parse_mapping_line(line.strip())
            for line in mapping_rules.split("\n")
            if parse_mapping_line(line.strip())
        ]
        
        if parsed_rules and hl7_data:
            csv_output, execution_log = process_mappings(
                mapping_rules.split("\n"),
                hl7_data
            )
            _render_results(csv_output, execution_log)
        else:
            st.warning("Please provide valid mapping rules and HL7 data")


def _render_results(csv_output: Dict[str, str], execution_log: list):
    """Render transformation results."""
    st.divider()
    st.subheader("Results")
    
    result_col1, result_col2 = st.columns([1, 1])
    
    with result_col1:
        st.markdown("**CSV Output**")
        if csv_output:
            df = pd.DataFrame([csv_output])
            st.dataframe(df, use_container_width=True)
            
            csv_str = df.to_csv(index=False)
            st.download_button(
                "Download CSV",
                csv_str,
                file_name="output.csv",
                mime="text/csv",
                use_container_width=True
            )
            
            st.json(csv_output)
        else:
            st.info("No output generated")
    
    with result_col2:
        st.markdown("**Transformation Log**")
        for log_entry in execution_log:
            with st.expander(f"Rule: {log_entry['rule']}", expanded=False):
                spec = log_entry['spec']
                st.code(
                    f"Sources: {spec['sources']}\n"
                    f"Targets: {spec['targets']}\n"
                    f"Rules: {spec['rules']}",
                    language="python"
                )
                for step in log_entry['steps']:
                    st.text(f"→ {step}")


def render_batch_tab():
    """Render the batch processing tab."""
    st.subheader("Batch Processing")
    st.markdown("Process multiple HL7 records at once")
    
    batch_data_str = st.text_area(
        "Batch HL7 Data (one JSON object per line)",
        value=st.session_state.batch_data,
        height=200,
        help="Each line should be a valid JSON object"
    )
    st.session_state.batch_data = batch_data_str
    
    if st.button("Process Batch", type="primary"):
        _process_batch_data(batch_data_str)


def _process_batch_data(batch_data_str: str):
    """Process batch HL7 data."""
    lines = [l.strip() for l in batch_data_str.split("\n") if l.strip()]
    
    all_results = []
    errors = []
    
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    for idx, line in enumerate(lines):
        try:
            hl7_record = json.loads(line)
            csv_output, _ = process_mappings(
                st.session_state.mapping_rules.split("\n"),
                hl7_record
            )
            all_results.append(csv_output)
            
            progress = (idx + 1) / len(lines)
            progress_bar.progress(progress)
            status_text.text(f"Processing record {idx + 1} of {len(lines)}")
        except json.JSONDecodeError as e:
            errors.append(f"Line {idx + 1}: Invalid JSON - {e}")
        except Exception as e:
            errors.append(f"Line {idx + 1}: Processing error - {e}")
    
    progress_bar.empty()
    status_text.empty()
    
    if all_results:
        st.success(f"Processed {len(all_results)} records successfully")
        
        df = pd.DataFrame(all_results)
        st.dataframe(df, use_container_width=True)
        
        csv_str = df.to_csv(index=False)
        st.download_button(
            "Download Batch CSV",
            csv_str,
            file_name="batch_output.csv",
            mime="text/csv",
            use_container_width=True
        )
    
    if errors:
        st.error("Errors encountered:")
        for error in errors:
            st.text(error)


def render_code_generator_tab():
    """Render the code generator tab."""
    st.subheader("Code Generator")
    st.markdown("Generate standalone Python code for your mapping rules")
    
    if st.button("Generate Code", type="primary"):
        code = generate_python_code(st.session_state.mapping_rules.split("\n"))
        
        st.code(code, language="python")
        
        st.download_button(
            "Download Python Code",
            code,
            file_name="transform_hl7.py",
            mime="text/x-python",
            use_container_width=True
        )
        
        st.divider()
        st.markdown("**Usage Example:**")
        st.code("""from transform_hl7 import transform_hl7_to_csv

hl7_data = {
    "OBR.1.2": "Mark",
    "OBR.1.3": "Gundogan",
    "OBR.1.4": "Jr",
    "PID.3": "90"
}

result = transform_hl7_to_csv(hl7_data)
print(result)""", language="python")


def render_help_tab():
    """Render the help/documentation tab."""
    st.subheader("Mapping DSL Reference")
    
    st.markdown(_get_help_content())


def _get_help_content() -> str:
    """Get help documentation content."""
    return """
    ### Rule Syntax
    
    Basic format: `[source1];[source2],target1,target2 | RULE=value`
    
    ### Supported Transformations
    
    #### 1. FORMAT - Reorder and format multiple sources
    ```
    [OBR.1.2];[OBR.1.3];[OBR.1.4],CSV.10 | FORMAT={2} {0} {1}
    ```
    Takes three sources and reorders them using Python format strings. `{0}` = first source, `{1}` = second, etc.
    
    **Example:** Mark, Gundogan, Jr → "Jr Mark Gundogan"
    
    #### 2. PREFIX - Add prefix to value
    ```
    [PID.3],CSV.1 | PREFIX=IP_
    ```
    Adds a prefix to the source value.
    
    **Example:** 90 → "IP_90"
    
    #### 3. SUFFIX - Add suffix to value
    ```
    [PID.3],CSV.1 | SUFFIX=_END
    ```
    Adds a suffix to the source value.
    
    **Example:** 90 → "90_END"
    
    #### 4. SPLIT_IF_LEN - Split characters into multiple targets
    ```
    [PID.3],CSV.1,CSV.2 | SPLIT_IF_LEN=2
    ```
    If source length matches, splits each character into separate targets.
    
    **Example:** 90 → CSV.1="9", CSV.2="0"
    
    #### 5. JOIN - Custom join separator
    ```
    [OBR.1.2];[OBR.1.3],CSV.10 | JOIN=,
    ```
    Joins multiple sources with custom separator (default is space).
    
    **Example:** Mark, Gundogan → "Mark,Gundogan"
    
    ### Default Behaviors (No Rules)
    
    - **Many sources → One target:** Join with spaces
    - **One source → Many targets:** Broadcast value to all
    - **Same number:** Map positionally
    
    ### Comments
    Lines starting with `#` are ignored.
    
    ### Examples
    
    ```
    # Patient name formatting
    [PID.5.1];[PID.5.2],PatientName | FORMAT={1} {0}
    
    # Medical record number with prefix
    [PID.2],MRN | PREFIX=MRN-
    
    # Split account number
    [PID.18],Account1,Account2 | SPLIT_IF_LEN=2
    
    # Simple field copy
    [OBR.4],TestCode
    ```
    """

