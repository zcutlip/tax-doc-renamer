# Tax Document File Renamer

A command-line tool for renaming tax documents according to a standardized naming convention.

**Project Home**: https://codeberg.org/zcutlip/tax-doc-renamer

<div style="text-align: center">
  <img src="assets/screen-recording.gif" alt="Screen recodring of the renaming script in use."/>
</div>

## Usage

```bash
./tax-file-renamer.py [options]
```

### Options

| Option | Description |
|--------|-------------|
| `-f, --file` | Path to file, glob pattern, or directory (can be specified multiple times) |
| `-o, --output` | Output directory for renamed files (default: `./output/`) |
| `--move` | Rename/move original files instead of copying |
| `--ext` | Additional extensions to allow (comma-separated, e.g., `docx,txt`) |

### Examples

Interactive mode (prompts for file path):
```bash
./tax-file-renamer.py
```

Process a single file:
```bash
./tax-file-renamer.py -f document.pdf
```

Process multiple files using a glob pattern:
```bash
./tax-file-renamer.py -f "/path/to/tax-docs/*.pdf"
```

Process all files in a directory:
```bash
./tax-file-renamer.py -f /path/to/tax-docs/ -o ./renamed/
```

Rename files in place (move instead of copy):
```bash
./tax-file-renamer.py -f document.pdf --move
```

Process PDF and DOCX files:
```bash
./tax-file-renamer.py -f /path/to/docs/ --ext docx
```

## File Filtering

The script automatically skips:
- **System files**: `.DS_Store`, `Thumbs.db`, `desktop.ini`, `.localized`
- **Non-PDF files** (unless overridden with `--ext`)

Skipped files are reported to help you identify what was excluded.

## Supported Form Types

- 1095-A
- 1095-B
- 1095-C
- 1098-E
- 1098-I
- 1098-T
- 1099-B
- 1099-C
- 1099-CON
- 1099-DIV
- 1099-G
- 1099-INT
- 1099-K
- 1099-MISC
- 1099-NEC
- 1099-R
- 1099-S
- 1099-SA
- 3921
- 3922
- 5498
- K-1
- SSA-1099
- W-2
- W-2G

## Naming Convention

See [2025-tax-document-naming-convention.md](2025-tax-document-naming-convention.md) for the complete file naming specification.
