# llm-tool-schema-builder

Fluent builder for LLM tool input schemas compatible with the Anthropic and OpenAI tool APIs.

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

## License

MIT
