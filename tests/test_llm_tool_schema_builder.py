"""Tests for llm_tool_schema_builder."""

from __future__ import annotations

from llm_tool_schema_builder import ToolSchemaBuilder

# ---------------------------------------------------------------------------
# Empty builder
# ---------------------------------------------------------------------------


def test_empty_build():
    schema = ToolSchemaBuilder().build()
    assert schema["type"] == "object"
    assert schema["properties"] == {}
    assert "required" not in schema


def test_empty_count():
    assert ToolSchemaBuilder().count() == 0


def test_empty_len():
    assert len(ToolSchemaBuilder()) == 0


def test_empty_property_names():
    assert ToolSchemaBuilder().property_names() == []


def test_empty_required_names():
    assert ToolSchemaBuilder().required_names() == []


def test_repr_empty():
    r = repr(ToolSchemaBuilder())
    assert "props=0" in r
    assert "required=0" in r


# ---------------------------------------------------------------------------
# string()
# ---------------------------------------------------------------------------


def test_string_basic():
    schema = ToolSchemaBuilder().string("q", "Search query").build()
    prop = schema["properties"]["q"]
    assert prop["type"] == "string"
    assert prop["description"] == "Search query"
    assert "q" in schema["required"]


def test_string_no_description():
    schema = ToolSchemaBuilder().string("q").build()
    assert "description" not in schema["properties"]["q"]


def test_string_optional():
    schema = ToolSchemaBuilder().string("q", required=False).build()
    assert "required" not in schema


def test_string_enum():
    schema = ToolSchemaBuilder().string("color", enum=["red", "green", "blue"]).build()
    assert schema["properties"]["color"]["enum"] == ["red", "green", "blue"]


def test_string_default():
    schema = ToolSchemaBuilder().string("fmt", default="json").build()
    assert schema["properties"]["fmt"]["default"] == "json"


def test_string_enum_is_copy():
    original = ["a", "b"]
    builder = ToolSchemaBuilder().string("x", enum=original)
    original.append("c")
    assert builder.build()["properties"]["x"]["enum"] == ["a", "b"]


# ---------------------------------------------------------------------------
# integer()
# ---------------------------------------------------------------------------


def test_integer_basic():
    schema = ToolSchemaBuilder().integer("limit", "Max results").build()
    prop = schema["properties"]["limit"]
    assert prop["type"] == "integer"
    assert prop["description"] == "Max results"


def test_integer_optional():
    schema = ToolSchemaBuilder().integer("limit", required=False).build()
    assert "required" not in schema


def test_integer_minimum():
    schema = ToolSchemaBuilder().integer("n", minimum=1).build()
    assert schema["properties"]["n"]["minimum"] == 1


def test_integer_maximum():
    schema = ToolSchemaBuilder().integer("n", maximum=100).build()
    assert schema["properties"]["n"]["maximum"] == 100


def test_integer_min_max():
    schema = ToolSchemaBuilder().integer("n", minimum=0, maximum=50).build()
    prop = schema["properties"]["n"]
    assert prop["minimum"] == 0
    assert prop["maximum"] == 50


def test_integer_default():
    schema = ToolSchemaBuilder().integer("n", default=10).build()
    assert schema["properties"]["n"]["default"] == 10


def test_integer_no_min_max_by_default():
    prop = ToolSchemaBuilder().integer("n").build()["properties"]["n"]
    assert "minimum" not in prop
    assert "maximum" not in prop


# ---------------------------------------------------------------------------
# number()
# ---------------------------------------------------------------------------


def test_number_basic():
    schema = ToolSchemaBuilder().number("score", "Relevance score").build()
    assert schema["properties"]["score"]["type"] == "number"


def test_number_minimum():
    schema = ToolSchemaBuilder().number("x", minimum=0.0).build()
    assert schema["properties"]["x"]["minimum"] == 0.0


def test_number_maximum():
    schema = ToolSchemaBuilder().number("x", maximum=1.0).build()
    assert schema["properties"]["x"]["maximum"] == 1.0


def test_number_default():
    schema = ToolSchemaBuilder().number("t", default=0.7).build()
    assert schema["properties"]["t"]["default"] == 0.7


def test_number_optional():
    schema = ToolSchemaBuilder().number("t", required=False).build()
    assert "required" not in schema


# ---------------------------------------------------------------------------
# boolean()
# ---------------------------------------------------------------------------


def test_boolean_basic():
    schema = ToolSchemaBuilder().boolean("safe", "Enable safe mode").build()
    prop = schema["properties"]["safe"]
    assert prop["type"] == "boolean"
    assert prop["description"] == "Enable safe mode"


def test_boolean_required_by_default():
    schema = ToolSchemaBuilder().boolean("flag").build()
    assert "flag" in schema["required"]


def test_boolean_optional():
    schema = ToolSchemaBuilder().boolean("flag", required=False).build()
    assert "required" not in schema


def test_boolean_default_true():
    schema = ToolSchemaBuilder().boolean("flag", default=True).build()
    assert schema["properties"]["flag"]["default"] is True


def test_boolean_default_false():
    schema = ToolSchemaBuilder().boolean("flag", default=False).build()
    assert schema["properties"]["flag"]["default"] is False


# ---------------------------------------------------------------------------
# array()
# ---------------------------------------------------------------------------


def test_array_basic():
    schema = ToolSchemaBuilder().array("tags", "List of tags").build()
    prop = schema["properties"]["tags"]
    assert prop["type"] == "array"
    assert prop["items"] == {"type": "string"}


def test_array_item_type():
    schema = ToolSchemaBuilder().array("nums", item_type="integer").build()
    assert schema["properties"]["nums"]["items"] == {"type": "integer"}


def test_array_min_items():
    schema = ToolSchemaBuilder().array("tags", min_items=1).build()
    assert schema["properties"]["tags"]["minItems"] == 1


def test_array_max_items():
    schema = ToolSchemaBuilder().array("tags", max_items=10).build()
    assert schema["properties"]["tags"]["maxItems"] == 10


def test_array_no_min_max_by_default():
    prop = ToolSchemaBuilder().array("tags").build()["properties"]["tags"]
    assert "minItems" not in prop
    assert "maxItems" not in prop


def test_array_required_by_default():
    schema = ToolSchemaBuilder().array("tags").build()
    assert "tags" in schema["required"]


def test_array_optional():
    schema = ToolSchemaBuilder().array("tags", required=False).build()
    assert "required" not in schema


# ---------------------------------------------------------------------------
# object()
# ---------------------------------------------------------------------------


def test_object_basic():
    schema = ToolSchemaBuilder().object("meta", "Metadata blob").build()
    prop = schema["properties"]["meta"]
    assert prop["type"] == "object"
    assert prop["description"] == "Metadata blob"


def test_object_no_properties_by_default():
    prop = ToolSchemaBuilder().object("meta").build()["properties"]["meta"]
    assert "properties" not in prop


def test_object_with_properties():
    props = {"x": {"type": "integer"}, "y": {"type": "integer"}}
    schema = ToolSchemaBuilder().object("point", properties=props).build()
    assert schema["properties"]["point"]["properties"] == props


def test_object_properties_deep_copy():
    props = {"x": {"type": "integer"}}
    builder = ToolSchemaBuilder().object("pt", properties=props)
    props["z"] = {"type": "string"}
    assert "z" not in builder.build()["properties"]["pt"]["properties"]


def test_object_required_props():
    props = {"a": {"type": "string"}, "b": {"type": "integer"}}
    schema = ToolSchemaBuilder().object(
        "item", properties=props, required_props=["a"]
    ).build()
    assert schema["properties"]["item"]["required"] == ["a"]


def test_object_optional():
    schema = ToolSchemaBuilder().object("meta", required=False).build()
    assert "required" not in schema


# ---------------------------------------------------------------------------
# raw()
# ---------------------------------------------------------------------------


def test_raw_basic():
    custom = {"type": "string", "pattern": "^[a-z]+$"}
    schema = ToolSchemaBuilder().raw("slug", custom).build()
    assert schema["properties"]["slug"] == custom


def test_raw_deep_copy():
    custom = {"type": "string"}
    builder = ToolSchemaBuilder().raw("slug", custom)
    custom["extra"] = True
    assert "extra" not in builder.build()["properties"]["slug"]


def test_raw_required_by_default():
    schema = ToolSchemaBuilder().raw("x", {"type": "null"}).build()
    assert "x" in schema["required"]


def test_raw_optional():
    schema = ToolSchemaBuilder().raw("x", {"type": "null"}, required=False).build()
    assert "required" not in schema


# ---------------------------------------------------------------------------
# Required list
# ---------------------------------------------------------------------------


def test_required_list_contains_required_props():
    schema = (
        ToolSchemaBuilder()
        .string("a")
        .string("b", required=False)
        .integer("c")
        .build()
    )
    assert set(schema["required"]) == {"a", "c"}


def test_required_omitted_when_empty():
    schema = (
        ToolSchemaBuilder()
        .string("a", required=False)
        .build()
    )
    assert "required" not in schema


def test_required_names_insertion_order():
    builder = ToolSchemaBuilder().string("z").string("a").string("m")
    assert builder.required_names() == ["z", "a", "m"]


# ---------------------------------------------------------------------------
# property_names() / has() / count()
# ---------------------------------------------------------------------------


def test_property_names_sorted():
    builder = ToolSchemaBuilder().string("banana").integer("apple").boolean("cherry")
    assert builder.property_names() == ["apple", "banana", "cherry"]


def test_has_existing():
    builder = ToolSchemaBuilder().string("q")
    assert builder.has("q") is True


def test_has_missing():
    builder = ToolSchemaBuilder()
    assert builder.has("missing") is False


def test_count():
    builder = ToolSchemaBuilder().string("a").integer("b").boolean("c")
    assert builder.count() == 3


def test_len():
    builder = ToolSchemaBuilder().string("a").integer("b")
    assert len(builder) == 2


# ---------------------------------------------------------------------------
# remove()
# ---------------------------------------------------------------------------


def test_remove_existing():
    builder = ToolSchemaBuilder().string("a").string("b")
    builder.remove("a")
    assert not builder.has("a")
    assert builder.has("b")


def test_remove_also_removes_from_required():
    builder = ToolSchemaBuilder().string("a")
    builder.remove("a")
    schema = builder.build()
    assert "required" not in schema


def test_remove_optional_prop():
    builder = ToolSchemaBuilder().string("a", required=False)
    builder.remove("a")
    assert not builder.has("a")


def test_remove_missing_is_noop():
    builder = ToolSchemaBuilder().string("a")
    builder.remove("nonexistent")
    assert builder.count() == 1


def test_remove_returns_self():
    builder = ToolSchemaBuilder().string("a")
    result = builder.remove("a")
    assert result is builder


# ---------------------------------------------------------------------------
# clear()
# ---------------------------------------------------------------------------


def test_clear():
    builder = ToolSchemaBuilder().string("a").integer("b")
    builder.clear()
    assert builder.count() == 0
    assert builder.required_names() == []


def test_clear_returns_self():
    builder = ToolSchemaBuilder()
    result = builder.clear()
    assert result is builder


# ---------------------------------------------------------------------------
# Chaining
# ---------------------------------------------------------------------------


def test_all_methods_chainable():
    schema = (
        ToolSchemaBuilder()
        .string("q", "Query")
        .integer("limit", minimum=1, maximum=100, required=False)
        .number("threshold", default=0.5, required=False)
        .boolean("safe", required=False)
        .array("tags", required=False, min_items=0, max_items=5)
        .object("meta", required=False)
        .raw("custom", {"type": "null"}, required=False)
        .build()
    )
    assert schema["type"] == "object"
    assert len(schema["properties"]) == 7
    assert schema["required"] == ["q"]


# ---------------------------------------------------------------------------
# build() deep copy
# ---------------------------------------------------------------------------


def test_build_returns_deep_copy():
    builder = ToolSchemaBuilder().string("a")
    s1 = builder.build()
    s1["properties"]["a"]["extra"] = True
    s2 = builder.build()
    assert "extra" not in s2["properties"]["a"]


# ---------------------------------------------------------------------------
# Overwrite / re-add
# ---------------------------------------------------------------------------


def test_overwrite_changes_type():
    builder = ToolSchemaBuilder().string("x").integer("x")
    schema = builder.build()
    assert schema["properties"]["x"]["type"] == "integer"


def test_overwrite_optional_then_required():
    builder = ToolSchemaBuilder().string("x", required=False).string("x")
    assert "x" in builder.build()["required"]


def test_overwrite_required_then_optional():
    builder = ToolSchemaBuilder().string("x").string("x", required=False)
    assert "required" not in builder.build()


# ---------------------------------------------------------------------------
# repr
# ---------------------------------------------------------------------------


def test_repr_with_entries():
    builder = ToolSchemaBuilder().string("a").string("b", required=False)
    r = repr(builder)
    assert "props=2" in r
    assert "required=1" in r
