# aporia-paper

Thesis document of the [aporia](https://github.com/ShyVortex/aporia) project.

## Layout

- `main.tex`, `macro.tex`, `Thesis.cls`: document, commands and class
- `Chapters/`: one file per chapter
- `references.bib`: bibliography
- `figs/`: hand-made figures; `figs/generated/`: figures copied from the project
- `scripts/`: figure synchronisation

## Build

LaTeX runs in a Fedora container through [Distrobox](https://distrobox.it/), so
nothing has to be installed on the host apart from Distrobox, a container manager
(Docker or Podman) and [TeXstudio](https://texstudio.org/).

### Container setup

Create the container (skip this line if `tex-env` already exists):

```bash
distrobox create -n tex-env -i fedora:latest
```

Install the LaTeX packages the thesis needs:

```bash
distrobox enter tex-env -- sudo dnf install -y texlive-scheme-medium texlive-bibtex \
  'tex(adjustbox.sty)' 'tex(algorithmic.sty)' 'tex(biblatex.sty)' 'tex(booktabs.sty)' \
  'tex(caption.sty)' 'tex(csquotes.sty)' 'tex(enumitem.sty)' 'tex(etoolbox.sty)' \
  'tex(floatbytocbasic.sty)' 'tex(footmisc.sty)' 'tex(mathpazo.sty)' 'tex(multirow.sty)' \
  'tex(parskip.sty)' 'tex(scrhack.sty)' 'tex(setspaceenhanced.sty)' 'tex(siunitx.sty)' \
  'tex(tcolorbox.sty)' 'tex(xspace.sty)'
```

### TeXstudio

In **Options > Configure TeXstudio**, with **Show Advanced Options** checked:

1. In **Commands**, set:
   - **PdfLaTeX:**
     `distrobox enter tex-env -- pdflatex -synctex=1 -interaction=nonstopmode %.tex`
   - **BibTeX:** `distrobox enter tex-env -- bibtex %`
2. In **Build**, set **Default Bibliography Tool** to BibTeX.

If TeXstudio is installed as a Flatpak, put `flatpak-spawn --host` in front of
both commands and give it permission to reach the host:

```bash
flatpak override --user --talk-name=org.freedesktop.Flatpak org.texstudio.TeXstudio
```

The first lines of `main.tex` select pdfLaTeX for this document, so the default
compiler of TeXstudio can stay as it is. Open `main.tex` and press F5.

### Terminal

```bash
distrobox enter tex-env -- sh -c 'pdflatex main && bibtex main && pdflatex main && pdflatex main'
```

## Figures

This folder is expected inside the project repository (`aporia/paper/`). List the
figures in `scripts/figures.txt`, then run:

    python3 scripts/sync_figures.py

Use `--project PATH` if the project is somewhere else. Do not edit the files in
`figs/generated/`: regenerate them in the project and copy them again.
`figs/generated/PROVENANCE.txt` records the project commit they come from.
