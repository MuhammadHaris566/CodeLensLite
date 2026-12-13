
# CodeLens Lite
### GitHub Repository Analyzer & Refactoring Advisor

CodeLens Lite is a Python-based command-line application that analyzes GitHub repositories, detects code smells, calculates software quality metrics, generates UML diagrams, and performs automated refactoring operations.

## Features

### 1. GitHub Repository Management
- Clone GitHub repositories.
- Pull the latest repository changes.
- List available Git branches.
- Handle invalid URLs and Git errors.

### 2. Python AST Analysis
- Parse Python source files using Python AST.
- Extract classes, methods, functions, attributes, and imports.
- Identify inheritance and class associations.
- Handle invalid Python syntax gracefully.

### 3. UML Diagram Generation
- Generate class diagrams using Mermaid.
- Display classes, attributes, methods, inheritance, and associations.
- Generate module dependency diagrams.

### 4. Code Smell Detection
Detects four common code smells:
- Long Method
- God Class
- High Coupling
- Duplicate Code

Detection thresholds are configurable.

### 5. Software Quality Metrics
Calculates:
- Lines of Code (LOC)
- Number of classes
- Number of methods
- Cyclomatic complexity per method
- Module coupling

### 6. Automated Refactoring
Supports:
- Rename variables, functions, classes, and attributes.
- Extract Method refactoring.
- Undo previous refactoring operations.
- Compare software metrics before and after refactoring.

### 7. HTML Analysis Report
Generates an HTML report containing:
- Repository information
- Software quality metrics
- Detected code smells
- Cyclomatic complexity
- Module coupling
- Generated diagram references

## Technology Stack

- Python 3.10+
- Python AST
- GitPython
- Git
- Mermaid
- HTML5
- CSS3
- Pytest

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/MuhammadHaris566/CodeLensLite.git
cd CodeLensLite
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

## Usage

Run the analyzer using a GitHub repository URL:

```bash
python -m codelens.cli.commands https://github.com/owner/repository
```

### Available Commands

Pull the latest repository changes:

```bash
python -m codelens.cli.commands https://github.com/owner/repository --pull
```

List repository branches:

```bash
python -m codelens.cli.commands https://github.com/owner/repository --list-branches
```

Display available command options:

```bash
python -m codelens.cli.commands --help
```

### Refactoring Operations

Rename a symbol:

```bash
python -m codelens.cli.commands https://github.com/owner/repository --file path/to/file.py --rename old_name new_name
```

Extract a method:

```bash
python -m codelens.cli.commands https://github.com/owner/repository --file path/to/file.py --extract-method function_name 5 10 new_method
```

Undo the most recent CLI refactoring for a file:

```bash
python -m codelens.cli.commands https://github.com/owner/repository --file path/to/file.py --undo
```

Replace the example repository URL, file path, names, and line numbers with your own values.

## Output

Generated results are stored in the `output/` directory.

Typical generated files include:

```text
output/
├── repositories/
├── diagrams/
│   ├── class_diagram.mmd
│   └── dependency_diagram.mmd
└── reports/
    └── code_quality_report.html
```

Open `output/reports/code_quality_report.html` in a browser to view the analysis report.

## Running Tests

Run the complete test suite:

```bash
python -m pytest -v
```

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
├── pytest.ini
├── README.md
└── .gitignore
```

## Team

- Muhammad Haris
- Manahil
- Dur e Nayab

## Project Status

Core repository analysis, AST parsing, UML generation, code smell detection, software metrics, HTML reporting, and automated refactoring features have been implemented and tested.


## Screenshots

### GitHub Actions CI
![GitHub Actions CI success](screenshots/20-github-actions-ci-success.png)

### UML Diagrams

**Class diagram**

![Cross-module class diagram](screenshots/32-cross-module-class-diagram.png)

**Module dependency diagram**

![Module dependency diagram](screenshots/35-module-dependency-diagram-integration.png)

### Code Analysis

**Code smell detection**

![Real repository code smell analysis](screenshots/37-real-repository-smell-analysis.png)

**Software quality metrics**

![Real repository metrics](screenshots/42-real-repository-metrics-analysis.png)

### HTML Report
![Final code quality report](screenshots/45-final-code-quality-report.png)

### Automated Refactoring

**Rename refactoring**

![CLI rename refactoring](screenshots/49-cli-rename-refactoring-success.png)

**Undo refactoring**

![CLI persistent undo](screenshots/50-cli-persistent-undo-success.png)

### Test Suite
![111 tests passed](screenshots/51-full-test-suite-111-passed.png)



