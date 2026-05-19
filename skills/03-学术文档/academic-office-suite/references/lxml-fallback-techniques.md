# lxml Fallback Techniques for Office Documents

## Problem

The `~/venvs/pdf2zh/` virtual environment has a broken `lxml` installation. Both `python-docx` and `python-pptx` fail with:

```
ImportError: cannot import name 'etree' from 'lxml'
```

`pip install --force-reinstall lxml` does NOT fix this — the package installs but `etree` cannot be imported. Root cause unclear, possibly a C extension build issue on the specific platform.

## Tested Fallbacks

### 1. pandoc (docx only)
```bash
pandoc "file.docx" -t plain --wrap=none
```
- Preserves paragraph structure
- Renders tables as ASCII art
- Does NOT support .pptx (returns "Unknown input format pptx")

### 2. zipfile + xml.etree.ElementTree (docx + pptx)

Both .docx and .pptx are ZIP archives with XML content. Python's stdlib `xml.etree.ElementTree` works without lxml.

**docx structure**:
- `word/document.xml` — main content
- Text nodes: `{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t`

**pptx structure**:
- `ppt/slides/slide1.xml`, `slide2.xml`, ...
- Text nodes: `{http://schemas.openxmlformats.org/drawingml/2006/main}t`

### 3. LibreOffice headless (not tested this session)
```bash
libreoffice --headless --convert-to txt "file.docx"
```
Should work if LibreOffice is installed, but heavier than the above options.

## Verified: 2026-05-07 on pdf2zh venv (Python 3.12, lxml 6.1.0)
