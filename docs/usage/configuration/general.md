# General options

[](){ #option-extra }
## `extra`

- **:octicons-package-24: Type [`dict`][] :material-equal: `{}`{ title="default value" }**

The `extra` option lets you inject additional variables into the Jinja context used when rendering templates. You can then use this extra context in your overridden templates.

Local `extra` options will be merged into the global `extra` option:

```yaml title="in mkdocs.yml (global configuration)"
plugins:
- mkdocstrings:
    handlers:
      luau:
        options:
          extra:
            hello: world
```

```md title="in docs/some_page.md (local configuration)"
::: Vector3
    options:
      extra:
        foo: bar
```

...will inject both `hello` and `foo` into the Jinja context when rendering `Vector3`.

[](){ #option-show_source }
## `show_source`

- **:octicons-package-24: Type [`bool`][] :material-equal: `True`{ title="default value" }**

Show the source location (`path:line`) that Moonwave recorded for the object.

```yaml title="in mkdocs.yml (global configuration)"
plugins:
- mkdocstrings:
    handlers:
      luau:
        options:
          show_source: true
```

```md title="or in docs/some_page.md (local configuration)"
::: Vector3
    options:
      show_source: false
```

[](){ #option-show_signature }
## `show_signature`

- **:octicons-package-24: Type [`bool`][] :material-equal: `True`{ title="default value" }**

Show a Luau signature for functions, properties, and types.
Methods use `:`, static functions use `.`, and a parameter documented as `name?` is rendered as an optional type.

```yaml title="in mkdocs.yml (global configuration)"
plugins:
- mkdocstrings:
    handlers:
      luau:
        options:
          show_signature: true
```

```md title="or in docs/some_page.md (local configuration)"
::: Vector3.dot
    options:
      show_signature: false
```

[](){ #option-separate_signature }
## `separate_signature`

- **:octicons-package-24: Type [`bool`][] :material-equal: `False`{ title="default value" }**

Whether to put the signature below the heading instead of inside it.
When enabled, the heading shows the object name and the signature is rendered in a separate code block.

```yaml title="in mkdocs.yml (global configuration)"
plugins:
- mkdocstrings:
    handlers:
      luau:
        options:
          separate_signature: false
```

```md title="or in docs/some_page.md (local configuration)"
::: Vector3.dot
    options:
      separate_signature: true
```

[](){ #option-signature_crossrefs }
## `signature_crossrefs`

- **:octicons-package-24: Type [`bool`][] :material-equal: `True`{ title="default value" }**

Whether to render cross-references for types in parameter, return, error, and field tables,
and on the type line under each property.

A type that names a documented object points at that object.
A type declared with `@external` points at that URL, including builtins such as `boolean` and `string` when you declare them.
Builtins without an `@external` entry stay as plain type text.

```yaml title="in mkdocs.yml (global configuration)"
plugins:
- mkdocstrings:
    handlers:
      luau:
        options:
          signature_crossrefs: true
```

```md title="or in docs/some_page.md (local configuration)"
::: Vector3.dot
    options:
      signature_crossrefs: false
```

[](){ #option-show_labels }
## `show_labels`

- **:octicons-package-24: Type [`bool`][] :material-equal: `True`{ title="default value" }**

Whether to show labels next to the heading:
`deprecated`, `private`, `unreleased`, `ignored`,
realms (`client`, `server`, `plugin`), custom `@tag` values, `static`, `yields`, and `readonly`.

```yaml title="in mkdocs.yml (global configuration)"
plugins:
- mkdocstrings:
    handlers:
      luau:
        options:
          show_labels: true
```

```md title="or in docs/some_page.md (local configuration)"
::: Vector3
    options:
      show_labels: false
```

[](){ #option-doc_comment_section_style }
## `doc_comment_section_style`

- **:octicons-package-24: Type [`str`][] :material-equal: `"table"`{ title="default value" }**

The style used to render doc comment sections such as parameters, returns, errors, and fields.
Accepted values are `table` and `list`.

Doc comment prose and tag text are Markdown, rendered with the same Markdown extensions as the rest of the site.
`[Class.member]` and `[Class:method]` are Moonwave shortcut links and become cross-references.
`Class.member` is also the anchor registered for autorefs.

```yaml title="in mkdocs.yml (global configuration)"
plugins:
- mkdocstrings:
    handlers:
      luau:
        options:
          doc_comment_section_style: table
```

```md title="or in docs/some_page.md (local configuration)"
::: Vector3.dot
    options:
      doc_comment_section_style: list
```
