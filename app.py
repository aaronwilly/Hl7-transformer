"""Main Streamlit application entry point."""

import streamlit as st

from src.hl7_transformer.config import PAGE_TITLE, PAGE_LAYOUT
from src.hl7_transformer.ui.components import (
    initialize_session_state,
    render_mapper_tab,
    render_batch_tab,
    render_code_generator_tab,
    render_help_tab,
)


def main():
    """Main application entry point."""
    st.set_page_config(page_title=PAGE_TITLE, layout=PAGE_LAYOUT)
    
    st.title(PAGE_TITLE)
    st.markdown("Transform HL7 fields to CSV columns using declarative mapping rules")
    
    initialize_session_state()
    
    tab1, tab2, tab3, tab4 = st.tabs([
        "Mapper",
        "Batch Processing",
        "Code Generator",
        "Help"
    ])
    
    with tab1:
        render_mapper_tab()
    
    with tab2:
        render_batch_tab()
    
    with tab3:
        render_code_generator_tab()
    
    with tab4:
        render_help_tab()


if __name__ == "__main__":
    main()
