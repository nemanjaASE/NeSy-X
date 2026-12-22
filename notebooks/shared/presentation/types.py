"""Explicit, JSON-friendly contracts for reusable notebook presentations."""

from collections.abc import Mapping, Sequence
from typing import Any, Literal, NotRequired, TypedDict

ValueFormat = Literal["text", "integer", "decimal", "percent", "threshold", "badges"]
Tone = Literal["neutral", "reference", "selected"]


class BadgeSpec(TypedDict):
    """A text label with one of the shared visual emphasis styles."""

    label: str
    tone: NotRequired[Tone]


class ColumnSpec(TypedDict):
    """A field, its label, and an explicit presentation format.

    Percent values are fractions: 0.85 renders as 85.00%. Count keys optionally
    show the stored numerator and denominator beneath the formatted value.
    No ratio or other metric is calculated by the renderer.
    """

    key: str
    label: str
    format: NotRequired[ValueFormat]
    precision: NotRequired[int]
    numerator_key: NotRequired[str]
    denominator_key: NotRequired[str]
    help: NotRequired[str]
    nowrap: NotRequired[bool]


class TableSpec(TypedDict):
    """A titled table; input row and column order are preserved."""

    title: str
    rows: Sequence[Mapping[str, Any]]
    columns: Sequence[ColumnSpec]
    description: NotRequired[str]
    sample_size: NotRequired[int]
    collapsed: NotRequired[bool]
    highlight_key: NotRequired[str]


class CardSpec(TypedDict):
    """A labeled summary value using the same explicit numeric formats."""

    label: str
    value: Any
    format: NotRequired[ValueFormat]
    precision: NotRequired[int]
    tone: NotRequired[Tone]


class ReportSectionSpec(TypedDict):
    """Tables and an optional embedded PNG within one report container."""

    title: str
    tables: Sequence[TableSpec]
    description: NotRequired[str]
    image_data_url: NotRequired[str]
    image_alt: NotRequired[str]
    collapsed: NotRequired[bool]
