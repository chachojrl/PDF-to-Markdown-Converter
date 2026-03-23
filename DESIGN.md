# PDF to Markdown Converter - Technical Design Document

## Project Overview

A robust Python script that converts PDF files to Markdown format with comprehensive quality verification. The system handles mixed content including text-based PDFs, scanned documents requiring OCR, complex layouts with tables and multi-column text, and images.

## Architecture Overview

```mermaid
graph TD
    A[PDF Input] --> B[PDF Analyzer]
    B --> C{Content Type Detection}
    C -->|Text-based| D[Text Extractor]
    C -->|Scanned/Image| E[OCR Engine]
    C -->|Mixed| F[Hybrid Processor]
    D --> G[Content Parser]
    E --> G
    F --> G
    G --> H[Markdown Converter]
    H --> I[Image Handler]
    I --> J[Markdown Output]
    J --> K[Quality Verifier]
    K --> L{Verification Pass?}
    L -->|Yes| M[Success Report]
    L -->|No| N[Error Report with Details]
```

## Module Structure

```
pdf-2-md/
├── src/
│   ├── __init__.py
│   ├── main.py                 # CLI entry point
│   ├── pdf_analyzer.py         # PDF content type detection
│   ├── extractors/
│   │   ├── __init__.py
│   │   ├── text_extractor.py   # Text-based PDF extraction
│   │   ├── ocr_extractor.py    # OCR for scanned PDFs
│   │   ├── table_extractor.py  # Table detection and extraction
│   │   └── image_extractor.py  # Image extraction and handling
│   ├── converters/
│   │   ├── __init__.py
│   │   ├── markdown_converter.py  # Main conversion logic
│   │   ├── structure_parser.py    # Parse PDF structure
│   │   └── formatter.py           # Markdown formatting utilities
│   ├── verifiers/
│   │   ├── __init__.py
│   │   ├── quality_verifier.py    # Main verification orchestrator
│   │   ├── content_validator.py   # Content comparison
│   │   ├── structure_validator.py # Structure validation
│   │   └── similarity_scorer.py   # Similarity metrics
│   └── utils/
│       ├── __init__.py
│       ├── logger.py              # Logging configuration
│       ├── config.py              # Configuration management
│       └── file_handler.py        # File I/O utilities
├── tests/
│   ├── __init__.py
│   ├── test_extractors.py
│   ├── test_converters.py
│   ├── test_verifiers.py
│   └── fixtures/                  # Sample PDFs for testing
├── output/                        # Default output directory
│   ├── markdown/                  # Converted MD files
│   ├── images/                    # Extracted images
│   └── reports/                   # Verification reports
├── requirements.txt
├── setup.py
├── README.md
├── DESIGN.md
└── .gitignore
```

## Recommended Python Libraries

### PDF Processing Libraries

#### 1. **PyMuPDF (fitz)** - Primary PDF Library
- **Purpose**: Main PDF parsing and text extraction
- **Justification**: 
  - Fast and efficient for text extraction
  - Excellent support for complex layouts
  - Can extract images and metadata
  - Handles multi-column text well
  - Good table detection capabilities
- **Version**: `>=1.23.0`

#### 2. **pdfplumber** - Table Extraction Specialist
- **Purpose**: Advanced table detection and extraction
- **Justification**:
  - Superior table extraction compared to other libraries
  - Precise cell boundary detection
  - Works well with PyMuPDF for comprehensive coverage
- **Version**: `>=0.10.0`

#### 3. **Tesseract OCR + pytesseract** - OCR Engine
- **Purpose**: Extract text from scanned PDFs and images
- **Justification**:
  - Industry-standard OCR engine
  - Supports 100+ languages
  - High accuracy for printed text
  - Free and open-source
- **Version**: `pytesseract>=0.3.10`
- **System Dependency**: Requires Tesseract-OCR installation

#### 4. **pdf2image** - PDF to Image Conversion
- **Purpose**: Convert PDF pages to images for OCR processing
- **Justification**:
  - Required for OCR pipeline
  - Reliable conversion with good quality
  - Works seamlessly with Tesseract
- **Version**: `>=1.16.0`
- **System Dependency**: Requires poppler-utils

### Markdown Generation

#### 5. **python-markdown** - Markdown Processing
- **Purpose**: Validate and process generated Markdown
- **Justification**:
  - Standard Python Markdown library
  - Useful for verification phase
  - Can render to HTML for comparison
- **Version**: `>=3.5.0`

### Quality Verification Libraries

#### 6. **difflib** (Standard Library)
- **Purpose**: Text comparison and similarity scoring
- **Justification**: Built-in, no external dependency

#### 7. **Levenshtein** (python-Levenshtein)
- **Purpose**: Advanced string similarity metrics
- **Justification**:
  - Fast edit distance calculations
  - Useful for content comparison
- **Version**: `>=0.23.0`

#### 8. **BeautifulSoup4** - HTML Parsing
- **Purpose**: Parse rendered Markdown for structure validation
- **Justification**:
  - Robust HTML/XML parsing
  - Useful for comparing structure
- **Version**: `>=4.12.0`

### Image Processing

#### 9. **Pillow (PIL)** - Image Manipulation
- **Purpose**: Image processing and optimization
- **Justification**:
  - Standard Python imaging library
  - Resize, convert, and optimize extracted images
- **Version**: `>=10.0.0`

#### 10. **opencv-python** - Advanced Image Processing
- **Purpose**: Image preprocessing for better OCR
- **Justification**:
  - Noise reduction
  - Contrast enhancement
  - Deskewing
- **Version**: `>=4.8.0`

### Utilities

#### 11. **click** - CLI Framework
- **Purpose**: Command-line interface
- **Justification**:
  - Clean, intuitive CLI creation
  - Automatic help generation
  - Parameter validation
- **Version**: `>=8.1.0`

#### 12. **tqdm** - Progress Bars
- **Purpose**: Visual progress indication
- **Justification**:
  - User-friendly progress tracking
  - Minimal overhead
- **Version**: `>=4.66.0`

#### 13. **pyyaml** - Configuration
- **Purpose**: Configuration file management
- **Justification**:
  - Human-readable config format
  - Easy to parse and modify
- **Version**: `>=6.0.0`

## Processing Flow

### Phase 1: PDF Analysis

```mermaid
flowchart TD
    A[Load PDF] --> B[Analyze Document]
    B --> C{Check Content Type}
    C -->|Text Selectable| D[Text-based PDF]
    C -->|No Text| E[Scanned PDF]
    C -->|Mixed| F[Hybrid PDF]
    D --> G[Count Pages]
    E --> G
    F --> G
    G --> H[Detect Tables]
    H --> I[Detect Images]
    I --> J[Create Processing Plan]
```

**Key Operations:**
1. Open PDF with PyMuPDF
2. Iterate through pages to detect:
   - Selectable text presence
   - Image-only pages
   - Tables and structured data
   - Multi-column layouts
3. Generate processing strategy based on content

### Phase 2: Content Extraction

```mermaid
flowchart TD
    A[Processing Plan] --> B{Page Type}
    B -->|Text Page| C[Extract with PyMuPDF]
    B -->|Scanned Page| D[Convert to Image]
    B -->|Mixed Page| E[Hybrid Extraction]
    D --> F[Preprocess Image]
    F --> G[Apply OCR]
    C --> H[Parse Structure]
    G --> H
    E --> H
    H --> I[Extract Tables]
    I --> J[Extract Images]
    J --> K[Combine Content]
```

**Key Operations:**

**Text Extraction:**
- Use PyMuPDF's `get_text()` with layout preservation
- Detect headings by font size and weight
- Identify lists by indentation and markers
- Preserve paragraph structure

**OCR Processing:**
1. Convert PDF page to high-resolution image (300 DPI)
2. Preprocess with OpenCV:
   - Convert to grayscale
   - Apply adaptive thresholding
   - Denoise
   - Deskew if needed
3. Run Tesseract OCR with language detection
4. Post-process OCR output for better accuracy

**Table Extraction:**
- Use pdfplumber for table detection
- Extract table structure (rows, columns, cells)
- Convert to Markdown table format
- Handle merged cells and complex layouts

**Image Handling:**
- Extract images with PyMuPDF
- Save to output/images/ directory
- Generate unique filenames
- For images with text:
  - Run OCR to extract text
  - Include both image reference and extracted text
- Optimize images (resize if too large, convert format)

### Phase 3: Markdown Conversion

```mermaid
flowchart TD
    A[Extracted Content] --> B[Structure Analysis]
    B --> C[Identify Headings]
    C --> D[Format Lists]
    D --> E[Convert Tables]
    E --> F[Insert Images]
    F --> G[Format Code Blocks]
    G --> H[Add Links]
    H --> I[Generate Markdown]
    I --> J[Post-process]
    J --> K[Save to File]
```

**Conversion Rules:**

1. **Headings**: 
   - Detect by font size (larger = higher level)
   - Convert to `#`, `##`, `###`, etc.
   - Maximum 6 levels

2. **Paragraphs**:
   - Preserve line breaks
   - Add blank lines between paragraphs

3. **Lists**:
   - Detect bullet points and numbered lists
   - Maintain indentation for nested lists
   - Convert to `-` or `1.` format

4. **Tables**:
   - Convert to Markdown table syntax
   - Align columns properly
   - Handle header rows

5. **Images**:
   - Format: `![alt text](path/to/image.png)`
   - Include OCR text as caption if available
   - Use relative paths

6. **Emphasis**:
   - Bold text: `**text**`
   - Italic text: `*text*`
   - Detect from PDF font properties

7. **Code Blocks**:
   - Detect monospace fonts
   - Wrap in triple backticks

### Phase 4: Quality Verification

```mermaid
flowchart TD
    A[Markdown Output] --> B[Content Verification]
    A --> C[Structure Verification]
    A --> D[Similarity Scoring]
    B --> E[Character Count Check]
    B --> F[Word Count Check]
    B --> G[Special Characters Check]
    C --> H[Heading Count]
    C --> I[List Detection]
    C --> J[Table Validation]
    D --> K[Text Similarity Score]
    D --> L[Layout Similarity]
    E --> M{All Checks Pass?}
    F --> M
    G --> M
    H --> M
    I --> M
    J --> M
    K --> M
    L --> M
    M -->|Yes| N[Generate Success Report]
    M -->|No| O[Generate Error Report]
```

**Verification Metrics:**

#### 1. Content Verification
- **Character Count Comparison**:
  - Extract text from original PDF
  - Count characters in Markdown (excluding formatting)
  - Threshold: ±5% difference acceptable
  
- **Word Count Comparison**:
  - Compare word counts
  - Threshold: ±3% difference acceptable

- **Special Characters**:
  - Verify preservation of special characters
  - Check for encoding issues

#### 2. Structure Verification
- **Heading Count**:
  - Count headings in PDF (by font size)
  - Count headings in Markdown
  - Should match within ±1

- **List Detection**:
  - Verify all lists were converted
  - Check list item counts

- **Table Validation**:
  - Verify table count matches
  - Check row and column counts
  - Validate table structure

- **Image References**:
  - Verify all images extracted
  - Check image references in Markdown
  - Validate image file existence

#### 3. Similarity Scoring
- **Text Similarity**:
  - Use Levenshtein distance
  - Calculate similarity ratio
  - Threshold: >85% similarity required

- **Layout Similarity**:
  - Compare structural elements order
  - Verify section sequence
  - Check for missing sections

#### 4. Verification Report
Generate JSON report with:
```json
{
  "pdf_file": "input.pdf",
  "markdown_file": "output.md",
  "timestamp": "2026-03-23T08:40:00Z",
  "overall_score": 92.5,
  "passed": true,
  "metrics": {
    "content": {
      "character_count_diff": 2.3,
      "word_count_diff": 1.8,
      "special_chars_preserved": true
    },
    "structure": {
      "heading_count_match": true,
      "list_count_match": true,
      "table_count_match": true,
      "image_count_match": true
    },
    "similarity": {
      "text_similarity": 89.7,
      "layout_similarity": 95.2
    }
  },
  "warnings": [],
  "errors": []
}
```

## Error Handling Strategy

### 1. PDF Reading Errors
- **Corrupted PDF**: Log error, attempt repair with PyMuPDF
- **Password Protected**: Prompt for password or skip
- **Unsupported Format**: Log error, provide clear message

### 2. Extraction Errors
- **OCR Failure**: Log warning, mark page as problematic
- **Table Extraction Failure**: Fall back to text extraction
- **Image Extraction Failure**: Log warning, continue processing

### 3. Conversion Errors
- **Invalid Characters**: Replace with safe alternatives
- **Formatting Issues**: Log warning, use fallback formatting

### 4. Verification Errors
- **Low Similarity Score**: Generate detailed report
- **Missing Content**: Highlight specific issues
- **Structure Mismatch**: Provide comparison details

## Logging Strategy

### Log Levels
- **DEBUG**: Detailed processing information
- **INFO**: Progress updates, successful operations
- **WARNING**: Non-critical issues, fallback operations
- **ERROR**: Critical failures, processing errors
- **CRITICAL**: System failures

### Log Format
```
[2026-03-23 09:40:00] [INFO] [pdf_analyzer] Analyzing PDF: document.pdf (15 pages)
[2026-03-23 09:40:01] [DEBUG] [text_extractor] Extracting text from page 1
[2026-03-23 09:40:02] [WARNING] [ocr_extractor] Low confidence on page 3: 65%
[2026-03-23 09:40:05] [INFO] [markdown_converter] Conversion complete: output.md
[2026-03-23 09:40:06] [INFO] [quality_verifier] Verification score: 92.5%
```

### Log Files
- `logs/pdf2md.log`: Main application log
- `logs/pdf2md_error.log`: Error-only log
- Rotate logs daily, keep 30 days

## Configuration Management

### config.yaml
```yaml
# PDF Processing
pdf:
  dpi: 300  # Resolution for image conversion
  max_pages: 1000  # Maximum pages to process
  
# OCR Settings
ocr:
  language: "eng"  # Tesseract language
  confidence_threshold: 60  # Minimum confidence %
  preprocessing:
    denoise: true
    deskew: true
    contrast_enhancement: true

# Image Handling
images:
  extract: true
  max_width: 1200  # Max image width in pixels
  max_height: 1200  # Max image height in pixels
  format: "png"  # Output format
  quality: 85  # JPEG quality (if applicable)
  
# Markdown Conversion
markdown:
  heading_detection: "font_size"  # or "font_weight"
  preserve_formatting: true
  table_format: "github"  # GitHub-flavored Markdown
  
# Quality Verification
verification:
  enabled: true
  thresholds:
    character_diff_percent: 5.0
    word_diff_percent: 3.0
    text_similarity_min: 85.0
    layout_similarity_min: 80.0
  generate_report: true
  
# Output
output:
  directory: "output"
  markdown_subdir: "markdown"
  images_subdir: "images"
  reports_subdir: "reports"
  overwrite: false  # Overwrite existing files
  
# Logging
logging:
  level: "INFO"  # DEBUG, INFO, WARNING, ERROR, CRITICAL
  file: "logs/pdf2md.log"
  console: true
  format: "[%(asctime)s] [%(levelname)s] [%(name)s] %(message)s"
```

## CLI Interface

### Command Structure
```bash
python -m src.main [OPTIONS] INPUT_PDF [OUTPUT_MD]
```

### Arguments
- `INPUT_PDF`: Path to input PDF file (required)
- `OUTPUT_MD`: Path to output Markdown file (optional, auto-generated if not provided)

### Options
```bash
Options:
  -o, --output-dir PATH          Output directory [default: ./output]
  -c, --config PATH              Configuration file [default: config.yaml]
  --no-ocr                       Disable OCR processing
  --no-images                    Skip image extraction
  --no-verify                    Skip quality verification
  --language TEXT                OCR language code [default: eng]
  --dpi INTEGER                  Image resolution for OCR [default: 300]
  --verbose                      Enable verbose logging
  --quiet                        Suppress console output
  --report                       Generate detailed verification report
  --pages TEXT                   Page range to process (e.g., "1-5,10,15-20")
  -h, --help                     Show this message and exit
```

### Usage Examples

**Basic conversion:**
```bash
python -m src.main document.pdf
```

**With custom output:**
```bash
python -m src.main document.pdf -o ./my_output/document.md
```

**Specific page range:**
```bash
python -m src.main document.pdf --pages "1-10,15,20-25"
```

**Disable OCR (text-only PDFs):**
```bash
python -m src.main document.pdf --no-ocr
```

**Custom configuration:**
```bash
python -m src.main document.pdf -c custom_config.yaml --verbose
```

**Generate detailed report:**
```bash
python -m src.main document.pdf --report
```

## Dependencies (requirements.txt)

```txt
# PDF Processing
PyMuPDF>=1.23.0
pdfplumber>=0.10.0
pdf2image>=1.16.0

# OCR
pytesseract>=0.3.10
opencv-python>=4.8.0
Pillow>=10.0.0

# Markdown Processing
python-markdown>=3.5.0
beautifulsoup4>=4.12.0

# Text Similarity
python-Levenshtein>=0.23.0

# CLI and Utilities
click>=8.1.0
tqdm>=4.66.0
pyyaml>=6.0.0

# Development (optional)
pytest>=7.4.0
pytest-cov>=4.1.0
black>=23.0.0
flake8>=6.1.0
mypy>=1.5.0
```

## System Dependencies

### Required External Tools

1. **Tesseract OCR**
   - Installation:
     - macOS: `brew install tesseract`
     - Ubuntu/Debian: `sudo apt-get install tesseract-ocr`
     - Windows: Download from GitHub releases
   
2. **Poppler Utils** (for pdf2image)
   - Installation:
     - macOS: `brew install poppler`
     - Ubuntu/Debian: `sudo apt-get install poppler-utils`
     - Windows: Download from GitHub releases

## Performance Considerations

### Optimization Strategies

1. **Parallel Processing**:
   - Process multiple pages concurrently
   - Use multiprocessing for OCR-heavy documents
   - Limit workers based on CPU cores

2. **Caching**:
   - Cache OCR results for repeated processing
   - Store intermediate results for large documents

3. **Memory Management**:
   - Process large PDFs in chunks
   - Release resources after each page
   - Monitor memory usage

4. **Progressive Output**:
   - Write Markdown incrementally
   - Provide progress updates
   - Allow interruption and resume

### Expected Performance

- **Text-based PDF**: ~1-2 seconds per page
- **Scanned PDF with OCR**: ~5-10 seconds per page
- **Complex layouts with tables**: ~3-5 seconds per page
- **Memory usage**: ~100-500 MB depending on PDF size

## Testing Strategy

### Unit Tests
- Test each extractor independently
- Test conversion functions
- Test verification metrics
- Mock PDF inputs

### Integration Tests
- Test complete pipeline
- Test with various PDF types
- Test error handling
- Test configuration loading

### Test Fixtures
- Sample text-based PDF
- Sample scanned PDF
- Sample PDF with tables
- Sample PDF with images
- Corrupted PDF for error testing

## Future Enhancements

### Phase 2 Features
1. **Batch Processing**: Process multiple PDFs in one command
2. **Watch Mode**: Monitor directory for new PDFs
3. **Web Interface**: Simple web UI for uploads
4. **Cloud Storage**: Support S3, Google Drive, etc.
5. **Format Options**: Export to other formats (HTML, DOCX)
6. **Language Detection**: Auto-detect OCR language
7. **Custom Templates**: User-defined Markdown templates
8. **Metadata Extraction**: Extract and include PDF metadata

### Advanced Features
1. **Machine Learning**: Improve layout detection with ML
2. **Form Recognition**: Extract form fields
3. **Annotation Preservation**: Keep PDF annotations
4. **Collaborative Editing**: Multi-user verification
5. **API Service**: RESTful API for conversions
6. **Plugin System**: Extensible architecture

## Security Considerations

1. **Input Validation**:
   - Validate PDF file integrity
   - Check file size limits
   - Sanitize file paths

2. **Output Sanitization**:
   - Escape special characters in Markdown
   - Validate image paths
   - Prevent directory traversal

3. **Resource Limits**:
   - Maximum file size
   - Maximum processing time
   - Memory limits

4. **Privacy**:
   - No external API calls by default
   - Local processing only
   - Optional telemetry (opt-in)

## Success Criteria

The PDF to Markdown converter will be considered successful when:

1. **Functionality**:
   - ✅ Converts text-based PDFs with >95% accuracy
   - ✅ Handles scanned PDFs with OCR (>85% accuracy)
   - ✅ Extracts and preserves tables
   - ✅ Extracts images and references them correctly
   - ✅ Maintains document structure (headings, lists, etc.)

2. **Quality Verification**:
   - ✅ Provides comprehensive verification reports
   - ✅ Achieves >90% similarity scores on test documents
   - ✅ Identifies and reports conversion issues

3. **Usability**:
   - ✅ Simple CLI interface
   - ✅ Clear error messages
   - ✅ Progress indication for long operations
   - ✅ Configurable via YAML file

4. **Performance**:
   - ✅ Processes text PDFs at >1 page/second
   - ✅ Handles documents up to 1000 pages
   - ✅ Memory usage stays under 1GB

5. **Reliability**:
   - ✅ Handles errors gracefully
   - ✅ Provides detailed logging
   - ✅ Recovers from partial failures

## Conclusion

This design provides a robust, scalable architecture for converting PDFs to Markdown with comprehensive quality verification. The modular structure allows for easy maintenance and future enhancements, while the chosen libraries provide the best balance of functionality, performance, and reliability.

The system is designed to handle the full spectrum of PDF types, from simple text documents to complex scanned materials with tables and images, while maintaining high conversion quality through multi-stage verification.