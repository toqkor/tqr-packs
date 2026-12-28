# Document Conversion & Extraction

This reference describes tools and scripts for processing various file formats in the `content/` and `pack/` directories.

## Supported Operations

### 1. PDF Processing
- **Text Extraction:** Use `pack extract register` to extract structured data from PDF registers.
- **Conversion:** `pack pdf-to-txt` (via CLI) or `pack/converters/pdf_to_doc.py` for format changes.
- **Images:** `pack extract images` can be used to pull assets from documents.

### 2. Word (DOCX/RTF) Processing
- **Conversion:** `pack/converters/convert_docx.py` handles bulk conversions.
- **Styling:** `pack add-passport` (CLI) applies project-specific formatting.
- **Markdown:** `pack/converters/md_to_tsv.py` converts Markdown sources to structured text.

### 3. Data Cleanup
- Scripts like `pack/text_utils/restore_markdown.py` are available for fixing encoding or formatting issues after bulk processing.
