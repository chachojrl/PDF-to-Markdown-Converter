# Contributing to PDF to Markdown Converter

First off, thank you for considering contributing to PDF to Markdown Converter! 🎉

It's people like you that make this tool better for everyone. We welcome contributions from developers of all skill levels.

## 📋 Table of Contents

- [Code of Conduct](#code-of-conduct)
- [How Can I Contribute?](#how-can-i-contribute)
- [Getting Started](#getting-started)
- [Development Workflow](#development-workflow)
- [Coding Standards](#coding-standards)
- [Testing Guidelines](#testing-guidelines)
- [Commit Message Guidelines](#commit-message-guidelines)
- [Pull Request Process](#pull-request-process)
- [Reporting Bugs](#reporting-bugs)
- [Suggesting Enhancements](#suggesting-enhancements)

## 📜 Code of Conduct

This project and everyone participating in it is governed by our commitment to providing a welcoming and inspiring community for all. By participating, you are expected to uphold this code.

### Our Standards

- ✅ Be respectful and inclusive
- ✅ Welcome newcomers and help them learn
- ✅ Focus on what is best for the community
- ✅ Show empathy towards other community members
- ❌ No harassment, trolling, or discriminatory behavior
- ❌ No spam or off-topic discussions

## 🤝 How Can I Contribute?

### 🐛 Reporting Bugs

Before creating bug reports, please check the [existing issues](https://github.com/yourusername/pdf-2-md/issues) to avoid duplicates.

**When reporting a bug, please include:**

- **Clear title and description**
- **Steps to reproduce** the issue
- **Expected behavior** vs **actual behavior**
- **Screenshots** if applicable
- **Environment details**:
  - OS (macOS, Linux, Windows)
  - Python version
  - Tesseract version
  - PDF characteristics (size, type, etc.)
- **Error messages** or logs
- **Sample PDF** if possible (ensure no sensitive data)

**Bug Report Template:**

```markdown
## Bug Description
A clear and concise description of the bug.

## Steps to Reproduce
1. Run command '...'
2. With file '...'
3. See error

## Expected Behavior
What you expected to happen.

## Actual Behavior
What actually happened.

## Environment
- OS: [e.g., macOS 13.0]
- Python: [e.g., 3.9.7]
- Tesseract: [e.g., 5.3.0]

## Additional Context
Any other relevant information.
```

### 💡 Suggesting Enhancements

Enhancement suggestions are tracked as GitHub issues. When creating an enhancement suggestion, please include:

- **Clear title and description**
- **Use case**: Why is this enhancement needed?
- **Proposed solution**: How should it work?
- **Alternatives considered**: Other approaches you've thought about
- **Additional context**: Screenshots, mockups, examples

**Enhancement Template:**

```markdown
## Enhancement Description
A clear description of the enhancement.

## Use Case
Why is this feature needed? What problem does it solve?

## Proposed Solution
How should this feature work?

## Alternatives Considered
What other approaches did you consider?

## Additional Context
Any other relevant information, mockups, or examples.
```

### 📝 Improving Documentation

Documentation improvements are always welcome! This includes:

- Fixing typos or clarifying existing docs
- Adding examples or use cases
- Translating documentation
- Creating tutorials or guides
- Improving code comments

## 🚀 Getting Started

### Prerequisites

1. **Fork the repository** on GitHub
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/yourusername/pdf-2-md.git
   cd pdf-2-md
   ```

3. **Set up the development environment**:
   ```bash
   # Create virtual environment
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   
   # Install dependencies
   pip install -r requirements.txt
   pip install -r requirements-dev.txt
   ```

4. **Install system dependencies**:
   ```bash
   # macOS
   brew install tesseract poppler
   
   # Ubuntu/Debian
   sudo apt-get install tesseract-ocr poppler-utils
   ```

5. **Create a branch** for your changes:
   ```bash
   git checkout -b feature/your-feature-name
   # or
   git checkout -b fix/your-bug-fix
   ```

## 🔄 Development Workflow

### 1. Make Your Changes

- Write clean, readable code
- Follow the coding standards (see below)
- Add tests for new functionality
- Update documentation as needed

### 2. Test Your Changes

```bash
# Run all tests
pytest tests/

# Run with coverage
pytest tests/ --cov=src --cov-report=html

# Run specific tests
pytest tests/unit/test_pdf_analyzer.py -v

# Check code quality
black src/ tests/
flake8 src/ tests/
mypy src/
```

### 3. Commit Your Changes

```bash
# Stage your changes
git add .

# Commit with a descriptive message
git commit -m "feat: add support for password-protected PDFs"

# Push to your fork
git push origin feature/your-feature-name
```

### 4. Create a Pull Request

- Go to the original repository on GitHub
- Click "New Pull Request"
- Select your fork and branch
- Fill out the PR template
- Wait for review

## 📏 Coding Standards

### Python Style Guide

We follow [PEP 8](https://pep8.org/) with some modifications:

- **Line length**: 100 characters (not 79)
- **Indentation**: 4 spaces (no tabs)
- **Quotes**: Double quotes for strings
- **Imports**: Organized and sorted with `isort`

### Code Formatting

We use **Black** for code formatting:

```bash
# Format all code
black src/ tests/

# Check formatting without changes
black src/ tests/ --check
```

### Linting

We use **flake8** for linting:

```bash
# Run linter
flake8 src/ tests/

# Configuration in setup.cfg
```

### Type Hints

We use **mypy** for type checking:

```bash
# Run type checker
mypy src/

# Add type hints to new code
def process_pdf(file_path: str, config: Dict[str, Any]) -> bool:
    ...
```

### Code Structure

```python
"""Module docstring explaining purpose."""

import standard_library
import third_party_library

from local_module import something

# Constants
MAX_PAGES = 1000
DEFAULT_DPI = 300


class MyClass:
    """Class docstring."""
    
    def __init__(self, param: str):
        """Initialize with param."""
        self.param = param
    
    def public_method(self) -> str:
        """Public method docstring."""
        return self._private_method()
    
    def _private_method(self) -> str:
        """Private method docstring."""
        return self.param


def public_function(arg: str) -> bool:
    """
    Function docstring with description.
    
    Args:
        arg: Description of argument
        
    Returns:
        Description of return value
        
    Raises:
        ValueError: When arg is invalid
    """
    if not arg:
        raise ValueError("arg cannot be empty")
    return True
```

### Documentation

- **Docstrings**: Use Google-style docstrings
- **Comments**: Explain "why", not "what"
- **Type hints**: Add to all function signatures
- **README**: Update if adding features

## 🧪 Testing Guidelines

### Test Structure

```
tests/
├── unit/                    # Unit tests
│   ├── test_pdf_analyzer.py
│   ├── test_extractors.py
│   └── test_converters.py
├── integration/             # Integration tests
│   └── test_integration.py
└── fixtures/                # Test data
    └── sample_pdfs/
```

### Writing Tests

```python
import pytest
from src.pdf_analyzer import PDFAnalyzer


class TestPDFAnalyzer:
    """Test suite for PDFAnalyzer."""
    
    def test_analyze_text_pdf(self, sample_text_pdf):
        """Test analyzing text-based PDF."""
        analyzer = PDFAnalyzer()
        result = analyzer.analyze(sample_text_pdf)
        
        assert result.is_text_based
        assert result.page_count > 0
        assert not result.requires_ocr
    
    def test_analyze_scanned_pdf(self, sample_scanned_pdf):
        """Test analyzing scanned PDF."""
        analyzer = PDFAnalyzer()
        result = analyzer.analyze(sample_scanned_pdf)
        
        assert not result.is_text_based
        assert result.requires_ocr
    
    @pytest.mark.parametrize("dpi,expected", [
        (150, "low"),
        (300, "medium"),
        (600, "high"),
    ])
    def test_quality_levels(self, dpi, expected):
        """Test different quality levels."""
        analyzer = PDFAnalyzer(dpi=dpi)
        assert analyzer.quality_level == expected
```

### Test Coverage

- Aim for **>80% code coverage**
- Test edge cases and error conditions
- Use fixtures for common test data
- Mock external dependencies

### Running Tests

```bash
# Run all tests
pytest tests/

# Run with coverage report
pytest tests/ --cov=src --cov-report=html
open htmlcov/index.html

# Run specific test file
pytest tests/unit/test_pdf_analyzer.py

# Run tests matching pattern
pytest tests/ -k "test_analyze"

# Run with verbose output
pytest tests/ -v

# Run with print statements
pytest tests/ -s
```

## 📝 Commit Message Guidelines

We follow [Conventional Commits](https://www.conventionalcommits.org/):

### Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

### Types

- **feat**: New feature
- **fix**: Bug fix
- **docs**: Documentation changes
- **style**: Code style changes (formatting, etc.)
- **refactor**: Code refactoring
- **test**: Adding or updating tests
- **chore**: Maintenance tasks
- **perf**: Performance improvements

### Examples

```bash
# Feature
git commit -m "feat(ocr): add support for multiple languages"

# Bug fix
git commit -m "fix(table): correct table border detection"

# Documentation
git commit -m "docs(readme): add installation instructions for Windows"

# Refactoring
git commit -m "refactor(extractor): simplify text extraction logic"

# With body
git commit -m "feat(cli): add batch processing support

- Add --batch flag for processing multiple files
- Implement parallel processing with multiprocessing
- Add progress bar for batch operations

Closes #123"
```

## 🔀 Pull Request Process

### Before Submitting

- ✅ Code follows style guidelines
- ✅ Tests pass locally
- ✅ New tests added for new features
- ✅ Documentation updated
- ✅ Commit messages follow guidelines
- ✅ No merge conflicts with main branch

### PR Template

```markdown
## Description
Brief description of changes.

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] Unit tests pass
- [ ] Integration tests pass
- [ ] Manual testing completed

## Checklist
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Comments added for complex code
- [ ] Documentation updated
- [ ] No new warnings generated
- [ ] Tests added/updated
- [ ] All tests pass

## Related Issues
Closes #123
Related to #456

## Screenshots (if applicable)
Add screenshots here.
```

### Review Process

1. **Automated checks** run (tests, linting)
2. **Maintainer review** (usually within 48 hours)
3. **Address feedback** if requested
4. **Approval and merge** by maintainer

### After Merge

- Your contribution will be included in the next release
- You'll be added to the contributors list
- Thank you! 🎉

## 🏆 Recognition

Contributors are recognized in:

- **README.md**: Contributors section
- **CHANGELOG.md**: Release notes
- **GitHub**: Contributors page

## 📞 Getting Help

- **Questions**: Open a [Discussion](https://github.com/yourusername/pdf-2-md/discussions)
- **Chat**: Join our [Discord/Slack] (if available)
- **Email**: your.email@example.com

## 📚 Additional Resources

- [Python Style Guide (PEP 8)](https://pep8.org/)
- [Google Python Style Guide](https://google.github.io/styleguide/pyguide.html)
- [Conventional Commits](https://www.conventionalcommits.org/)
- [GitHub Flow](https://guides.github.com/introduction/flow/)
- [Writing Good Commit Messages](https://chris.beams.io/posts/git-commit/)

---

## 🙏 Thank You!

Your contributions make this project better for everyone. We appreciate your time and effort!

**Happy Coding! 🚀**