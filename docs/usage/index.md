# Usage

## Installation

```bash
pip install mkdocstrings-luau
```

You also need the [Moonwave extractor](https://github.com/evaera/moonwave) when the handler runs it during the build.
`moonwave-extractor` is a Rust binary that must be available on your `PATH`.
If you would rather not ship it in CI, run it yourself and point the handler at the JSON file with [`json`](#setting-json).

You can set the Luau handler as default handler:

```yaml title="mkdocs.yml"
plugins:
- mkdocstrings:
    default_handler: luau
```

## Injecting documentation

With the Luau handler installed and configured as default handler,
you can inject documentation for a class, function, property, or other Moonwave object
with *mkdocstrings*' autodoc syntax, in your Markdown pages:

```md
::: Vector3
```

If another handler was defined as default handler,
you can explicitly ask for the Luau handler to be used when injecting documentation
with the `handler` option:

```md
::: Vector3
    handler: luau
```

Moonwave doc comments use `--[=[` blocks (or `---` lines).
The extractor groups functions, properties, and types under a class.

```luau title="src/Vector3.luau"
--[=[
    @class Vector3

    A three-component vector. Create one with [Vector3.new].
]=]
local Vector3 = {}

--[=[
    @param x number -- X component
    @param y number -- Y component
    @param z? number -- Optional Z
    @return Vector3
]=]
function Vector3.new(x: number, y: number, z: number?): Vector3
    return setmetatable({ X = x, Y = y, Z = z or 0 }, Vector3)
end

--[=[
    @param other Vector3 -- The other vector
    @return number
]=]
function Vector3:dot(other: Vector3): number
    return self.X * other.X + self.Y * other.Y + (self.Z or 0) * (other.Z or 0)
end
```

`Class.member` is the canonical identifier. Methods can also be written `Class:method`:

```md
::: Vector3

::: Vector3.dot

::: Vector3:dot
```

`[Vector3.new]` inside a Moonwave doc comment becomes a cross-reference when that object is rendered.
`@external Promise https://...` links that type name to the URL.

## Configuration

When installed, you can configure the Luau handler in `mkdocs.yml`:

```yaml title="mkdocs.yml"
plugins:
- mkdocstrings:
    handlers:
      luau:
        ...  # the Luau handler configuration
```

### Global-only options

Some options are **global only**, and go directly under the handler's name.

[](){ #setting-paths }
#### `paths`

This option is used to provide Luau files or directories to extract.
Directories are walked for `.lua` and `.luau` files by Moonwave.
Non-absolute paths are computed as relative to the MkDocs configuration file.
Ignored when [`json`](#setting-json) is set.

With `paths` set, the handler runs `moonwave-extractor` from your `PATH`.
Put the binary on `PATH`, or set [`json`](#setting-json) to skip running it.

```yaml title="mkdocs.yml"
plugins:
- mkdocstrings:
    handlers:
      luau:
        paths: [src]
```

[](){ #setting-json }
#### `json`

This option is used to provide a JSON file already produced by `moonwave-extractor`.
When this is non-empty, the extractor is not run.
The file must be an array of class objects.
`json` wins when both `paths` and `json` are set.

```yaml title="mkdocs.yml"
plugins:
- mkdocstrings:
    handlers:
      luau:
        json: docs/api.json
```

[](){ #setting-inventories }
#### `inventories`

This option is used to load Sphinx-compatible objects inventories from other
documentation sites. For example:

```yaml title="mkdocs.yml"
plugins:
- mkdocstrings:
    handlers:
      luau:
        inventories:
        - https://example.com/objects.inv
```

When loading an inventory, you enable automatic cross-references
to other documentation sites.
Typically, you want to load the inventories of your project's dependencies,
at least those that are used in the public API.

See [*mkdocstrings*' documentation on inventories][inventories]
for more details.

[inventories]: https://mkdocstrings.github.io/usage/#cross-references-to-other-projects-inventories

Additionally, the Luau handler accepts a `domains` option in the inventory options,
which allows to select the inventory domains to load.
By default the Luau handler only selects the `luau` domain.
Each entry can be a URL, or a mapping with `url`, optional `base_url`, and optional `domains`:

```yaml title="mkdocs.yml"
plugins:
- mkdocstrings:
    handlers:
      luau:
        inventories:
        - url: https://example.com/objects.inv
          base_url: https://example.com/
          domains: [luau]
```

Objects rendered by this handler are written to this site's own inventory with domain `luau`
and roles `class`, `function`, `method`, `property`, and `type`.
Method headings also register the `Class:method` alias.

[](){ #setting-options }
### Global/local options

The other options can be used both globally *and* locally, under the `options` key.
For example, globally:

```yaml title="mkdocs.yml"
plugins:
- mkdocstrings:
    handlers:
      luau:
        options:
          do_something: true
```

...and locally, overriding the global configuration:

```md title="docs/some_page.md"
::: Vector3
    options:
      do_something: false
```

These options affect how the documentation is collected from sources and rendered.
See the following tables summarizing the options, and get more details for each option
in the following pages:

- [General options](configuration/general.md): various options that do not fit in the other categories
- [Headings options](configuration/headings.md): options related to headings and the table of contents
    (or sidebar, depending on the theme used)
- [Members options](configuration/members.md): options related to filtering or ordering members
    in the generated documentation

## Recommended settings

If you're in a hurry, here is the configuration we recommend for the Luau handler.

```yaml
- mkdocstrings:
    default_handler: luau
    handlers:
      luau:

        # Where to find your sources.
        paths: [src]

        # Or load a pre-generated Moonwave JSON file instead of running the extractor:
        # json: docs/api.json

        # Load object inventories to enable cross-references to other projects.
        # inventories:
        # - https://docs-url-for-your-dependency/objects.inv

        options:

          # GENERAL ----------------------------------------------------------------
          show_source: true
          show_signature: true
          signature_crossrefs: true
          show_labels: true
          doc_comment_section_style: table

          # HEADINGS ---------------------------------------------------------------
          heading_level: 2
          show_root_heading: true
          show_root_full_path: false
          show_symbol_type_heading: true
          show_symbol_type_toc: true

          # MEMBERS ----------------------------------------------------------------
          show_category_heading: true
          summary: true
          show_private: false
          members_order: source
```

## Not handled yet

Moonwave's extractor does the parsing. This handler does not read Luau itself,
and it does not invent features Moonwave's JSON does not carry:

- `@link` and `@enum` are unimplemented in Moonwave, so they never appear in the JSON.
- There is no class inheritance. `@class` does not record a base class.
- Roblox engine types (such as `Instance` or `Player`) are not linked unless you document them or declare them with `@external`.
- Parameters have no default values. Returns have a type and a description, not a name.
- Source locations are the `path:line` Moonwave records. The declaration itself is not shown.
- Templates are written for the Material theme. MkDocs and Read the Docs themes fall back to those templates.
- If the same class is extracted from more than one path, members are concatenated. Two members with the same name are an error.
