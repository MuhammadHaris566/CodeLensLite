# CodeLens Lite
### GitHub Repository Analyzer & Refactoring Advisor

CodeLens Lite is a Python-based command-line application designed to analyze GitHub repositories, identify common code smells, evaluate code quality, generate UML diagrams, and provide automated refactoring suggestions.

## Objectives

- Analyze Python source code from GitHub repositories.
- Detect common code smells and structural issues.
- Measure code complexity and maintainability.
- Generate UML diagrams to visualize software structure.
- Support automated refactoring operations.
- Generate understandable project analysis reports.

## Planned Features

1. GitHub repository cloning and management.
2. Python source-code parsing.
3. Code smell detection.
4. Code complexity and maintainability metrics.
5. UML diagram generation.
6. Automated refactoring.
7. Undo support for refactoring operations.
8. Analysis report generation.

## Technology Stack

- Python 3.10+
- Python AST
- GitPython
- Radon
- Pytest
- PlantUML

## Project Structure

```text
CodeLensLite/
├── codelens/
│   ├── analyzer/
│   ├── cli/
│   ├── config/
│   ├── git_ops/
│   ├── parser/
│   ├── refactor/
│   ├── report/
│   ├── uml/
│   └── utils/
├── tests/
├── output/
├── logs/
├── main.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation

Clone the repository and navigate into the project directory.

Create and activate a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\activate
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

## Project Status

**Development in progress.**

Features will be implemented and tested incrementally.

## Team

- Muhammad Haris — Member A
- Manahil — Member B
- Person — Member C