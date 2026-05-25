"""Fluent builder for LLM tool input schemas.

Builds JSON Schema objects compatible with the Anthropic and OpenAI tool APIs.

Example::

    from llm_tool_schema_builder import ToolSchemaBuilder

    schema = (
        ToolSchemaBuilder()
        .string("query", "Search query to send")
        .integer("limit", "Maximum number of results", required=False,
                  minimum=1, maximum=100)
        .boolean("safe_search", "Enable safe search filtering", required=False)
        .build()
    )

    # Use directly
    tool = {
        "name": "search",
        "description": "Search the web",
        "input_schema": schema,   # Anthropic
    }

    # or OpenAI
    tool = {
        "type": "function",
        "function": {
            "name": "search",
            "description": "Search the web",
            "parameters": schema,
        },
    }
"""

from __future__ import annotations

from copy import deepcopy
from typing import Any


class ToolSchemaBuilder:
    """Build a JSON Schema object for an LLM tool's input parameters.

    Each method adds a property and returns ``self`` for chaining.
    Call :meth:`build` to get the final schema dict.

    Example::

        schema = (
            ToolSchemaBuilder()
            .string("name", "User's name")
            .integer("age", "User's age", required=False)
            .build()
        )
    """

    def __init__(self) -> None:
        self._properties: dict[str, dict[str, Any]] = {}
        self._required: list[str] = []

    # ------------------------------------------------------------------
    # Property builders
    # ------------------------------------------------------------------

    def string(
        self,
        name: str,
        description: str = "",
        *,
        required: bool = True,
        enum: list[str] | None = None,
        default: str | None = None,
    ) -> ToolSchemaBuilder:
        """Add a string property.

        Args:
            name:        Property name.
            description: Human-readable description.
            required:    Include in ``required`` list (default ``True``).
            enum:        Restrict to specific values.
            default:     Default value hint (informational, not enforced).

        Returns:
            ``self`` for chaining.
        """
        prop: dict[str, Any] = {"type": "string"}
        if description:
            prop["description"] = description
        if enum is not None:
            prop["enum"] = list(enum)
        if default is not None:
            prop["default"] = default
        return self._add(name, prop, required)

    def integer(
        self,
        name: str,
        description: str = "",
        *,
        required: bool = True,
        minimum: int | None = None,
        maximum: int | None = None,
        default: int | None = None,
    ) -> ToolSchemaBuilder:
        """Add an integer property."""
        prop: dict[str, Any] = {"type": "integer"}
        if description:
            prop["description"] = description
        if minimum is not None:
            prop["minimum"] = minimum
        if maximum is not None:
            prop["maximum"] = maximum
        if default is not None:
            prop["default"] = default
        return self._add(name, prop, required)

    def number(
        self,
        name: str,
        description: str = "",
        *,
        required: bool = True,
        minimum: float | None = None,
        maximum: float | None = None,
        default: float | None = None,
    ) -> ToolSchemaBuilder:
        """Add a number (float) property."""
        prop: dict[str, Any] = {"type": "number"}
        if description:
            prop["description"] = description
        if minimum is not None:
            prop["minimum"] = minimum
        if maximum is not None:
            prop["maximum"] = maximum
        if default is not None:
            prop["default"] = default
        return self._add(name, prop, required)

    def boolean(
        self,
        name: str,
        description: str = "",
        *,
        required: bool = True,
        default: bool | None = None,
    ) -> ToolSchemaBuilder:
        """Add a boolean property."""
        prop: dict[str, Any] = {"type": "boolean"}
        if description:
            prop["description"] = description
        if default is not None:
            prop["default"] = default
        return self._add(name, prop, required)

    def array(
        self,
        name: str,
        description: str = "",
        *,
        required: bool = True,
        item_type: str = "string",
        min_items: int | None = None,
        max_items: int | None = None,
    ) -> ToolSchemaBuilder:
        """Add an array property.

        Args:
            name:        Property name.
            description: Human-readable description.
            required:    Include in ``required`` list.
            item_type:   JSON type of array items (``"string"``, ``"integer"``, etc.).
            min_items:   Minimum array length.
            max_items:   Maximum array length.
        """
        prop: dict[str, Any] = {
            "type": "array",
            "items": {"type": item_type},
        }
        if description:
            prop["description"] = description
        if min_items is not None:
            prop["minItems"] = min_items
        if max_items is not None:
            prop["maxItems"] = max_items
        return self._add(name, prop, required)

    def object(
        self,
        name: str,
        description: str = "",
        *,
        required: bool = True,
        properties: dict[str, Any] | None = None,
        required_props: list[str] | None = None,
    ) -> ToolSchemaBuilder:
        """Add a nested object property.

        Args:
            name:           Property name.
            description:    Human-readable description.
            required:       Include in outer ``required`` list.
            properties:     Nested property definitions dict.
            required_props: Required keys inside the nested object.
        """
        prop: dict[str, Any] = {"type": "object"}
        if description:
            prop["description"] = description
        if properties:
            prop["properties"] = deepcopy(properties)
        if required_props:
            prop["required"] = list(required_props)
        return self._add(name, prop, required)

    def raw(
        self,
        name: str,
        schema: dict[str, Any],
        *,
        required: bool = True,
    ) -> ToolSchemaBuilder:
        """Add a property using a raw schema dict.

        Useful for complex or custom schemas not covered by the typed helpers.

        Args:
            name:     Property name.
            schema:   Raw JSON Schema dict for this property.
            required: Include in ``required`` list.
        """
        return self._add(name, deepcopy(schema), required)

    # ------------------------------------------------------------------
    # Build
    # ------------------------------------------------------------------

    def build(self) -> dict[str, Any]:
        """Return the assembled JSON Schema dict.

        Returns:
            A dict with ``"type": "object"``, ``"properties"``, and optionally
            ``"required"`` (omitted if no required properties exist).
        """
        schema: dict[str, Any] = {
            "type": "object",
            "properties": deepcopy(self._properties),
        }
        if self._required:
            schema["required"] = list(self._required)
        return schema

    # ------------------------------------------------------------------
    # Inspection
    # ------------------------------------------------------------------

    def property_names(self) -> list[str]:
        """Sorted list of property names added so far."""
        return sorted(self._properties)

    def required_names(self) -> list[str]:
        """List of required property names (in insertion order)."""
        return list(self._required)

    def count(self) -> int:
        """Number of properties added."""
        return len(self._properties)

    def has(self, name: str) -> bool:
        """``True`` if a property with *name* has been added."""
        return name in self._properties

    def remove(self, name: str) -> ToolSchemaBuilder:
        """Remove a property by name (no-op if not present).

        Returns:
            ``self`` for chaining.
        """
        self._properties.pop(name, None)
        if name in self._required:
            self._required.remove(name)
        return self

    def clear(self) -> ToolSchemaBuilder:
        """Remove all properties.

        Returns:
            ``self`` for chaining.
        """
        self._properties.clear()
        self._required.clear()
        return self

    # ------------------------------------------------------------------
    # Dunder
    # ------------------------------------------------------------------

    def __len__(self) -> int:
        return len(self._properties)

    def __repr__(self) -> str:
        return (
            f"ToolSchemaBuilder(props={self.count()}, "
            f"required={len(self._required)})"
        )

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _add(
        self,
        name: str,
        prop: dict[str, Any],
        required: bool,
    ) -> ToolSchemaBuilder:
        self._properties[name] = prop
        if required and name not in self._required:
            self._required.append(name)
        elif not required and name in self._required:
            self._required.remove(name)
        return self
