# This module implements a handler for Luau.

from __future__ import annotations

import posixpath
import re
from dataclasses import replace
from functools import cached_property
from pathlib import Path
from typing import TYPE_CHECKING, Any, BinaryIO, ClassVar

from mkdocs.exceptions import PluginError
from mkdocstrings import BaseHandler, CollectionError, CollectorItem, Inventory, get_logger

from mkdocstrings_handlers.luau._internal._models import Class, DocItem, Property
from mkdocstrings_handlers.luau._internal._moonwave import (
    Library,
    format_lua_type,
    linkify_markdown,
    load_library,
    read_json,
    run_extractor,
)
from mkdocstrings_handlers.luau._internal.config import LuauConfig, LuauOptions

if TYPE_CHECKING:
    from collections.abc import Iterator, Mapping, MutableMapping

    from markupsafe import Markup
    from mkdocs.config.defaults import MkDocsConfig
    from mkdocstrings import HandlerOptions


_logger = get_logger(__name__)

_TEMPLATES: dict[str, tuple[str, str]] = {
    "class": ("class.html.jinja", "class"),
    "function": ("function.html.jinja", "function"),
    "method": ("function.html.jinja", "function"),
    "property": ("property.html.jinja", "property"),
    "event": ("property.html.jinja", "property"),
    "type": ("type_alias.html.jinja", "type_alias"),
}


class LuauHandler(BaseHandler):
    """The Luau handler class."""

    name: ClassVar[str] = "luau"
    """The handler's name."""

    domain: ClassVar[str] = "luau"
    """The cross-documentation domain/language for this handler."""

    enable_inventory: ClassVar[bool] = True
    """Whether this handler is interested in enabling the creation of the `objects.inv` Sphinx inventory file."""

    fallback_theme: ClassVar[str] = "material"
    """The theme to fallback to."""

    def __init__(self, config: LuauConfig, base_dir: Path, **kwargs: Any) -> None:
        """Initialize the handler.

        Parameters:
            config: The handler configuration.
            base_dir: The base directory of the project.
            **kwargs: Arguments passed to the parent constructor.
        """
        super().__init__(**kwargs)

        self.config = config
        """The handler configuration."""
        self.base_dir = base_dir
        """The base directory of the project."""
        self.global_options = config.options
        """The global configuration options."""

    def get_inventory_urls(self) -> list[tuple[str, dict[str, Any]]]:
        """Return inventory URLs configured for this handler.

        Returns:
            `(url, options)` pairs passed to `load_inventory`.
        """
        return [
            (item.url, {"base_url": item.base_url, "domains": list(item.domains)}) for item in self.config.inventories
        ]

    @staticmethod
    def load_inventory(
        in_file: BinaryIO,
        url: str,
        base_url: str | None = None,
        domains: list[str] | None = None,
        **kwargs: Any,  # noqa: ARG004
    ) -> Iterator[tuple[str, str]]:
        """Yield items and their URLs from an inventory file streamed from `in_file`.

        This implements mkdocstrings' `load_inventory` "protocol" (see [`mkdocstrings.BaseHandler.load_inventory`][]).

        Arguments:
            in_file: The binary file-like object to read the inventory from.
            url: The URL that this file is being streamed from (used to guess `base_url`).
            base_url: The URL that this inventory's sub-paths are relative to.
            domains: A list of domain strings to filter the inventory by, when not passed, "luau" will be used.
            **kwargs: Ignore additional arguments passed from the config.

        Yields:
            Tuples of (item identifier, item URL).
        """
        domains = domains or ["luau"]
        if base_url is None:
            base_url = posixpath.dirname(url)
        for item in Inventory.parse_sphinx(in_file, domain_filter=domains).values():
            yield item.name, posixpath.join(base_url, item.uri)

    def get_options(self, local_options: Mapping[str, Any]) -> HandlerOptions:
        """Get combined default, global and local options.

        Arguments:
            local_options: The local options.

        Returns:
            The combined options.
        """
        extra = {**self.global_options.get("extra", {}), **local_options.get("extra", {})}
        options = {**self.global_options, **local_options, "extra": extra}
        try:
            return LuauOptions.from_data(**options)
        except Exception as error:
            raise PluginError(f"Invalid options: {error}") from error

    def collect(self, identifier: str, options: LuauOptions) -> CollectorItem:  # noqa: ARG002
        """Collect data given an identifier and selection configuration.

        Parameters:
            identifier: `Class`, `Class.member`, or `Class:method`.
            options: Combined rendering options. Collection sources come from the handler configuration.

        Returns:
            The documented class or member.
        """
        if item := self._library.find(identifier):
            return item
        known = ", ".join(sorted(self._library.objects))
        raise CollectionError(f"Could not find Luau object {identifier!r}. Known objects: {known}")

    def render(self, data: CollectorItem, options: LuauOptions, *, locale: str | None = None) -> str:  # noqa: ARG002
        """Render a template using provided data and configuration options.

        Parameters:
            data: Collected Luau object.
            options: Combined rendering options.
            locale: Unused. Templates are English.

        Returns:
            Rendered HTML.
        """
        if isinstance(data, Property) and _is_event(data, options.event_types):
            data = replace(data, kind="event")
        template_name, variable = _TEMPLATES[data.kind]
        context: dict[str, Any] = {
            "config": options,
            variable: data,
            "heading_level": options.heading_level,
            "root": True,
        }
        if isinstance(data, Class):
            context["members"] = _select_members(data, options)
        return self.env.get_template(template_name).render(**context)

    def get_aliases(self, identifier: str) -> tuple[str, ...]:
        """Get aliases for a given identifier.

        Parameters:
            identifier: Heading id, which is the object's canonical path.

        Returns:
            The canonical path and, for methods, the colon spelling `Class:method`.
        """
        item = self._library.find(identifier)
        if item is None:
            return ()
        if item.kind == "method" and item.parent:
            return (item.path, f"{item.parent.name}:{item.name}")
        return (item.path,)

    def update_env(self, config: dict) -> None:  # noqa: ARG002
        """Update the Jinja environment with any custom settings/filters/options for this handler.

        Parameters:
            config: MkDocs configuration, read from `mkdocs.yml`.
        """
        self.env.trim_blocks = True
        self.env.lstrip_blocks = True
        self.env.keep_trailing_newline = False
        self.env.filters["lua_type"] = self._format_lua_type
        self.env.filters["moonwave_markdown"] = self._moonwave_markdown

    def _format_lua_type(self, lua_type: str, external: tuple[Any, ...] = ()) -> Markup:
        return format_lua_type(lua_type, self._library, external)

    def _moonwave_markdown(self, text: str, heading_level: int, html_id: str = "") -> Markup:
        return self.do_convert_markdown(linkify_markdown(text, self._library), heading_level, html_id)

    @cached_property
    def _library(self) -> Library:
        if self.config.json:
            payload = read_json(self.base_dir / self.config.json)
        elif self.config.paths:
            paths = [self.base_dir / path for path in self.config.paths]
            payload = run_extractor(self.config.extractor, paths, self.base_dir)
        else:
            raise CollectionError(
                "Configure the luau handler with `json` (Moonwave JSON) or `paths` (sources for moonwave-extractor).",
            )
        library = load_library(payload)
        collected = sorted(item.path for item in library.objects.values() if item.kind == "class")
        _logger.debug(f"Collected {', '.join(collected)}")
        return library


def _select_members(item: Class, options: LuauOptions) -> dict[str, list[DocItem]]:
    functions = [member for member in item.functions if _visible(member, options)]
    properties: list[DocItem] = []
    events: list[DocItem] = []
    for member in item.properties:
        if not _visible(member, options):
            continue
        if _is_event(member, options.event_types):
            events.append(replace(member, kind="event"))
        else:
            properties.append(member)
    return {
        "methods": _order([member for member in functions if member.kind == "method"], options),
        "functions": _order([member for member in functions if member.kind == "function"], options),
        "properties": _order(properties, options),
        "events": _order(events, options),
        "types": _order([member for member in item.types if _visible(member, options)], options),
    }


def _is_event(item: Property, event_types: list[str]) -> bool:
    """Whether a property should be rendered as an event.

    Moonwave has no `@event` tag. A custom `@tag event` counts, as does a type whose
    name is configured in `event_types` (BindableEvent, RBXScriptSignal, and Signal by default).
    """
    return "event" in item.tags or not set(event_types).isdisjoint(re.findall(r"\w+", item.lua_type))


def _visible(item: DocItem, options: LuauOptions) -> bool:
    if item.private and not options.show_private:
        return False
    if item.unreleased and not options.show_unreleased:
        return False
    if item.ignore and not options.show_ignored:
        return False
    if options.members is not None and item.name not in options.members:
        return False
    return _filters_allow(item.name, options.filters)


def _filters_allow(name: str, filters: list[str]) -> bool:
    keep = True
    for pattern in filters:
        exclude = pattern.startswith("!")
        expression = pattern[1:] if exclude else pattern
        try:
            matched = re.search(expression, name) is not None
        except re.error as error:
            raise PluginError(f"Invalid member filter {pattern!r}: {error}") from error
        if matched:
            keep = not exclude
    return keep


def _order(items: list[DocItem], options: LuauOptions) -> list[DocItem]:
    if options.members_order == "alphabetical":
        return sorted(items, key=lambda item: item.name)
    return sorted(
        items,
        key=lambda item: (
            item.source.line if item.source is not None else 0,
            item.source.path if item.source is not None else "",
            item.name,
        ),
    )


def get_handler(
    handler_config: MutableMapping[str, Any],
    tool_config: MkDocsConfig,
    **kwargs: Any,
) -> LuauHandler:
    """Simply return an instance of `LuauHandler`.

    Arguments:
        handler_config: The handler configuration.
        tool_config: The tool (SSG) configuration.

    Returns:
        An instance of `LuauHandler`.
    """
    base_dir = Path(tool_config.config_file_path or "./mkdocs.yml").parent
    return LuauHandler(
        config=LuauConfig.from_data(**handler_config),
        base_dir=base_dir,
        **kwargs,
    )
