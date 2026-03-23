# PDF to Markdown Converter - Usage Guide

## Installation

### 1. Install System Dependencies

#### macOS
```bash
brew install tesseract poppler
```

#### Ubuntu/Debian
```bash
sudo apt-get update
sudo apt-get install tesseract-ocr poppler-utils
```

#### Windows
- Download and install Tesseract from: https://github.com/UB-Mannheim/tesseract/wiki
- Download and install Poppler from: https://github.com/oschwartz10612/poppler-windows/releases

### 2. Install Python Dependencies

```bash
# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Verify Installation

```bash
# Check Tesseract
tesseract --version

# Check Python packages
python -c "import fitz, pdfplumber, pytesseract; print('All packages installed!')"
```

## Basic Usage

### Simple Conversion

```bash
python pdf2md.py document.pdf
```

This will:
- Analyze the PDF
- Extract text, tables, and images
- Convert to Markdown
- Save to `output/markdown/document.md`
- Generate quality verification report

### Specify Output File

```bash
python pdf2md.py document.pdf output.md
```

### Custom Output Directory

```bash
python pdf2md.py document.pdf -o ./my_output/
```

## Advanced Usage

### Process Specific Pages

```bash
# Pages 1-5
python pdf2md.py document.pdf --pages "1-5"

# Pages 1-5, 10, and 15-20
python pdf2md.py document.pdf --pages "1-5,10,15-20"
```

### Disable OCR (for text-only PDFs)

```bash
python pdf2md.py document.pdf --no-ocr
```

### Skip Image Extraction

```bash
python pdf2md.py document.pdf --no-images
```

### Skip Quality Verification

```bash
python pdf2md.py document.pdf --no-verify
```

### Custom OCR Language

```bash
# Spanish
python pdf2md.py document.pdf --language spa

# French
python pdf2md.py document.pdf --language fra

# Multiple languages
python pdf2md.py document.pdf --language eng+spa
```

### Adjust OCR Quality

```bash
# Higher DPI for better quality (slower)
python pdf2md.py document.pdf --dpi 600

# Lower DPI for faster processing
python pdf2md.py document.pdf --dpi 150
```

### Verbose Output

```bash
python pdf2md.py document.pdf --verbose
```

### Quiet Mode

```bash
python pdf2md.py document.pdf --quiet
```

### Generate Detailed Report

```bash
python pdf2md.py document.pdf --report
```

### Custom Configuration

```bash
python pdf2md.py document.pdf -c custom_config.yaml
```

## Configuration

Edit `config.yaml` to customize default behavior:

```yaml
# PDF Processing
pdf:
  dpi: 300
  max_pages: 1000

# OCR Settings
ocr:
  language: "eng"
  confidence_threshold: 60
  preprocessing:
    denoise: true
    deskew: true
    contrast_enhancement: true

# Image Handling
images:
  extract: true
  max_width: 1200
  max_height: 1200
  format: "png"
  quality: 85

# Verification Thresholds
verification:
  enabled: true
  thresholds:
    character_diff_percent: 5.0
    word_diff_percent: 3.0
    text_similarity_min: 85.0
    layout_similarity_min: 80.0
```

## Output Structure

```
output/
├── markdown/
│   └── document.md          # Converted Markdown file
├── images/
│   ├── page_1_img_1.png    # Extracted images
│   ├── page_2_img_1.png
│   └── ...
└── reports/
    └── document_report.json # Quality verification report
```

## Examples

### Example 1: Academic Paper

```bash
python pdf2md.py research_paper.pdf --dpi 300 --report
```

### Example 2: Scanned Document

```bash
python pdf2md.py scanned_doc.pdf --language eng --dpi 600 --verbose
```

### Example 3: Presentation Slides

```bash
python pdf2md.py slides.pdf --no-ocr --pages "1-20"
```

### Example 4: Technical Manual

```bash
python pdf2md.py manual.pdf -o ./docs/ --report
```

### Example 5: Batch Processing

```bash
for pdf in *.pdf; do
    python pdf2md.py "$pdf" --quiet
done
```

## Troubleshooting

### Issue: "Tesseract not found"

**Solution:** Install Tesseract and ensure it's in your PATH.

```bash
# macOS
brew install tesseract

# Ubuntu
sudo apt-get install tesseract-ocr

# Verify
tesseract --version
```

### Issue: "poppler not found"

**Solution:** Install poppler-utils.

```bash
# macOS
brew install poppler

# Ubuntu
sudo apt-get install poppler-utils
```

### Issue: Low OCR accuracy

**Solutions:**
1. Increase DPI: `--dpi 600`
2. Check document quality
3. Try different language: `--language eng+fra`
4. Enable preprocessing in config.yaml

### Issue: Out of memory

**Solutions:**
1. Process fewer pages: `--pages "1-50"`
2. Reduce image quality in config.yaml
3. Disable image extraction: `--no-images`

### Issue: Slow processing

**Solutions:**
1. Disable OCR for text PDFs: `--no-ocr`
2. Lower DPI: `--dpi 150`
3. Process specific pages only

## Tips for Best Results

1. **Text-based PDFs**: Use `--no-ocr` for faster processing
2. **Scanned documents**: Use higher DPI (300-600) for better OCR
3. **Large documents**: Process in batches using `--pages`
4. **Multiple languages**: Specify all languages: `--language eng+spa+fra`
5. **Quality verification**: Always review the generated report
6. **Custom needs**: Modify `config.yaml` for your specific requirements

## Getting Help

```bash
# Show all options
python pdf2md.py --help

# Check version
python pdf2md.py --version
```

## Performance Benchmarks

- **Text-based PDF**: ~1-2 seconds per page
- **Scanned PDF with OCR**: ~5-10 seconds per page
- **Complex layouts with tables**: ~3-5 seconds per page
- **Memory usage**: ~100-500 MB depending on PDF size

## License

This project is licensed under the MIT License.