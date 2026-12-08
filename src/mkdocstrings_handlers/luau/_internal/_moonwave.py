# Load Moonwave extractor JSON and resolve Luau identifiers.

from __future__ import annotations

import json
import re
import subprocess
from typing import TYPE_CHECKING, Any

from markupsafe import Markup
from mkdocstrings import CollectionError

from mkdocstrings_handlers.luau._internal._models import (
    Class,
    Deprecated,
    DocItem,
    ErrorValue,
    ExternalType,
    FieldInfo,
    Function,
    Parameter,
    Property,
    ReturnValue,
    Source,
    TypeAlias,
)

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping
    from pathlib import Path

_CODE_SPAN = re.compile(r"(```.*?```|`[^`\n]+`)", re.DOTALL)
_SHORTCUT_LINK = re.compile(r"(?<!!)\[([^\[\]\n]+)\](?![(\[])")
_LUA_TYPE_TOKEN = re.compile(r"[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*")


class Library:
    """Indexed Moonwave classes and members."""

    def __init__(self, classes: Iterable[Class]) -> None:
        """Index classes and members by canonical path."""
        self.objects: dict[str, DocItem] = {}
        """Canonical path to object."""

        self.external_types: dict[str, str] = {}
        """External type name to URL, collected from every object."""

        for item in classes:
            for obj in (item, *item.iter_members()):
                if obj.path in self.objects:
                    raise CollectionError(f"Duplicate Moonwave member {obj.path!r}")
                self.objects[obj.path] = obj
                for external in obj.external_types:
                    self.external_types.setdefault(external.name, external.url)

    def find(self, label: str) -> DocItem | None:
        """Return the object a Moonwave label refers to.

        Parameters:
            label: `Class`, `Class.member`, `Class:method`, or a short name that is unique across all objects.

        Returns:
            The documented object, or `None` when the label is unknown or ambiguous.
        """
        for path in (label, label.replace(":", ".", 1)):
            if path in self.objects:
                return self.objects[path]
        matches = [item for item in self.objects.values() if item.name == label]
        return matches[0] if len(matches) == 1 else None


def load_library(payload: Iterable[Mapping[str, Any]]) -> Library:
    """Build a library from Moonwave's JSON array.

    Parameters:
        payload: Parsed extractor output.

    Returns:
        An indexed library.
    """
    return Library(sorted((_class_from_json(entry) for entry in payload), key=lambda item: item.name))


def read_json(path: Path) -> list[dict[str, Any]]:
    """Read a Moonwave JSON file.

    Parameters:
        path: Path to the JSON file.

    Raises:
        CollectionError: When the file is missing or is not valid JSON.

    Returns:
        A list of class objects.
    """
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise CollectionError(f"Could not read Moonwave JSON {path}: {error}") from error


_EXTRACTOR = "moonwave-extractor"


def run_extractor(paths: Iterable[Path], base: Path) -> list[dict[str, Any]]:
    """Run `moonwave-extractor extract` on each path and merge the classes.

    Parameters:
        paths: Files or directories to extract.
        base: Value of `--base`. Source paths in the JSON are relative to this directory.

    Raises:
        CollectionError: When the extractor is missing or fails.

    Returns:
        Merged class objects.
    """
    merged: dict[str, dict[str, Any]] = {}
    for path in paths:
        try:
            completed = subprocess.run(  # noqa: S603
                [_EXTRACTOR, "extract", str(path), "--base", str(base)],
                capture_output=True,
                text=True,
                check=True,
            )
        except (OSError, subprocess.CalledProcessError) as error:
            detail = getattr(error, "stderr", None) or error
            raise CollectionError(f"Could not run moonwave-extractor on {path}: {detail}") from error
        for entry in json.loads(completed.stdout):
            current = merged.setdefault(entry["name"], entry)
            if current is not entry:
                for key in ("functions", "properties", "types"):
                    current[key] = [*current.get(key, []), *entry.get(key, [])]
    return list(merged.values())


def linkify_markdown(text: str, library: Library) -> str:
    """Turn Moonwave shortcut links into HTML the autorefs plugin understands.

    Parameters:
        text: Markdown from a Moonwave doc comment (description or tag prose).
        library: Indexed objects used to resolve `[Class.member]` labels.

    Returns:
        Markdown with known labels replaced by `<autoref>` or external anchors.
    """
    parts = _CODE_SPAN.split(text)  # Odd items are code spans, which stay untouched.
    parts[::2] = [
        _SHORTCUT_LINK.sub(lambda match: _link(match[1], library, library.external_types) or match[0], part)
        for part in parts[::2]
    ]
    return "".join(parts)


def format_lua_type(lua_type: str, library: Library, external: Iterable[ExternalType] = ()) -> Markup:
    """Render a Luau type, linking known objects and `@external` types.

    Parameters:
        lua_type: Raw type text from Moonwave.
        library: Indexed objects.
        external: External types declared on the object being rendered.

    Returns:
        HTML safe to embed in a template.
    """
    urls = {**library.external_types, **{item.name: item.url for item in external}}
    pieces: list[str] = []
    cursor = 0
    for match in _LUA_TYPE_TOKEN.finditer(lua_type):
        pieces += [lua_type[cursor : match.start()], _link(match[0], library, urls) or match[0]]
        cursor = match.end()
    pieces.append(lua_type[cursor:])
    return Markup("").join(pieces)  # Plain strings are escaped, links are already `Markup`.


def _link(label: str, library: Library, urls: Mapping[str, str]) -> Markup | None:
    if item := library.find(label):
        return Markup('<autoref identifier="{}" optional>{}</autoref>').format(item.path, label)
    if label in urls:
        return Markup('<a class="autorefs autorefs-external" href="{}">{}</a>').format(urls[label], label)
    return None


def _text(value: str | None) -> str:
    return (value or "").strip()


def _common(data: Mapping[str, Any], *, name: str, path: str, kind: str) -> dict[str, Any]:
    """Return the `DocItem` fields shared by every Moonwave object."""
    source, deprecated = data.get("source"), data.get("deprecated")
    return {
        "name": name,
        "path": path,
        "kind": kind,
        "description": _text(data.get("desc")),
        "source": Source(line=source["line"], path=source["path"]) if source else None,
        "tags": tuple(data.get("tags", ())),
        "external_types": tuple(ExternalType(item["name"], item["url"]) for item in data.get("external_types", ())),
        "realm": tuple(realm.lower() for realm in data.get("realm", ())),
        "deprecated": Deprecated(deprecated.get("version") or None, _text(deprecated.get("desc")) or None)
        if deprecated
        else None,
        "since": data.get("since") or None,
        "private": data.get("private", False),
        "unreleased": data.get("unreleased", False),
        "ignore": data.get("ignore", False),
    }


def _class_from_json(data: Mapping[str, Any]) -> Class:
    name = data["name"]
    item = Class(
        **_common(data, name=name, path=name, kind="class"),
        functions=tuple(_function_from_json(entry, name) for entry in data.get("functions", ())),
        properties=tuple(_property_from_json(entry, name) for entry in data.get("properties", ())),
        types=tuple(_type_from_json(entry, name) for entry in data.get("types", ())),
    )
    for member in item.iter_members():
        member.parent = item
    return item


def _function_from_json(data: Mapping[str, Any], class_name: str) -> Function:
    function_type = data.get("function_type", "static")
    return Function(
        **_common(
            data,
            name=data["name"],
            path=f"{class_name}.{data['name']}",
            kind="method" if function_type == "method" else "function",
        ),
        parameters=tuple(
            Parameter(item["name"], _text(item.get("desc")), item.get("lua_type", ""))
            for item in data.get("params", ())
        ),
        # `@return ()` means "no value", so it does not get a row.
        returns=tuple(
            ReturnValue(_text(item.get("desc")), item["lua_type"])
            for item in data.get("returns", ())
            if "".join(item["lua_type"].split()) != "()"
        ),
        errors=tuple(ErrorValue(item["lua_type"], _text(item.get("desc"))) for item in data.get("errors", ())),
        function_type=function_type,
        yields=data.get("yields", False),
    )


def _property_from_json(data: Mapping[str, Any], class_name: str) -> Property:
    return Property(
        **_common(data, name=data["name"], path=f"{class_name}.{data['name']}", kind="property"),
        lua_type=data.get("lua_type", ""),
        readonly=data.get("readonly", False),
    )


def _type_from_json(data: Mapping[str, Any], class_name: str) -> TypeAlias:
    return TypeAlias(
        **_common(data, name=data["name"], path=f"{class_name}.{data['name']}", kind="type"),
        lua_type=data.get("lua_type") or None,
        fields=tuple(
            FieldInfo(item["name"], item.get("lua_type", ""), _text(item.get("desc")))
            for item in data.get("fields", ())
        ),
    )
