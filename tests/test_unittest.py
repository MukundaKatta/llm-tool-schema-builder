"""Standard-library ``unittest`` test suite for :mod:`llm_tool_schema_builder`.

These tests require no third-party packages and run with::

    python3 -m unittest discover -s tests

They complement ``tests/test_llm_tool_schema_builder.py`` (which is written for
pytest) so that the package can be exercised in environments where only the
Python standard library is available.
"""

from __future__ import annotations

import unittest

from llm_tool_schema_builder import ToolSchemaBuilder


class EmptyBuilderTests(unittest.TestCase):
    def test_empty_build(self) -> None:
        schema = ToolSchemaBuilder().build()
        self.assertEqual(schema["type"], "object")
        self.assertEqual(schema["properties"], {})
        self.assertNotIn("required", schema)

    def test_empty_inspection(self) -> None:
        builder = ToolSchemaBuilder()
        self.assertEqual(builder.count(), 0)
        self.assertEqual(len(builder), 0)
        self.assertEqual(builder.property_names(), [])
        self.assertEqual(builder.required_names(), [])
        self.assertFalse(builder.has("anything"))


class StringTests(unittest.TestCase):
    def test_basic_and_required_by_default(self) -> None:
        schema = ToolSchemaBuilder().string("q", "Search query").build()
        prop = schema["properties"]["q"]
        self.assertEqual(prop["type"], "string")
        self.assertEqual(prop["description"], "Search query")
        self.assertIn("q", schema["required"])

    def test_no_description_key_when_blank(self) -> None:
        prop = ToolSchemaBuilder().string("q").build()["properties"]["q"]
        self.assertNotIn("description", prop)

    def test_enum_and_default(self) -> None:
        schema = (
            ToolSchemaBuilder()
            .string("color", enum=["red", "green"], default="red")
            .build()
        )
        prop = schema["properties"]["color"]
        self.assertEqual(prop["enum"], ["red", "green"])
        self.assertEqual(prop["default"], "red")

    def test_empty_string_default_is_kept(self) -> None:
        # A falsy-but-not-None default must still be emitted.
        prop = ToolSchemaBuilder().string("fmt", default="").build()["properties"]["fmt"]
        self.assertIn("default", prop)
        self.assertEqual(prop["default"], "")

    def test_enum_is_copied(self) -> None:
        original = ["a", "b"]
        builder = ToolSchemaBuilder().string("x", enum=original)
        original.append("c")
        self.assertEqual(builder.build()["properties"]["x"]["enum"], ["a", "b"])


class NumericTests(unittest.TestCase):
    def test_integer_min_max_default(self) -> None:
        prop = (
            ToolSchemaBuilder()
            .integer("n", minimum=1, maximum=100, default=10)
            .build()["properties"]["n"]
        )
        self.assertEqual(prop["type"], "integer")
        self.assertEqual(prop["minimum"], 1)
        self.assertEqual(prop["maximum"], 100)
        self.assertEqual(prop["default"], 10)

    def test_integer_zero_default_is_kept(self) -> None:
        prop = ToolSchemaBuilder().integer("n", default=0).build()["properties"]["n"]
        self.assertIn("default", prop)
        self.assertEqual(prop["default"], 0)

    def test_number_min_max_default(self) -> None:
        prop = (
            ToolSchemaBuilder()
            .number("t", minimum=0.0, maximum=1.0, default=0.0)
            .build()["properties"]["t"]
        )
        self.assertEqual(prop["type"], "number")
        self.assertEqual(prop["minimum"], 0.0)
        self.assertEqual(prop["maximum"], 1.0)
        self.assertIn("default", prop)
        self.assertEqual(prop["default"], 0.0)

    def test_no_min_max_by_default(self) -> None:
        prop = ToolSchemaBuilder().integer("n").build()["properties"]["n"]
        self.assertNotIn("minimum", prop)
        self.assertNotIn("maximum", prop)


class BooleanTests(unittest.TestCase):
    def test_basic(self) -> None:
        prop = (
            ToolSchemaBuilder()
            .boolean("safe", "Enable safe mode")
            .build()["properties"]["safe"]
        )
        self.assertEqual(prop["type"], "boolean")
        self.assertEqual(prop["description"], "Enable safe mode")

    def test_default_false_is_kept(self) -> None:
        prop = (
            ToolSchemaBuilder()
            .boolean("flag", default=False)
            .build()["properties"]["flag"]
        )
        self.assertIn("default", prop)
        self.assertIs(prop["default"], False)


class ArrayTests(unittest.TestCase):
    def test_defaults_to_string_items(self) -> None:
        prop = ToolSchemaBuilder().array("tags").build()["properties"]["tags"]
        self.assertEqual(prop["type"], "array")
        self.assertEqual(prop["items"], {"type": "string"})

    def test_item_type_and_bounds(self) -> None:
        prop = (
            ToolSchemaBuilder()
            .array("nums", item_type="integer", min_items=1, max_items=5)
            .build()["properties"]["nums"]
        )
        self.assertEqual(prop["items"], {"type": "integer"})
        self.assertEqual(prop["minItems"], 1)
        self.assertEqual(prop["maxItems"], 5)


class ObjectTests(unittest.TestCase):
    def test_nested_properties_and_required(self) -> None:
        props = {"a": {"type": "string"}, "b": {"type": "integer"}}
        prop = (
            ToolSchemaBuilder()
            .object("item", properties=props, required_props=["a"])
            .build()["properties"]["item"]
        )
        self.assertEqual(prop["type"], "object")
        self.assertEqual(prop["properties"], props)
        self.assertEqual(prop["required"], ["a"])

    def test_properties_are_deep_copied(self) -> None:
        props = {"x": {"type": "integer"}}
        builder = ToolSchemaBuilder().object("pt", properties=props)
        props["z"] = {"type": "string"}
        self.assertNotIn("z", builder.build()["properties"]["pt"]["properties"])

    def test_required_props_list_is_copied(self) -> None:
        required_props = ["a"]
        builder = ToolSchemaBuilder().object(
            "item", properties={"a": {"type": "string"}}, required_props=required_props
        )
        required_props.append("b")
        self.assertEqual(builder.build()["properties"]["item"]["required"], ["a"])


class RawTests(unittest.TestCase):
    def test_raw_schema_passthrough(self) -> None:
        custom = {"type": "string", "pattern": "^[a-z]+$"}
        prop = ToolSchemaBuilder().raw("slug", custom).build()["properties"]["slug"]
        self.assertEqual(prop, custom)

    def test_raw_schema_is_deep_copied(self) -> None:
        custom = {"type": "string"}
        builder = ToolSchemaBuilder().raw("slug", custom)
        custom["extra"] = True
        self.assertNotIn("extra", builder.build()["properties"]["slug"])


class RequiredListTests(unittest.TestCase):
    def test_required_collects_only_required(self) -> None:
        schema = (
            ToolSchemaBuilder()
            .string("a")
            .string("b", required=False)
            .integer("c")
            .build()
        )
        self.assertEqual(set(schema["required"]), {"a", "c"})

    def test_required_omitted_when_empty(self) -> None:
        schema = ToolSchemaBuilder().string("a", required=False).build()
        self.assertNotIn("required", schema)

    def test_required_names_keep_insertion_order(self) -> None:
        builder = ToolSchemaBuilder().string("z").string("a").string("m")
        self.assertEqual(builder.required_names(), ["z", "a", "m"])


class MutationTests(unittest.TestCase):
    def test_remove_also_clears_required(self) -> None:
        builder = ToolSchemaBuilder().string("a").string("b")
        result = builder.remove("a")
        self.assertIs(result, builder)
        self.assertFalse(builder.has("a"))
        self.assertTrue(builder.has("b"))
        self.assertNotIn("a", builder.required_names())

    def test_remove_missing_is_noop(self) -> None:
        builder = ToolSchemaBuilder().string("a")
        builder.remove("does-not-exist")
        self.assertEqual(builder.count(), 1)

    def test_clear_resets_everything(self) -> None:
        builder = ToolSchemaBuilder().string("a").integer("b")
        result = builder.clear()
        self.assertIs(result, builder)
        self.assertEqual(builder.count(), 0)
        self.assertEqual(builder.required_names(), [])


class OverwriteTests(unittest.TestCase):
    def test_overwrite_changes_type(self) -> None:
        schema = ToolSchemaBuilder().string("x").integer("x").build()
        self.assertEqual(schema["properties"]["x"]["type"], "integer")

    def test_optional_then_required_adds_to_required(self) -> None:
        schema = ToolSchemaBuilder().string("x", required=False).string("x").build()
        self.assertIn("x", schema["required"])

    def test_required_then_optional_drops_from_required(self) -> None:
        schema = ToolSchemaBuilder().string("x").string("x", required=False).build()
        self.assertNotIn("required", schema)

    def test_re_adding_required_appends_at_end(self) -> None:
        # When a property is toggled optional then required again, it is
        # re-appended to the end of the required list (insertion order).
        builder = (
            ToolSchemaBuilder()
            .string("a")
            .string("b")
            .string("a", required=False)
            .string("a")
        )
        self.assertEqual(builder.required_names(), ["b", "a"])


class IsolationTests(unittest.TestCase):
    def test_build_returns_independent_deep_copy(self) -> None:
        builder = ToolSchemaBuilder().string("a")
        first = builder.build()
        first["properties"]["a"]["extra"] = True
        second = builder.build()
        self.assertNotIn("extra", second["properties"]["a"])

    def test_two_builders_are_independent(self) -> None:
        b1 = ToolSchemaBuilder().string("a")
        b2 = ToolSchemaBuilder().integer("b")
        self.assertEqual(b1.property_names(), ["a"])
        self.assertEqual(b2.property_names(), ["b"])


class DunderTests(unittest.TestCase):
    def test_len_matches_count(self) -> None:
        builder = ToolSchemaBuilder().string("a").integer("b")
        self.assertEqual(len(builder), 2)
        self.assertEqual(len(builder), builder.count())

    def test_repr_reports_counts(self) -> None:
        builder = ToolSchemaBuilder().string("a").string("b", required=False)
        text = repr(builder)
        self.assertIn("props=2", text)
        self.assertIn("required=1", text)


class FullChainTests(unittest.TestCase):
    def test_realistic_tool_schema(self) -> None:
        schema = (
            ToolSchemaBuilder()
            .string("query", "Search query to send")
            .integer("limit", "Max results", required=False, minimum=1, maximum=100)
            .number("threshold", required=False, default=0.5)
            .boolean("safe_search", required=False)
            .array("tags", required=False, item_type="string", min_items=0)
            .object("meta", required=False)
            .raw("custom", {"type": "null"}, required=False)
            .build()
        )
        self.assertEqual(schema["type"], "object")
        self.assertEqual(len(schema["properties"]), 7)
        self.assertEqual(schema["required"], ["query"])


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
