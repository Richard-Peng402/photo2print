# Contributing to Photo2Print

Thank you for your interest in contributing to Photo2Print! This document provides guidelines for contributing to the project.

## 🎯 Ways to Contribute

- 🐛 Report bugs
- 💡 Suggest new features
- 📝 Improve documentation
- 🔧 Submit bug fixes
- ✨ Add new features
- 🎨 Improve UI/UX
- 🧪 Write tests

## 🚀 Getting Started

1. **Fork the repository**

2. **Clone your fork**
   ```bash
   git clone https://github.com/yourusername/photo2print.git
   cd photo2print
   ```

3. **Create a branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

4. **Set up development environment**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate  # Windows
   pip install -r requirements.txt
   pip install -r requirements-dev.txt  # Development dependencies
   ```

## 📝 Development Guidelines

### Code Style

We follow PEP 8 with some modifications:

- Line length: 100 characters (not 79)
- Use type hints
- Use docstrings for all public functions
- Use f-strings for string formatting

**Example**:

```python
def generate_model(image_path: str, num_steps: int = 50) -> Path:
    """
    Generate a 3D model from an image.

    Args:
        image_path: Path to input image
        num_steps: Number of diffusion steps (default: 50)

    Returns:
        Path to generated STL file
    """
    # Implementation
    pass
```

### Commit Messages

Follow the [Conventional Commits](https://www.conventionalcommits.org/) specification:

```
<type>(<scope>): <description>

[optional body]

[optional footer]
```

**Types**:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `perf`: Performance improvements
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

**Examples**:

```
feat(pipeline): add support for Trellis model

- Integrate Trellis-base model
- Add model selection to UI
- Update documentation

Closes #42
```

```
fix(postprocess): correct axis rotation for 50-step generation

The rotation logic was selecting the wrong axis when Y was the longest.
Now uses intelligent axis detection.

Fixes #123
```

### Testing

Before submitting a PR:

1. **Run existing tests**
   ```bash
   pytest tests/
   ```

2. **Add tests for new features**
   ```python
   # tests/test_pipeline.py
   def test_single_image_generation():
       result = generate_from_image("test.jpg")
       assert result.exists()
       assert result.stat().st_size > 0
   ```

3. **Test manually**
   - Start the server
   - Test the UI
   - Generate models with different settings

### Documentation

- Update README.md if adding new features
- Add docstrings to new functions
- Create/update docs/ files for major changes
- Include usage examples

## 🐛 Reporting Bugs

Use the [Bug Report template](.github/ISSUE_TEMPLATE/bug_report.md):

**Include**:
- System information (OS, GPU, VRAM)
- Python version
- Steps to reproduce
- Expected vs actual behavior
- Error messages/logs
- Screenshots if applicable

**Example**:

```
**Bug**: Model generation fails with OOM error

**Environment**:
- OS: Windows 11
- GPU: RTX 3060 (8GB)
- Python: 3.12.0
- CUDA: 12.8

**Steps**:
1. Upload 4 images (each 2048x2048)
2. Click generate
3. Error after 2 minutes

**Error**:
```
CUDA out of memory. Tried to allocate 1.5GB
```

**Expected**: Should generate successfully with mmgp optimization
```

## 💡 Suggesting Features

Use the [Feature Request template](.github/ISSUE_TEMPLATE/feature_request.md):

**Include**:
- Clear description
- Use case / motivation
- Proposed solution
- Alternatives considered
- Additional context

## 🔧 Pull Request Process

1. **Update documentation**
   - README.md
   - Docstrings
   - CHANGELOG.md

2. **Add tests**
   - Unit tests for new functions
   - Integration tests for features

3. **Run quality checks**
   ```bash
   # Format code
   black app/ tests/
   
   # Check style
   flake8 app/ tests/
   
   # Type checking
   mypy app/
   
   # Run tests
   pytest tests/
   ```

4. **Submit PR**
   - Use a descriptive title
   - Fill out the PR template
   - Link related issues
   - Request review

5. **Respond to feedback**
   - Address reviewer comments
   - Make requested changes
   - Re-request review

### PR Checklist

- [ ] Code follows project style
- [ ] Tests pass
- [ ] Documentation updated
- [ ] CHANGELOG.md updated
- [ ] No merge conflicts
- [ ] Commit messages are clear

## 📚 Development Setup

### Optional Tools

**Code Formatters**:
```bash
pip install black isort
black app/
isort app/
```

**Linters**:
```bash
pip install flake8 pylint
flake8 app/
pylint app/
```

**Type Checking**:
```bash
pip install mypy
mypy app/
```

### IDE Setup

**VS Code**:

```json
{
  "python.linting.enabled": true,
  "python.linting.flake8Enabled": true,
  "python.formatting.provider": "black",
  "editor.formatOnSave": true,
  "python.analysis.typeCheckingMode": "basic"
}
```

**PyCharm**:
- Enable "Black" as formatter
- Enable "Type checking" inspection
- Set line length to 100

## 🎨 UI/UX Contributions

- Follow existing design patterns
- Ensure mobile responsiveness
- Test on multiple browsers
- Include screenshots in PR

## 📄 License

By contributing, you agree that your contributions will be licensed under the MIT License.

## ❓ Questions?

- Open a [Discussion](https://github.com/yourusername/photo2print/discussions)
- Ask in [Issues](https://github.com/yourusername/photo2print/issues)

## 🙏 Thank You!

Every contribution helps make Photo2Print better for everyone. We appreciate your time and effort!

---

**Priority Areas for Contribution**:

1. 🔥 **High Priority**
   - Bug fixes
   - Performance optimization
   - Documentation improvements

2. 🌟 **Welcome Additions**
   - New model integrations
   - UI improvements
   - Test coverage
   - Examples and tutorials

3. 🎯 **Future Goals**
   - Docker support
   - Cloud deployment
   - Batch processing
   - Advanced post-processing
