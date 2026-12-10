# Contributing to NEXUS OS

Thank you for your interest in contributing to NEXUS OS!

## Development Setup

1. Fork and clone the repository
2. Copy `.env.example` to `.env`
3. Run `make setup` to install dependencies and start services
4. Create a feature branch from `main`

## Development Workflow

1. Inspect the specification in `docs/` before starting work
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Implement your changes
4. Run `make test` and `make lint`
5. Commit with clear, descriptive messages
6. Push and create a pull request

## Code Standards

- **Python**: Follow PEP 8, use type hints, run `ruff` for linting
- **TypeScript**: Follow ESLint rules, use strict mode
- **Commit messages**: Use conventional commits (`feat:`, `fix:`, `docs:`, etc.)
- **Testing**: Write tests for all critical paths
- **Documentation**: Update docs for any API or architecture changes

## Pull Request Process

1. Ensure all CI checks pass
2. Update documentation if needed
3. Add tests for new features
4. Request review from maintainers
5. Squash merge into `main`

## Reporting Issues

- Use GitHub Issues for bug reports and feature requests
- Include reproduction steps, environment details, and logs
- For security issues, see SECURITY.md

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
