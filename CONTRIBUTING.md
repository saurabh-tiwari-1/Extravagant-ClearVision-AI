# Contributing to Extravagant ClearVision AI

Thank you for your interest in improving Extravagant ClearVision AI. Contributions that improve image quality, reliability, accessibility, documentation, testing, or road-safety analysis are welcome.

## Before you start

1. Read the project README and understand the current workflow.
2. Search existing issues and pull requests to avoid duplicate work.
3. For substantial changes, open an issue first to discuss the proposed approach.
4. Never commit API keys, credentials, private images, or personal data.

## Development setup

1. Fork the repository and clone your fork.
2. Create and activate a Python virtual environment.
3. Install dependencies from `requirements.txt`.
4. Copy the documented environment-variable names into a local `.env` file. Use test credentials only.
5. Run the application locally and verify the affected workflow before submitting changes.

## Contribution workflow

1. Create a focused branch from `main`, for example `fix/upload-validation` or `docs/setup-guide`.
2. Keep each pull request focused on one logical change.
3. Follow the existing code style and avoid unrelated formatting changes.
4. Add or update tests when changing processing, validation, or analysis behavior.
5. Update documentation when configuration, setup, or user-visible behavior changes.
6. Run the relevant checks locally and describe their results in your pull request.

## Pull request checklist

- [ ] The change solves a clear problem or adds a useful improvement.
- [ ] I tested the affected functionality locally.
- [ ] I added or updated tests where appropriate.
- [ ] I updated relevant documentation.
- [ ] I did not include secrets, credentials, or private user data.
- [ ] I described the change and any known limitations.

## Reporting bugs

When opening a bug report, include:

- A concise description of the problem.
- Steps to reproduce it.
- Expected and actual behavior.
- Relevant error messages and environment details.
- A small, non-sensitive sample image only when necessary.

Please remove API keys, personal information, and other secrets from logs before sharing them.

## Suggesting enhancements

Explain the use case, the expected benefit, and any trade-offs. For image-processing changes, include reproducible examples and objective comparisons where possible.

## Responsible road-safety use

This project provides image enhancement and experimental visibility analysis. Its output must not be presented as a certified measurement of real-world stopping distance, road condition, or driving safety. Do not use an enhanced image alone to make safety-critical driving decisions.

Thank you for helping make the project more reliable and useful.
