# Contributing to Perplexity API Simple

Thanks for your interest in improving Perplexity API Simple! This guide will help you get started.

## How to Contribute

### Reporting Issues

- Use [GitHub Issues](https://github.com/anombyte93/perplexity-api-simple/issues) to report bugs or suggest features
- Check existing issues before creating a new one
- Include server logs and error messages for bug reports

### Submitting Changes

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Install dependencies: `pip install -r requirements.txt`
4. Test your changes locally with the server running
5. Commit with clear messages
6. Push to your fork and submit a Pull Request

### Areas for Contribution

- Bug fixes and error handling improvements
- New model support
- Chrome extension improvements
- Documentation and examples
- Docker/deployment improvements
- MCP server enhancements

### Development Setup

```bash
# Clone your fork
git clone https://github.com/YOUR_USERNAME/perplexity-api-simple.git
cd perplexity-api-simple

# Install dependencies
pip install -r requirements.txt

# Run in development mode
FLASK_DEBUG=1 python src/perplexity_api_server.py
```

## Code of Conduct

This project follows the [Contributor Covenant Code of Conduct](CODE_OF_CONDUCT.md).

## Questions?

Open an issue with the "question" label or start a [Discussion](https://github.com/anombyte93/perplexity-api-simple/discussions).
