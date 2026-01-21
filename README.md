# HL7 Field Mapper

A Streamlit web application for transforming HL7 fields to CSV columns using declarative mapping rules.

## Summary

### Overview
The HL7 Field Mapper is a web-based tool that transforms HL7 healthcare data into CSV format using simple declarative mapping rules. The application provides an intuitive interface with four main tabs for different transformation workflows.

### Tab 1: Mapper
**Purpose**: Interactive single-record transformation  
**Features**:
- Define mapping rules using a simple DSL syntax
- Input HL7 data as JSON
- Real-time rule validation
- View transformation results and execution logs
- Download results as CSV

**Use Case**: Test and validate mapping rules with sample data before batch processing.

### Tab 2: Batch Processing
**Purpose**: Process multiple HL7 records at once  
**Features**:
- Process multiple JSON records (one per line)
- Progress indicator for large batches
- Error handling per record (continues on errors)
- Combined CSV output for all records
- Download batch results

**Use Case**: Transform large datasets or multiple patient records efficiently.

### Tab 3: Code Generator
**Purpose**: Generate standalone Python code  
**Features**:
- Converts mapping rules into executable Python functions
- Standalone code (no dependencies on the app)
- Ready for integration into other systems
- Download generated code

**Use Case**: Deploy transformations in production environments or integrate into existing systems.

### Tab 4: Help
**Purpose**: Documentation and reference  
**Features**:
- Complete DSL syntax reference
- Examples for all transformation rules
- Rule syntax guide
- Usage examples

**Use Case**: Learn the mapping language or reference transformation syntax.

## Features

- **Interactive Mapping Interface**: Define transformation rules using a simple DSL
- **Batch Processing**: Process multiple HL7 records at once
- **Code Generator**: Generate standalone Python code from your mapping rules
- **Real-time Validation**: See transformation results and execution logs instantly

## Requirements

- Python >= 3.11
- `uv` package manager (recommended) or `pip`

## Installation

### Option 1: Using `uv` (Recommended)

If you don't have `uv` installed, install it first:

**Windows (PowerShell):**
```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

**macOS/Linux:**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Then install the project dependencies:

```bash
uv sync
```

### Option 2: Using `pip`

```bash
pip install streamlit>=1.51.0 pandas>=2.0.0
```

Or install from the project:

```bash
pip install -e .
```

## Running the Application

### With `uv`:

```bash
uv run streamlit run app.py
```

### With `pip`:

```bash
streamlit run app.py
```

The application will start and open in your default web browser at `http://localhost:8501`.

## Usage

1. **Mapper Tab**: Define your mapping rules and test them with sample HL7 data
2. **Batch Processing Tab**: Process multiple HL7 records in JSON format (one per line)
3. **Code Generator Tab**: Generate standalone Python code from your mapping rules
4. **Help Tab**: View the complete DSL reference and examples

## Mapping Rule Syntax

Basic format: `[source1];[source2],target1,target2 | RULE=value`

### Supported Rules

- **FORMAT**: Reorder and format multiple sources using Python format strings
- **PREFIX**: Add a prefix to the source value
- **SUFFIX**: Add a suffix to the source value
- **SPLIT_IF_LEN**: Split characters into multiple targets when length matches
- **JOIN**: Join multiple sources with a custom separator

See the Help tab in the application for detailed examples and syntax.

## Project Structure

```
Hl7-transformer-3/
├── app.py                          # Streamlit application entry point
├── src/
│   └── hl7_transformer/            # Main package
│       ├── __init__.py             # Package exports
│       ├── config.py               # Configuration and constants
│       ├── parser.py               # Mapping rule parser
│       ├── transformer.py          # Transformation engine
│       ├── code_generator.py       # Python code generator
│       └── ui/                     # UI components
│           ├── __init__.py
│           └── components.py       # Streamlit UI components
├── pyproject.toml                  # Project configuration and dependencies
└── uv.lock                         # Locked dependency versions
```

## Project Analysis

### Architecture Overview

The HL7 Transformer follows a **modular, layered architecture** with clear separation of concerns:

```
┌─────────────────────────────────────────┐
│         Streamlit UI Layer             │
│  (app.py + ui/components.py)           │
└─────────────────┬───────────────────────┘
                  │
┌─────────────────▼───────────────────────┐
│      Business Logic Layer               │
│  ┌─────────────┐  ┌──────────────────┐  │
│  │   Parser    │  │   Transformer    │  │
│  └─────────────┘  └──────────────────┘  │
│  ┌──────────────────────────────────┐  │
│  │      Code Generator              │  │
│  └──────────────────────────────────┘  │
└─────────────────┬───────────────────────┘
                  │
┌─────────────────▼───────────────────────┐
│      Configuration Layer                │
│         (config.py)                      │
└─────────────────────────────────────────┘
```

### Component Analysis

#### 1. **Parser Module** (`parser.py`)
- **Purpose**: Parses declarative mapping rules into structured data
- **Key Functions**:
  - `parse_mapping_line()`: Converts string rules to dictionaries
  - `_parse_rules()`: Extracts transformation hints (FORMAT, PREFIX, etc.)
- **Input Format**: `[source1];[source2],target1,target2 | RULE=value`
- **Output**: Structured dictionary with `sources`, `targets`, `rules`, `original_line`
- **Features**:
  - Comment support (lines starting with `#`)
  - Multiple source/target support
  - Rule validation and error handling

#### 2. **Transformer Module** (`transformer.py`)
- **Purpose**: Executes mapping rules against HL7 data
- **Key Functions**:
  - `process_mappings()`: Main orchestration function
  - `execute_mapping_line()`: Executes individual rules
  - `apply_format()`: Applies Python format strings
  - `split_if_len()`: Conditional character splitting
- **Transformation Rules**:
  - **FORMAT**: Reorder values using format strings (`{0}`, `{1}`, etc.)
  - **PREFIX/SUFFIX**: String concatenation
  - **SPLIT_IF_LEN**: Conditional splitting based on length
  - **JOIN**: Custom separator for multiple sources
  - **Default behaviors**: Automatic handling for 1→N, N→1, N→N mappings
- **Execution Logging**: Returns detailed step-by-step transformation logs

#### 3. **Code Generator Module** (`code_generator.py`)
- **Purpose**: Generates standalone Python code from mapping rules
- **Key Function**: `generate_python_code()`
- **Output**: Complete Python function `transform_hl7_to_csv()`
- **Use Cases**:
  - Standalone scripts
  - Integration into other systems
  - Version control of transformations
  - Testing and validation

#### 4. **UI Components Module** (`ui/components.py`)
- **Purpose**: Streamlit UI rendering logic
- **Components**:
  - `initialize_session_state()`: Sets up default values
  - `render_mapper_tab()`: Main transformation interface
  - `render_batch_tab()`: Batch processing interface
  - `render_code_generator_tab()`: Code generation interface
  - `render_help_tab()`: Documentation viewer
- **Features**:
  - Real-time validation
  - Progress indicators for batch processing
  - CSV download functionality
  - Transformation logging display

#### 5. **Configuration Module** (`config.py`)
- **Purpose**: Centralized configuration and constants
- **Contents**:
  - Default mapping rules
  - Sample HL7 data
  - Supported transformation rules
  - UI configuration (page title, layout)

### Data Flow

```
User Input (Mapping Rules + HL7 Data)
         │
         ▼
    Parser Module
    (parse_mapping_line)
         │
         ▼
    Structured Rules
    (sources, targets, rules)
         │
         ▼
    Transformer Module
    (process_mappings)
         │
         ├──► execute_mapping_line()
         │    ├──► apply_format()
         │    ├──► split_if_len()
         │    └──► Default behaviors
         │
         ▼
    CSV Output + Execution Log
         │
         ▼
    UI Display (Streamlit)
```

### Design Patterns

1. **Separation of Concerns**: Each module has a single, well-defined responsibility
2. **Factory Pattern**: Parser creates rule specifications from strings
3. **Strategy Pattern**: Different transformation rules are handled by separate code paths
4. **Template Method**: Code generator uses template-based code generation
5. **Component Pattern**: UI is broken into reusable render functions

### Technical Decisions

#### Why Python 3.11+?
- Modern type hints (`list[str]` syntax)
- Better error messages
- Performance improvements
- Pattern matching capabilities (future-proof)

#### Why Streamlit?
- Rapid prototyping and development
- Built-in state management
- Easy deployment
- Interactive data visualization

#### Why Modular Architecture?
- **Maintainability**: Easy to locate and fix bugs
- **Testability**: Each module can be tested independently
- **Extensibility**: New transformation rules can be added easily
- **Reusability**: Core logic can be used outside Streamlit

### Extension Points

The architecture supports easy extension:

1. **New Transformation Rules**:
   - Add parsing logic in `_parse_rules()` in `parser.py`
   - Add execution logic in `execute_mapping_line()` in `transformer.py`
   - Update code generation in `generate_python_code()` in `code_generator.py`

2. **New UI Components**:
   - Add new render functions in `ui/components.py`
   - Register in `app.py` main function

3. **New Data Sources**:
   - The transformer accepts any dictionary format
   - Easy to add adapters for different HL7 formats

4. **Export Formats**:
   - Currently supports CSV
   - Can extend to JSON, XML, Excel, etc.

### Performance Considerations

- **Parsing**: O(n) where n is the number of mapping rules
- **Transformation**: O(m × n) where m is rules and n is data fields
- **Batch Processing**: Linear scaling with progress indicators
- **Memory**: Efficient dictionary-based storage

### Error Handling

- **Parser**: Returns `None` for invalid rules (graceful degradation)
- **JSON Validation**: Catches and displays JSON decode errors
- **Transformation Errors**: Logged in execution log for debugging
- **Batch Processing**: Continues processing even if individual records fail

### Testing Strategy

The modular architecture enables:
- **Unit Tests**: Test each module independently
- **Integration Tests**: Test parser → transformer → output flow
- **UI Tests**: Test Streamlit components separately
- **End-to-End Tests**: Test complete user workflows

### Code Quality Features

- **Type Hints**: Full type annotations for better IDE support
- **Docstrings**: Comprehensive documentation for all functions
- **Modular Design**: Single Responsibility Principle
- **Clean Code**: No code duplication, clear naming conventions

### Future Enhancements

Potential improvements:
1. **Validation Rules**: Add schema validation for HL7 data
2. **Rule Templates**: Pre-built templates for common transformations
3. **History/Undo**: Track transformation history
4. **Export Formats**: Support for JSON, XML, Excel
5. **API Mode**: REST API for programmatic access
6. **Unit Tests**: Comprehensive test suite
7. **Performance Optimization**: Caching for repeated transformations

## Development

To contribute or modify the project:

1. Install dependencies using `uv sync` or `pip install -e .`
2. Make your changes
3. Test by running `streamlit run app.py`

### Adding New Transformation Rules

1. Update `_parse_rules()` in `src/hl7_transformer/parser.py`
2. Add execution logic in `execute_mapping_line()` in `src/hl7_transformer/transformer.py`
3. Update code generation in `generate_python_code()` in `src/hl7_transformer/code_generator.py`
4. Update documentation in `src/hl7_transformer/ui/components.py` help section

### Code Style

- Follow PEP 8 guidelines
- Use type hints for all functions
- Add docstrings for all public functions
- Keep functions focused and small

## License

This project is provided as-is for HL7 field transformation needs.

