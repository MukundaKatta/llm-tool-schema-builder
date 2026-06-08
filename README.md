# llm-tool-schema-builder

Fluent builder for LLM tool input schemas compatible with the Anthropic and OpenAI tool APIs.

Define a tool's input parameters with a small, chainable API instead of writing
JSON Schema by hand. `build()` returns a plain `dict` you can drop straight into
the `input_schema` field of an Anthropic tool or the `parameters` field of an
OpenAI function tool.

- Zero runtime dependencies (standard library only)
- Fully type-hinted and ships a `py.typed` marker
- Defensive deep copies so a built schema never aliases the builder's internals

## Install

```bash
pip install llm-tool-schema-builder
```

## Usage

```python
from llm_tool_schema_builder import ToolSchemaBuilder

schema = (
    ToolSchemaBuilder()
    .string("query", "Search query to send")
    .integer("limit", "Max results", required=False, minimum=1, maximum=100)
    .boolean("safe_search", "Enable safe search", required=False)
    .build()
)

# Anthropic
tool = {
    "name": "search",
    "description": "Search the web",
    "input_schema": schema,
}

# OpenAI
tool = {
    "type": "function",
    "function": {
        "name": "search",
        "description": "Search the web",
        "parameters": schema,
    },
}
```

## Methods

| Method | Description |
|--------|-------------|
| `.string(name, desc, *, required, enum, default)` | Add a string property |
| `.integer(name, desc, *, required, minimum, maximum, default)` | Add an integer property |
| `.number(name, desc, *, required, minimum, maximum, default)` | Add a number (float) property |
| `.boolean(name, desc, *, required, default)` | Add a boolean property |
| `.array(name, desc, *, required, item_type, min_items, max_items)` | Add an array property |
| `.object(name, desc, *, required, properties, required_props)` | Add a nested object property |
| `.raw(name, schema, *, required)` | Add a property from a raw schema dict |
| `.build()` | Return the assembled JSON Schema dict |

### Inspection

```python
builder.property_names()  # sorted list of all property names
builder.required_names()  # required properties in insertion order
builder.count()           # number of properties
builder.has("name")       # True if property exists
```

### Mutation

```python
builder.remove("name")  # remove a property (chainable)
builder.clear()         # remove all properties (chainable)
```

## Nested objects and arrays

```python
from llm_tool_schema_builder import ToolSchemaBuilder

schema = (
    ToolSchemaBuilder()
    .object(
        "location",
        "Where to look",
        properties={
            "city": {"type": "string"},
            "country": {"type": "string"},
        },
        required_props=["city"],
    )
    .array("filters", "Filter tags", required=False, item_type="string", max_items=10)
    .build()
)
```

`build()` returns:

```python
{
    "type": "object",
    "properties": {
        "location": {
            "type": "object",
            "description": "Where to look",
            "properties": {
                "city": {"type": "string"},
                "country": {"type": "string"},
            },
            "required": ["city"],
        },
        "filters": {
            "type": "array",
            "description": "Filter tags",
            "items": {"type": "string"},
            "maxItems": 10,
        },
    },
    "required": ["location"],
}
```

## Notes on behaviour

- Properties are **required by default**; pass `required=False` to make a
  property optional.
- The top-level `required` key is **omitted entirely** when no property is
  required (matching the JSON Schema convention most LLM APIs expect).
- `enum`, nested `properties`, `required_props`, and `raw` schemas are
  **deep-copied** on insert, and `build()` returns a fresh deep copy, so the
  output never shares mutable state with the builder.
- Adding a property with an existing name **overwrites** it; toggling
  `required` updates the `required` list accordingly.

## Type checking

The package is fully type-hinted and ships a `py.typed` marker (PEP 561), so
tools like `mypy` and `pyright` pick up the inline types automatically when you
depend on it — no stubs required.

## Development

Run the dependency-free test suite with the standard library only:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests
```

Or, with the dev extras installed (`pip install -e ".[dev]"`), run the pytest
suite and linter:

```bash
pytest tests/ -q
ruff check src tests
```

## License

MIT
