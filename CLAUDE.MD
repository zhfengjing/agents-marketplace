# CLAUDE.MD - AI Assistant Context

## Project Overview

**agents-marketplace** is a Gemini AI-powered code review system that integrates with Git workflows to automatically analyze code changes for quality, security vulnerabilities, and best practices compliance.

### Core Purpose

This tool provides automated code quality assurance by:
- Analyzing staged Git changes using Google's Gemini AI API
- Detecting code quality issues, security vulnerabilities, and best practice violations
- Generating detailed review reports with severity classifications
- Optionally blocking commits when critical issues are detected

## Architecture

### Key Components

1. **`.claude/gemini_reviewer.py`** - Core Python review engine
   - Retrieves staged files and diffs from Git
   - Calls Gemini API for AI-powered code analysis
   - Performs two types of checks:
     - **Code Quality**: Style, bugs, performance, security, best practices, redundancy, error handling, documentation
     - **Work Verification**: Requirements completion, feature gaps, test coverage, documentation updates, standards compliance
   - Generates severity-classified reports (CRITICAL, HIGH, MEDIUM, LOW, INFO)
   - Can block commits on critical issues

2. **`.claude/review.sh`** - Manual review wrapper script
   - Allows on-demand code review without committing
   - Can review all staged files or specific files
   - Provides user-friendly terminal output

3. **`.claude/setting.json`** - Configuration file
   - Controls review system behavior
   - Configures API key, model selection, enabled checks
   - Sets severity thresholds and blocking policies
   - Specifies report generation settings

4. **`.claude/README.md`** - User documentation (Chinese)
   - Comprehensive guide for setup and usage
   - Configuration reference
   - Best practices and troubleshooting

### Technology Stack

- **Python 3** - Core review engine
- **Bash** - Wrapper scripts and automation
- **Google Gemini API** - AI-powered analysis (`gemini-2.0-flash-exp`)
- **Git** - Version control integration
- **Markdown** - Report generation format

## Repository Structure

```
agents-marketplace/
├── .claude/
│   ├── gemini_reviewer.py      # Main review engine
│   ├── review.sh               # Manual review script
│   ├── setting.json            # Configuration
│   ├── README.md               # Documentation (Chinese)
│   ├── reviews/                # Generated review reports
│   │   └── .gitignore
│   └── .gitignore
└── .git/
```

## Working with This Codebase

### Prerequisites

- Python 3.x with `requests` library
- Git repository context
- `GEMINI_API_KEY` environment variable set
- Bash shell for wrapper scripts

### Configuration

The `setting.json` file controls all behavior:

```json
{
  "enabled": true/false,          // Enable/disable review system
  "api_key_env": "GEMINI_API_KEY", // Environment variable name
  "model": "gemini-2.0-flash-exp", // Gemini model to use
  "checks": {
    "code_quality": [...],        // Quality checks to perform
    "work_verification": [...]    // Work verification checks
  },
  "severity_filter": "INFO",      // Minimum severity to report
  "block_on_critical": true,      // Block commits on CRITICAL issues
  "generate_report": true,        // Save reports to disk
  "report_path": ".claude/reviews" // Report storage location
}
```

### Development Guidelines

#### When Modifying Python Code

- Follow Python PEP 8 style guidelines
- Maintain comprehensive error handling
- Use type hints where appropriate
- Keep functions focused and single-purpose
- Add docstrings for complex logic

#### When Modifying Configuration

- Validate JSON syntax before committing
- Ensure API key environment variable names are consistent
- Document any new configuration options in README.md
- Test configuration changes with sample code reviews

#### When Adding New Features

- Update both English (CLAUDE.MD) and Chinese (README.md) documentation
- Add appropriate error handling and user feedback
- Test with various file types and edge cases
- Consider security implications of code analysis features

### Security Considerations

1. **API Key Protection**
   - Never hardcode API keys in source files
   - Always use environment variables
   - Ensure `.gitignore` excludes sensitive files

2. **Code Analysis Security**
   - The reviewer checks for: SQL injection, XSS, command injection, path traversal
   - Don't introduce vulnerabilities in the reviewer itself
   - Validate all user inputs and file paths

3. **Report Data**
   - Review reports may contain sensitive code snippets
   - `.claude/reviews/` is gitignored by default
   - Don't commit review reports to version control

### Common Tasks

#### Testing the Review System

```bash
# Manual review of staged files
./.claude/review.sh

# Review specific files
./.claude/review.sh path/to/file1.py path/to/file2.js

# Test with sample commit
git add <files>
git commit -m "Test commit"  # Will trigger review if enabled
```

#### Enabling/Disabling Reviews

Edit `.claude/setting.json`:
```json
{
  "enabled": true  // or false to disable
}
```

#### Viewing Generated Reports

```bash
# List all reports
ls -la .claude/reviews/

# View latest report
cat .claude/reviews/review_$(ls -t .claude/reviews/ | head -1)
```

## Git Workflow

### Current Branch

- **Development Branch**: `claude/update-claude-md-OPUjD`
- All changes should be developed on this branch
- Push to origin when complete: `git push -u origin claude/update-claude-md-OPUjD`

### Commit Message Conventions

- Use clear, descriptive commit messages
- Focus on "why" rather than "what"
- Examples:
  - "Add severity filtering to reduce noise in reviews"
  - "Fix API error handling for network timeouts"
  - "Update documentation with new configuration options"

### Pre-commit Hooks

When the review system is enabled, commits will automatically trigger code review. The commit will be blocked if critical issues are found (configurable via `block_on_critical`).

## API Integration

### Gemini API Usage

The system uses Google's Gemini API with structured prompts:

1. **Context Provision**: File path, language, diff content
2. **Analysis Request**: Specific checks to perform
3. **Structured Response**: JSON format with severity levels
4. **Report Generation**: Markdown format with findings

### Rate Limiting

- Be mindful of API rate limits when reviewing large changesets
- Consider batching reviews for multiple files
- Handle API errors gracefully with retry logic

## Troubleshooting

### Common Issues

1. **API Key Not Found**
   - Ensure `GEMINI_API_KEY` environment variable is set
   - Check `api_key_env` in `setting.json` matches your environment variable name

2. **Review Not Triggering**
   - Verify `"enabled": true` in `setting.json`
   - Check that files are staged with `git add`
   - Ensure Python script has execute permissions

3. **Import Errors**
   - Install required dependencies: `pip install requests`
   - Verify Python 3 is being used

4. **Permission Denied**
   - Make scripts executable: `chmod +x .claude/review.sh .claude/gemini_reviewer.py`

## Future Enhancements

Potential areas for improvement:
- Support for additional AI models (Claude, GPT-4, etc.)
- IDE integration (VS Code, PyCharm)
- Cached analysis to avoid re-reviewing unchanged code
- Parallel processing for large changesets
- Custom rule definitions and check plugins
- Integration with CI/CD pipelines
- Web dashboard for review history

## Documentation Language

- **CLAUDE.MD** (this file): English - for AI assistants
- **`.claude/README.md`**: Chinese - for end users
- When updating features, maintain both documentation files

## Testing Guidelines

### Manual Testing Checklist

- [ ] Review works with various file types (Python, JavaScript, etc.)
- [ ] Critical issues properly block commits
- [ ] Reports are generated in correct format
- [ ] Configuration changes take effect
- [ ] Error messages are helpful and actionable
- [ ] API errors are handled gracefully

### Edge Cases to Consider

- Empty files or empty diffs
- Binary files in changesets
- Very large files (>1MB)
- Network failures during API calls
- Invalid JSON responses from API
- Missing or invalid configuration

## Additional Notes

- This is primarily a developer tool for individual workflows
- Can be adapted for team use with shared configuration
- Review quality depends on Gemini model capabilities
- Reports are timestamp-based for historical tracking
- System designed to be non-invasive when disabled

---

**Last Updated**: 2026-01-10
**Current Model**: gemini-2.0-flash-exp
**Python Version**: 3.x required
