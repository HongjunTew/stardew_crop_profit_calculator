# Contributing

Thank you for your interest in contributing to the Stardew Valley Crop Profit Calculator!

Contributions, bug reports, suggestions, and improvements are welcome. Whether you want to fix a calculation issue, improve accessibility, update crop data, or suggest a new feature, your help is appreciated.

## Before Contributing

Before making changes, please:

1. Check existing issues and pull requests to avoid duplicating work.
2. Read the README to understand the project structure and calculation rules.
3. Make sure your proposed changes are relevant to the calculator.
4. Keep changes focused and avoid modifying unrelated functionality.

## Reporting Bugs

If you find a bug, open a GitHub issue and include:

- A clear description of the problem.
- Steps to reproduce the issue.
- What you expected to happen.
- What actually happened.
- Relevant error messages or entries from `error.log`, if available.
- Your operating system and Python version.

For calculation-related bugs, include the crop name, season, farm location, and relevant calculator settings.

## Suggesting Features

Feature suggestions are welcome.

When opening a feature request, explain:

- What you would like to see added.
- Why the feature would be useful.
- How you expect it to work.
- Whether it affects existing calculations or crop data.

Please keep suggestions consistent with the project's focus on offline use, accurate crop calculations, and accessibility.

## Development Setup

The calculator uses Python and wxPython.

Requirements:

- Python 3.9 or newer.
- wxPython 4.2 or newer.
- Git.

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/stardew_crop_profit_calculator.git
cd stardew_crop_profit_calculator
```

Install the dependency:

```bash
py -m pip install wxPython
```

Run the application:

```bash
py stardew_crop_profit_calculator.py
```

## Running Tests

Before submitting changes, run the automated tests:

```bash
python -m unittest -v
```

Please make sure existing tests pass before submitting your contribution.

If you modify calculation logic, add or update tests covering the affected functionality.

## Working with Crop Data

Crop information is stored in `crops.json`.

When adding or updating crops:

- Follow the existing JSON structure.
- Include accurate growth times, regrowth times, seed prices, and selling prices.
- Include reliable sources for the information.
- Document unusual mechanics or assumptions in the relevant fields.
- Ensure the JSON remains valid.
- Consider seasonal and location-specific availability.

Please avoid introducing unsupported assumptions without documenting them.

## Accessibility Guidelines

Accessibility is an important part of this project.

When modifying the interface:

- Use native wxPython controls where practical.
- Provide meaningful labels and accessible names.
- Ensure controls can be reached and operated using the keyboard.
- Present results and errors as readable text.
- Do not communicate important information through color alone.
- Consider screen-reader users when designing new features.

Accessibility improvements and testing feedback are especially welcome.

## Pull Request Guidelines

To submit a contribution:

1. Fork the repository.
2. Create a separate branch for your changes.
3. Make your changes.
4. Run the automated tests.
5. Commit your changes with a clear commit message.
6. Push your branch to your fork.
7. Open a pull request describing your changes.

Please include:

- A summary of what changed.
- Why the change is needed.
- Any relevant test results.
- Screenshots or text descriptions where useful.

Keep pull requests focused and avoid combining unrelated changes.

## Code Contributions

Please aim to:

- Keep the code readable and maintainable.
- Avoid unnecessary dependencies.
- Preserve offline functionality.
- Keep crop data separate from calculation logic.
- Handle invalid data and unexpected errors appropriately.
- Avoid breaking existing functionality.

## License

By contributing to this project, you agree that your contributions will be distributed under the project's [MIT License](LICENSE).

## Acknowledgements

All contributors are appreciated. Thank you for helping improve the Stardew Valley Crop Profit Calculator and making it more useful and accessible.