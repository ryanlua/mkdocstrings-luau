# Configuration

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

- [General options](general.md): various options that do not fit in the other categories
- [Headings options](headings.md): options related to headings and the table of contents
    (or sidebar, depending on the theme used)
- [Members options](members.md): options related to filtering or ordering members
    in the generated documentation
