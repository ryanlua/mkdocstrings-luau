# Members options

These options control which members of a class are rendered.
Asking for a member directly, as in `::: Vector3.Y`, still collects that member
even when it would be hidden on the class page.

[](){ #option-show_category_heading }
## `show_category_heading`

- **:octicons-package-24: Type [`bool`][] :material-equal: `True`{ title="default value" }**

Whether to show a heading for each non-empty group:
Properties, Events, Types, Functions, and Methods.

```yaml title="in mkdocs.yml (global configuration)"
plugins:
- mkdocstrings:
    handlers:
      luau:
        options:
          show_category_heading: true
```

```md title="or in docs/some_page.md (local configuration)"
::: Vector3
    options:
      show_category_heading: false
```

/// admonition | Preview
    type: preview

//// tab | With category headings
<h1><code>Vector3</code></h1>
<p>Description of the class.</p>
<h2>Properties</h2>
<h3><code>X</code></h3>
<p>Description of the property.</p>
<h2>Functions</h2>
<h3><code>new</code></h3>
<p>Description of the function.</p>
<h2>Methods</h2>
<h3><code>dot</code></h3>
<p>Description of the method.</p>
////

//// tab | Without category headings
<h1><code>Vector3</code></h1>
<p>Description of the class.</p>
<h2><code>X</code></h2>
<p>Description of the property.</p>
<h2><code>new</code></h2>
<p>Description of the function.</p>
<h2><code>dot</code></h2>
<p>Description of the method.</p>
////
///

[](){ #option-event_types }
## `event_types`

- **:octicons-package-24: Type [`list`][][`str`][] :material-equal: `["BindableEvent", "RBXScriptSignal", "Signal"]`{ title="default value" }**

Moonwave does not have an `@event` tag.
Properties are rendered under **Events** when their type contains one of these names,
or when the property has a custom `@tag event`.
An empty list turns off the type match; `@tag event` still opens an Events section.

```yaml title="in mkdocs.yml (global configuration)"
plugins:
- mkdocstrings:
    handlers:
      luau:
        options:
          event_types:
          - BindableEvent
          - RBXScriptSignal
```

```md title="or in docs/some_page.md (local configuration)"
::: Vector3
    options:
      event_types: []
```

/// admonition | Preview
    type: preview

//// tab | With matching `event_types`
<h1><code>Vector3</code></h1>
<p>Description of the class.</p>
<h2>Properties</h2>
<h3><code>X</code></h3>
<p>Description of the property.</p>
<h2>Events</h2>
<h3><code>Changed</code></h3>
<p><code>RBXScriptSignal</code></p>
<p>Description of the event.</p>
////

//// tab | With `event_types: []`
<h1><code>Vector3</code></h1>
<p>Description of the class.</p>
<h2>Properties</h2>
<h3><code>X</code></h3>
<p>Description of the property.</p>
<h3><code>Changed</code></h3>
<p><code>RBXScriptSignal</code></p>
<p>Description of the property.</p>
////
///

[](){ #option-summary }
## `summary`

- **:octicons-package-24: Type [`bool`][] :material-equal: `True`{ title="default value" }**

Whether to render a summary table of the visible members before their full documentation.

```yaml title="in mkdocs.yml (global configuration)"
plugins:
- mkdocstrings:
    handlers:
      luau:
        options:
          summary: true
```

```md title="or in docs/some_page.md (local configuration)"
::: Vector3
    options:
      summary: false
```

/// admonition | Preview
    type: preview

//// tab | With summary
<h1><code>Vector3</code></h1>
<p>Description of the class.</p>
<p><span class="doc-section-title">Summary</span></p>
<table>
  <thead>
    <tr><th>Name</th><th>Kind</th><th>Description</th></tr>
  </thead>
  <tbody>
    <tr><td><code>X</code></td><td><code>property</code></td><td>Description of the property.</td></tr>
    <tr><td><code>new</code></td><td><code>function</code></td><td>Description of the function.</td></tr>
    <tr><td><code>dot</code></td><td><code>method</code></td><td>Description of the method.</td></tr>
  </tbody>
</table>
<h2>Properties</h2>
<h3><code>X</code></h3>
<p>Description of the property.</p>
<h2>Functions</h2>
<h3><code>new</code></h3>
<p>Description of the function.</p>
<h2>Methods</h2>
<h3><code>dot</code></h3>
<p>Description of the method.</p>
////

//// tab | Without summary
<h1><code>Vector3</code></h1>
<p>Description of the class.</p>
<h2>Properties</h2>
<h3><code>X</code></h3>
<p>Description of the property.</p>
<h2>Functions</h2>
<h3><code>new</code></h3>
<p>Description of the function.</p>
<h2>Methods</h2>
<h3><code>dot</code></h3>
<p>Description of the method.</p>
////
///

[](){ #option-show_private }
## `show_private`

- **:octicons-package-24: Type [`bool`][] :material-equal: `False`{ title="default value" }**

Whether to include members marked with Moonwave's `@private` tag.

```yaml title="in mkdocs.yml (global configuration)"
plugins:
- mkdocstrings:
    handlers:
      luau:
        options:
          show_private: false
```

```md title="or in docs/some_page.md (local configuration)"
::: Vector3
    options:
      show_private: true
```

/// admonition | Preview
    type: preview

//// tab | Without private members
<h1><code>Vector3</code></h1>
<p>Description of the class.</p>
<h2><code>new</code></h2>
<p>Description of the function.</p>
////

//// tab | With private members
<h1><code>Vector3</code></h1>
<p>Description of the class.</p>
<h2><code>_internal</code></h2>
<p>Description of the private function.</p>
<h2><code>new</code></h2>
<p>Description of the function.</p>
////
///

[](){ #option-show_unreleased }
## `show_unreleased`

- **:octicons-package-24: Type [`bool`][] :material-equal: `False`{ title="default value" }**

Whether to include members marked with `@unreleased`.

```yaml title="in mkdocs.yml (global configuration)"
plugins:
- mkdocstrings:
    handlers:
      luau:
        options:
          show_unreleased: false
```

```md title="or in docs/some_page.md (local configuration)"
::: Vector3
    options:
      show_unreleased: true
```

/// admonition | Preview
    type: preview

//// tab | Without unreleased members
<h1><code>Vector3</code></h1>
<p>Description of the class.</p>
<h2><code>new</code></h2>
<p>Description of the function.</p>
////

//// tab | With unreleased members
<h1><code>Vector3</code></h1>
<p>Description of the class.</p>
<h2><code>new</code></h2>
<p>Description of the function.</p>
<h2><code>lerp</code></h2>
<p>Description of the unreleased method.</p>
////
///

[](){ #option-show_ignored }
## `show_ignored`

- **:octicons-package-24: Type [`bool`][] :material-equal: `False`{ title="default value" }**

Whether to include members marked with `@ignore`.

```yaml title="in mkdocs.yml (global configuration)"
plugins:
- mkdocstrings:
    handlers:
      luau:
        options:
          show_ignored: false
```

```md title="or in docs/some_page.md (local configuration)"
::: Vector3
    options:
      show_ignored: true
```

/// admonition | Preview
    type: preview

//// tab | Without ignored members
<h1><code>Vector3</code></h1>
<p>Description of the class.</p>
<h2><code>new</code></h2>
<p>Description of the function.</p>
////

//// tab | With ignored members
<h1><code>Vector3</code></h1>
<p>Description of the class.</p>
<h2><code>new</code></h2>
<p>Description of the function.</p>
<h2><code>deprecatedHelper</code></h2>
<p>Description of the ignored function.</p>
////
///

[](){ #option-members }
## `members`

- **:octicons-package-24: Type [`list`][][`str`][] | `None` :material-equal: `None`{ title="default value" }**

A list of member names to render.
`None` or `true` means every member that passes the visibility flags and [`filters`][option-filters].
`false` or `[]` renders none.
A string is treated as a one-item list.

```yaml title="in mkdocs.yml (global configuration)"
plugins:
- mkdocstrings:
    handlers:
      luau:
        options:
          members:
          - new
          - dot
```

```md title="or in docs/some_page.md (local configuration)"
::: Vector3
    options:
      members:
      - new
      - dot
```

/// admonition | Preview
    type: preview

//// tab | With `members: null` (default)
<h1><code>Vector3</code></h1>
<p>Description of the class.</p>
<h2><code>X</code></h2>
<p>Description of the property.</p>
<h2><code>new</code></h2>
<p>Description of the function.</p>
<h2><code>dot</code></h2>
<p>Description of the method.</p>
////

//// tab | With `members: false` or `members: []`
<h1><code>Vector3</code></h1>
<p>Description of the class.</p>
////

//// tab | With `members: [new, dot]`
<h1><code>Vector3</code></h1>
<p>Description of the class.</p>
<h2><code>new</code></h2>
<p>Description of the function.</p>
<h2><code>dot</code></h2>
<p>Description of the method.</p>
////
///

[](){ #option-filters }
## `filters`

- **:octicons-package-24: Type [`list`][][`str`][] :material-equal: `[]`{ title="default value" }**

A list of regular expressions used to filter members based on their names.
A filter starting with `!` will exclude matching objects instead of including them.
Each filter takes precedence over the previous one.

```yaml title="in mkdocs.yml (global configuration)"
plugins:
- mkdocstrings:
    handlers:
      luau:
        options:
          filters:
          - "!^_"
```

```md title="or in docs/some_page.md (local configuration)"
::: Vector3
    options:
      filters:
      - "!^_"
```

/// admonition | Preview
    type: preview

//// tab | With `filters: []`
<h1><code>Vector3</code></h1>
<p>Description of the class.</p>
<h2><code>X</code></h2>
<p>Description of the property.</p>
<h2><code>_scratch</code></h2>
<p>Description of the helper.</p>
<h2><code>new</code></h2>
<p>Description of the function.</p>
////

//// tab | With `filters: ["!^_"]`
<h1><code>Vector3</code></h1>
<p>Description of the class.</p>
<h2><code>X</code></h2>
<p>Description of the property.</p>
<h2><code>new</code></h2>
<p>Description of the function.</p>
////

//// tab | With `filters: ["new"]`
<h1><code>Vector3</code></h1>
<p>Description of the class.</p>
<h2><code>new</code></h2>
<p>Description of the function.</p>
////
///

[](){ #option-members_order }
## `members_order`

- **:octicons-package-24: Type [`str`][] :material-equal: `"source"`{ title="default value" }**

The order in which members are rendered.
Accepted values are:

- `source`: keep Moonwave's source order (line number, then name)
- `alphabetical`: sort by name

```yaml title="in mkdocs.yml (global configuration)"
plugins:
- mkdocstrings:
    handlers:
      luau:
        options:
          members_order: source
```

```md title="or in docs/some_page.md (local configuration)"
::: Vector3
    options:
      members_order: alphabetical
```

/// admonition | Preview
    type: preview

//// tab | With source order
<h1><code>Vector3</code></h1>
<p>Description of the class.</p>
<h2><code>new</code></h2>
<p>Description of the function.</p>
<h2><code>dot</code></h2>
<p>Description of the method.</p>
<h2><code>Cross</code></h2>
<p>Description of the method.</p>
////

//// tab | With alphabetical order
<h1><code>Vector3</code></h1>
<p>Description of the class.</p>
<h2><code>Cross</code></h2>
<p>Description of the method.</p>
<h2><code>dot</code></h2>
<p>Description of the method.</p>
<h2><code>new</code></h2>
<p>Description of the function.</p>
////
///
