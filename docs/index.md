# latex-structure documentation

latex-structure brings the structure editing commands of Org mode to
LaTeX buffers in Emacs.  It refiles a section anywhere in a multi-file
document, shows one section in an indirect buffer, builds sparse
trees, and moves, indents, and outdents list items with the same
Meta-arrow keys that Org uses.

## Where to start

- [Getting started](guides/getting-started.md) walks through the first five
  minutes.
- [The manual](latex-structure.org) covers every command, key, and option.
  The same manual is available in Emacs as Info.  Run
  `make install-info`, add the `docs` folder to `Info-directory-list`,
  and then type `C-h i m LaTeX Structure RET`.
- [The API reference](api/latex-structure-api.md) is generated from the docstrings.  The
  file is rebuilt by `make docs-api`.

## Build these pages

```bash
make docs        # Info manual, HTML manual, and API reference
make docs-serve  # serve docs/site at http://localhost:8000
```
