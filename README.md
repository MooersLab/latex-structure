![Version](https://img.shields.io/static/v1?label=latex-structure&message=0.1.0&color=brightcolor)
[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](https://www.gnu.org/licenses/gpl-3.0)
<<<<<<< Updated upstream
[![Emacs](https://img.shields.io/badge/Emacs-26.1+-purple.svg)](https://www.gnu.org/software/emacs/)
=======
[![Emacs](https://img.shields.io/badge/Emacs-28.1+-purple.svg)](https://www.gnu.org/software/emacs/)
>>>>>>> Stashed changes

# Org-style structure editing for LaTeX buffers in Emacs

I work both in org-mode and LaTeX documents every day.
Org mode has features that LaTeX lacks, and I miss them.
This is part of my attempt to add some of the best of Org mode to LaTeX.
This also makes it easier to jump between the two systems.

Org mode lets you refile a subtree anywhere, show one subtree in an indirect buffer, build a sparse tree, and reshape plain lists with the Meta-arrow keys. 
This package brings those commands to LaTeX. 
It treats `\section`, `\subsection`, and the other sectioning commands as Org headlines, and it treats the items of `itemize`, `enumerate`, and `description` as Org plain list items.

It is a companion to [latex-speed-commands](https://github.com/MooersLab/latex-speed-commands-el),
but it does not depend on it. Both work with AUCTeX (`LaTeX-mode`) and with the built-in `latex-mode`.
<<<<<<< Updated upstream
=======

![Animation of the Meta-arrow keys moving, demoting, and promoting a section of a LaTeX file](images/section-moves.gif)

The blue bar at the top of each animation names the keys that were typed.
Each animation is a recording of Emacs running in a terminal.
>>>>>>> Stashed changes

## Installation

Clone the repository and add it to your load path.

```elisp
(add-to-list 'load-path "~/path/to/latex-structure")
(require 'latex-structure)
(add-hook 'LaTeX-mode-hook #'latex-structure-mode) ; AUCTeX
(add-hook 'latex-mode-hook #'latex-structure-mode) ; built-in mode
```

With `use-package` and a local checkout:

```elisp
(use-package latex-structure
  :load-path "~/path/to/latex-structure"
  :hook ((LaTeX-mode latex-mode) . latex-structure-mode))
```

## Key bindings

The Meta-arrow keys act only on a heading line or inside a list item.
Everywhere else they keep their usual meaning, so `M-<left>` still moves back one word in body text.

| Key           | On a heading line         | In a list item               | Org analog              |
|---------------|---------------------------|------------------------------|-------------------------|
| `M-<up>`      | Move section up           | Move item up                 | `org-metaup`            |
| `M-<down>`    | Move section down         | Move item down               | `org-metadown`          |
| `M-<left>`    | Promote heading           | Outdent item                 | `org-metaleft`          |
| `M-<right>`   | Demote heading            | Indent item                  | `org-metaright`         |
| `M-S-<left>`  | Promote whole section     | Outdent item                 | `org-shiftmetaleft`     |
| `M-S-<right>` | Demote whole section      | Indent item                  | `org-shiftmetaright`    |

| Key         | Command                                   | Org analog                    |
|-------------|-------------------------------------------|-------------------------------|
| `C-c C-w`   | `latex-structure-refile`                  | `org-refile`                  |
| `C-u C-c C-w` | Jump to a heading anywhere in the document | `org-refile` with `C-u`     |
| `C-c M-w`   | `latex-structure-refile-copy`             | `org-refile-copy`             |
| `C-c C-x b` | `latex-structure-tree-to-indirect-buffer` | `org-tree-to-indirect-buffer` |
| `C-c /`     | `latex-structure-sparse-tree`             | `org-sparse-tree`             |
| `C-c -`     | `latex-structure-cycle-list-type` (in a list) | `org-cycle-list-bullet`   |

## Refiling across a book

<<<<<<< Updated upstream
`latex-structure-refile` offers every heading in every file of the document. 
It starts from the master file (`TeX-master` in AUCTeX, `tex-main-file` in the built-in mode, or the current file) and follows `\input`, `\include`, `\subfile`, `\import`, and `\subimport` in document order. 
Each file also offers a "top level" target.

The section becomes the target's last child. 
Its headings change rank to fit, so a `\section` refiled under another `\section` becomes a `\subsection`, and its subsections move down one rank too. 
Set `latex-structure-refile-adjust-levels` to nil to keep the levels.

A section never swallows `\end{document}`, the bibliography, or an `\include` line of the master file. 
See `latex-structure-section-boundary-regexp`.

Refiling into another chapter file visits that file and leaves it modified but unsaved, so you can review the change before saving.
=======
![Animation of C-c C-w refiling the Aims section under the Crystallization section, where it becomes a subsection, followed by a jump to another heading](images/refile.gif)

The recording uses `fido-vertical-mode` to show the targets in a vertical list.
Refiling works with any completion interface.

`latex-structure-refile` offers every heading in every file of the document. 
It starts from the master file (`TeX-master` in AUCTeX, `tex-main-file` in the built-in mode, or the current file) and follows `\input`, `\include`, `\subfile`, `\import`, and `\subimport` in document order. 
Each file also offers a "top level" target.

The section becomes the target's last child. 
Its headings change rank to fit, so a `\section` refiled under another `\section` becomes a `\subsection`, and its subsections move down one rank too. 
Set `latex-structure-refile-adjust-levels` to nil to keep the levels.

A section never swallows `\end{document}`, the bibliography, or an `\include` line of the master file. 
See `latex-structure-section-boundary-regexp`.

Refiling into another chapter file visits that file and leaves it modified but unsaved, so you can review the change before saving.

## Sparse trees

`C-c /` asks for a regexp and hides everything except the matching lines and the headings above them.
`M-x latex-structure-sparse-tree-remove` shows the whole buffer again.

![Animation of a sparse tree that keeps only the lines matching a regexp and their headings](images/sparse-tree.gif)
>>>>>>> Stashed changes

## List items

The item commands understand nested lists. 
An item carries its own nested lists with it when it moves.

<<<<<<< Updated upstream
* Indenting an item makes it the last child of the previous item.
  It joins the nested list that ends the previous item, or a new list of the same type.
* Outdenting an item makes it the sibling that follows its parent item.
  A nested list left empty is removed.
* `C-c -` cycles the innermost list through `itemize`, `enumerate`, and `description`.
  With `C-u` it asks for the type.

=======
![Animation of the Meta-arrow keys moving, indenting, and outdenting a list item, and of C-c - cycling the list type](images/list-items.gif)

* Indenting an item makes it the last child of the previous item.
  It joins the nested list that ends the previous item, or a new list of the same type.
* Outdenting an item makes it the sibling that follows its parent item.
  A nested list left empty is removed.
* `C-c -` cycles the innermost list through `itemize`, `enumerate`, and `description`.
  With `C-u` it asks for the type.

>>>>>>> Stashed changes
Add enumitem clones or custom lists to `latex-structure-list-environments`. 
The list text is reindented with the major mode's indentation after an indent or outdent. 
Set `latex-structure-reindent` to nil to turn that off.

## Speed commands

If you also use latex-speed-commands, add single-key commands after both packages load:

```elisp
(with-eval-after-load 'latex-speed-commands
  (require 'latex-structure)
  (latex-structure-speed-commands-setup))
```

At the beginning of a heading line, this adds:

| Key | Command                                   |
|-----|-------------------------------------------|
| `W` | Refile the section                        |
| `g` | Jump to any heading in the document       |
| `T` | Show the section in an indirect buffer    |
| `/` | Sparse tree (replaces `occur`)            |

At the beginning of an `\item` line (column zero or just before `\item`) it adds:

| Key | Command                 |
|-----|-------------------------|
| `n` | Next item               |
| `p` | Previous item           |
| `U` | Move item up            |
| `D` | Move item down          |
| `l` | Outdent item            |
| `r` | Indent item             |
| `-` | Cycle the list type     |

Change the keys with `latex-structure-speed-commands` and
`latex-structure-item-speed-commands`.

## Customization

Run `M-x customize-group RET latex-structure RET` to see all options.
The most useful are `latex-structure-section-levels`,
`latex-structure-list-environments`,
`latex-structure-refile-adjust-levels`, and
`latex-structure-indirect-buffer-display`.

## Documentation

* [Getting started](docs/guides/getting-started.md) takes five minutes.
* The manual is written for the Info reader of Emacs.
  Its source is `docs/latex-structure.org`.
* The [API reference](docs/api/latex-structure-api.md) is generated from the docstrings by `make docs-api`.

### Reading the manual in Emacs

Build the manual and its menu entry once.
You need `makeinfo` from the Texinfo package.

```sh
make install-info
```

Add the `docs` folder to the Info search path in your init file.

```elisp
(add-to-list 'Info-directory-list "~/path/to/latex-structure/docs")
```

After a restart, type `C-h i m LaTeX Structure RET`.
Inside the manual, `i` looks up a command, an option, or a key in one of the four indexes.
For example, `i C-c / RET` jumps to the section about sparse trees.

To read the manual without installing it, type `C-u C-h i` and give the path of `docs/latex-structure.info`.
To read it in a browser, run `make docs` and open `docs/site/manual.html`.

## Development

```sh
make install-test-deps   # clone package-lint, AUCTeX, undercover
make test                # run the ERT tests
make coverage            # line coverage with undercover
make lint                # byte-compile, checkdoc, package-lint, format check
make spell               # spelling with codespell
make links               # links in the README and the documentation
make check               # lint, test, spell, and links in one step
make docs                # Info manual, HTML manual, API reference
make docs-check          # docstring coverage
```
## Sources of funding

- NIH: R01 CA242845
- NIH: R01 AI088011
- NIH: P30 CA225520 (PI: R. Mannel)
- NIH: P20 GM103640 and P30 GM145423 (PI: A. West)


Emacs Lisp has no separate type checker.
The byte compiler fills that role, and `make lint` treats each of its warnings as an error.

## Update history

| Version | Changes | Date |
|:--------|:--------|:-----|
| Unreleased | Readability refactor with no change in behavior. Long functions (refile, sparse tree, indent and outdent of list items, the project file walk) were split into small, documented helpers with clearer variable names. 32 new tests pin the exact text and point after each command (75 tests, 97% line coverage). New `make` targets `lint-format`, `spell`, `links`, `check`, and `install-info`. The Info manual gained separate key, command, and variable indexes, menu descriptions, sections on installing and reading the manual, and a copy of the GNU Free Documentation License. The MELPA recipe now ships the manual. Four GIF animations and an image license. New "Related packages" section. | 2026-12-20 |
| 0.1.0 | First version. Refile and goto across the files of a document, section in an indirect buffer, sparse tree, list item commands, Org-style Meta-arrow keys, and speed keys for latex-speed-commands. | 2026-11-12 |

## Related packages

Other Emacs Lisp packages from MooersLab for writing in LaTeX are listed below.

- [latex-speed-commands-el](https://github.com/MooersLab/latex-speed-commands-el) is an analog of org-mode speed commands for LaTeX.
- [latex-babel-el](https://github.com/MooersLab/latex-babel-el) runs code blocks in LaTeX documents in the style of Org Babel.
- [latex-tempo](https://github.com/MooersLab/latex-tempo) inserts LaTeX templates in the style of org-tempo, such as `<f` and TAB for a figure.
- [latex-fold-subsection-el](https://github.com/MooersLab/latex-fold-subsection-el) folds nested sections in LaTeX.
- [latex-index-pulldown-el](https://github.com/MooersLab/latex-index-pulldown-el) adds a table-of-contents pulldown menu to LaTeX buffers.
- [beamer-section-fold](https://github.com/MooersLab/beamer-section-fold) folds the sections of beamer slides.
- [beamer-slides-el](https://github.com/MooersLab/beamer-slides-el) assembles beamer slideshows.
- [latex-parser-skill-el](https://github.com/MooersLab/latex-parser-skill-el) parses prose into subsections of a LaTeX document with a Claude skill.
- [restore-latex-backslashes-el](https://github.com/MooersLab/restore-latex-backslashes-el) restores lost backslashes in LaTeX buffers and files.
- [extract-index-el](https://github.com/MooersLab/extract-index-el), [extract-list-el](https://github.com/MooersLab/extract-list-el) and [extract-word-el](https://github.com/MooersLab/extract-word-el) pull index keys, lists, or a search term with its context out of many LaTeX files.
- [expand-contractions-el](https://github.com/MooersLab/expand-contractions-el) expands English contractions in a buffer or in files.
- [grammar-card-el](https://github.com/MooersLab/grammar-card-el) shows grammar suggestions from LanguageTool in pop-up cards.

## Sources of funding

- NIH: R01 CA242845
- NIH: R01 AI088011
- NIH: P30 CA225520 (PI: R. Mannel)
- NIH: P20 GM103640 and P30 GM145423 (PI: A. West)


## License

- **Code.** The Emacs Lisp files and the tests are licensed under the [GNU General Public License, version 3 or later](LICENSE).
- **Manual.** The Info manual is licensed under the GNU Free Documentation License, version 1.3 or later. A copy is in `docs/fdl.texi` and in the manual itself.
- **Images.** The animations in `images/` are licensed under the [Creative Commons Attribution 4.0 International License](images/LICENSE) (CC BY 4.0).

Copyright (C) 2026 Blaine Mooers.
