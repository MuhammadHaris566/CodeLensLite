
"""
HTML Report Generator

Generates a professional HTML report containing
repository information, code metrics, detected
code smells, and visually rendered UML diagrams.
"""

from datetime import datetime
from html import escape
from pathlib import Path


class HTMLReportGenerator:
    """Generates HTML reports for repository analysis."""

    @staticmethod
    def generate_report(
        report_data,
        output_path="output/reports/code_quality_report.html",
    ):
        """Generate and save an HTML analysis report."""

        if not isinstance(report_data, dict):
            raise TypeError("Report data must be a dictionary.")

        repository = report_data.get("repository", {})
        metrics = report_data.get("metrics", {})
        smells = report_data.get("smells", [])
        diagrams = report_data.get("diagrams", [])

        if not isinstance(repository, dict):
            raise TypeError("Repository information must be a dictionary.")

        if not isinstance(metrics, dict):
            raise TypeError("Metrics must be a dictionary.")

        if not isinstance(smells, list):
            raise TypeError("Smells must be provided as a list.")

        if not isinstance(diagrams, list):
            raise TypeError("Diagrams must be provided as a list.")

        repository_name = escape(str(repository.get("name", "Unknown")))
        repository_url = escape(str(repository.get("url", "Not provided")))
        branch = escape(str(repository.get("branch", "Unknown")))

        generated_at = datetime.now().strftime("%d %B %Y, %I:%M %p")

        # Generate metric cards.
        metric_cards = ""

        for name, value in metrics.items():
            if name in ("cyclomatic_complexity", "module_coupling"):
                continue

            metric_name = escape(str(name).replace("_", " ").title())
            metric_value = escape(str(value))

            metric_cards += f"""
                <div class="metric-card">
                    <span class="metric-value">{metric_value}</span>
                    <span class="metric-name">{metric_name}</span>
                </div>
            """

        # Generate cyclomatic complexity rows.
        complexity_rows = ""
        complexity_data = metrics.get("cyclomatic_complexity", {})

        if isinstance(complexity_data, dict):
            for function, complexity in complexity_data.items():
                complexity_rows += f"""
                    <tr>
                        <td>{escape(str(function))}</td>
                        <td>{escape(str(complexity))}</td>
                    </tr>
                """

        if not complexity_rows:
            complexity_rows = """
                <tr>
                    <td colspan="2" class="empty">
                        No complexity data available.
                    </td>
                </tr>
            """

        # Generate module coupling rows.
        coupling_rows = ""
        coupling_data = metrics.get("module_coupling", {})

        if isinstance(coupling_data, dict):
            for module, coupling in coupling_data.items():
                coupling_rows += f"""
                    <tr>
                        <td>{escape(str(module))}</td>
                        <td>{escape(str(coupling))}</td>
                    </tr>
                """

        if not coupling_rows:
            coupling_rows = """
                <tr>
                    <td colspan="2" class="empty">
                        No module coupling data available.
                    </td>
                </tr>
            """

        # Generate code smell rows.
        smell_rows = ""

        for smell in smells:
            if not isinstance(smell, dict):
                raise TypeError("Each smell must be a dictionary.")

            name = escape(str(smell.get("name", "Unknown")))
            severity = escape(str(smell.get("severity", "Not specified")))
            file_path = escape(str(smell.get("file", "Not specified")))
            line = escape(str(smell.get("line", "Not specified")))

            description = escape(
                str(smell.get("description", "No description provided."))
            )

            recommendation = escape(
                str(smell.get("recommendation", "Not provided"))
            )

            smell_rows += f"""
                <tr>
                    <td>{name}</td>
                    <td>{severity}</td>
                    <td>{file_path}</td>
                    <td>{line}</td>
                    <td>{description}</td>
                    <td>{recommendation}</td>
                </tr>
            """

        if not smell_rows:
            smell_rows = """
                <tr>
                    <td colspan="6" class="empty">
                        No code smells reported.
                    </td>
                </tr>
            """

        # Load and embed Mermaid diagram sources.
        diagram_items = ""

        for diagram in diagrams:
            if not isinstance(diagram, dict):
                raise TypeError("Each diagram must be a dictionary.")

            diagram_name = escape(
                str(diagram.get("name", "Unnamed diagram"))
            )

            raw_path = str(diagram.get("path", ""))
            diagram_path = escape(raw_path)

            source_path = Path(raw_path)

            if not source_path.is_absolute():
                source_path = Path.cwd() / source_path

            # Handle missing diagram files.
            if not source_path.exists() or not source_path.is_file():
                diagram_items += f"""
                    <div class="diagram-item">
                        <h3>{diagram_name}</h3>
                        <span class="diagram-path">{diagram_path}</span>
                        <p class="empty">
                            Diagram source file not found.
                        </p>
                    </div>
                """
                continue

            diagram_source = source_path.read_text(
                encoding="utf-8"
            ).strip()

            # Handle empty diagrams.
            if diagram_source in ("classDiagram", "flowchart TD"):
                diagram_items += f"""
                    <div class="diagram-item">
                        <h3>{diagram_name}</h3>
                        <span class="diagram-path">{diagram_path}</span>
                        <p class="empty">
                            No diagram data available for this repository.
                        </p>
                    </div>
                """
                continue

            # Escape Mermaid source before embedding it in HTML.
            diagram_source = escape(diagram_source)

            diagram_items += f"""
                <div class="diagram-item">
                    <h3>{diagram_name}</h3>
                    <span class="diagram-path">{diagram_path}</span>

                    <div class="mermaid">
{diagram_source}
                    </div>
                </div>
            """

        if not diagram_items:
            diagram_items = """
                <p class="empty">
                    No generated diagrams available.
                </p>
            """

        # Build HTML report.
        html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">

    <title>CodeLens Lite - Analysis Report</title>

    <script type="module">
        import mermaid from 'https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs';

        mermaid.initialize({{
            startOnLoad: true,
            theme: 'default',
            securityLevel: 'strict'
        }});
    </script>

    <style>
        * {{
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }}

        body {{
            font-family: Arial, sans-serif;
            background: #f1f5f9;
            color: #1e293b;
            line-height: 1.6;
        }}

        .container {{
            max-width: 1100px;
            margin: 40px auto;
            padding: 20px;
        }}

        .header {{
            background: #0f172a;
            color: white;
            padding: 35px;
            border-radius: 12px;
            margin-bottom: 25px;
        }}

        .header h1 {{
            font-size: 30px;
            margin-bottom: 8px;
        }}

        .header p {{
            color: #cbd5e1;
        }}

        .section {{
            background: white;
            padding: 25px;
            border-radius: 12px;
            margin-bottom: 25px;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
        }}

        .section h2 {{
            margin-bottom: 18px;
            color: #0f172a;
            font-size: 21px;
        }}

        .repository-info p {{
            margin: 8px 0;
            overflow-wrap: anywhere;
        }}

        .metrics {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
            gap: 15px;
        }}

        .metric-card {{
            background: #eff6ff;
            padding: 22px;
            border-radius: 10px;
            text-align: center;
        }}

        .metric-value {{
            display: block;
            font-size: 28px;
            font-weight: bold;
            color: #2563eb;
        }}

        .metric-name {{
            color: #475569;
            font-size: 14px;
        }}

        .table-wrapper {{
            overflow-x: auto;
        }}

        table {{
            width: 100%;
            border-collapse: collapse;
            min-width: 650px;
        }}

        th, td {{
            padding: 12px;
            border-bottom: 1px solid #e2e8f0;
            text-align: left;
        }}

        th {{
            background: #f8fafc;
            color: #334155;
        }}

        .diagram-item {{
            padding: 20px;
            border: 1px solid #e2e8f0;
            border-radius: 10px;
            margin-bottom: 20px;
        }}

        .diagram-item h3 {{
            color: #0f172a;
            margin-bottom: 8px;
            font-size: 18px;
        }}

        .diagram-path {{
            display: block;
            color: #64748b;
            font-size: 13px;
            margin-bottom: 15px;
            overflow-wrap: anywhere;
        }}

        .mermaid {{
            width: 100%;
            overflow-x: auto;
            padding: 20px;
            margin-top: 15px;
            background: #f8fafc;
            border: 1px solid #e2e8f0;
            border-radius: 10px;
            text-align: center;
        }}

        .mermaid svg {{
            max-width: 100%;
            height: auto;
        }}

        .empty {{
            color: #64748b;
            text-align: center;
            padding: 20px;
        }}

        .footer {{
            text-align: center;
            color: #64748b;
            font-size: 13px;
            padding: 20px;
        }}

        @media (max-width: 600px) {{
            .container {{
                margin: 10px auto;
                padding: 12px;
            }}

            .header {{
                padding: 24px;
            }}

            .header h1 {{
                font-size: 24px;
            }}

            .section {{
                padding: 18px;
            }}
        }}

        @media print {{
            body {{
                background: white;
            }}

            .container {{
                margin: 0;
                max-width: 100%;
            }}

            .section {{
                box-shadow: none;
                border: 1px solid #e2e8f0;
                break-inside: avoid;
            }}
        }}
    </style>
</head>

<body>
    <main class="container">

        <header class="header">
            <h1>CodeLens Lite</h1>
            <p>GitHub Repository Analysis & Refactoring Advisor</p>
            <p>Generated: {escape(generated_at)}</p>
        </header>

        <section class="section repository-info">
            <h2>Repository Overview</h2>
            <p><strong>Repository:</strong> {repository_name}</p>
            <p><strong>Repository URL:</strong> {repository_url}</p>
            <p><strong>Branch:</strong> {branch}</p>
        </section>

        <section class="section">
            <h2>Code Quality Metrics</h2>
            <div class="metrics">
                {metric_cards}
            </div>
        </section>

        <section class="section">
            <h2>Cyclomatic Complexity Analysis</h2>

            <div class="table-wrapper">
                <table>
                    <thead>
                        <tr>
                            <th>Function / Method</th>
                            <th>Complexity Score</th>
                        </tr>
                    </thead>
                    <tbody>
                        {complexity_rows}
                    </tbody>
                </table>
            </div>
        </section>

        <section class="section">
            <h2>Module Coupling Analysis</h2>

            <div class="table-wrapper">
                <table>
                    <thead>
                        <tr>
                            <th>Module</th>
                            <th>Internal Dependencies</th>
                        </tr>
                    </thead>
                    <tbody>
                        {coupling_rows}
                    </tbody>
                </table>
            </div>
        </section>

        <section class="section">
            <h2>Detected Code Smells</h2>

            <div class="table-wrapper">
                <table>
                    <thead>
                        <tr>
                            <th>Smell</th>
                            <th>Severity</th>
                            <th>File</th>
                            <th>Line</th>
                            <th>Description</th>
                            <th>Recommendation</th>
                        </tr>
                    </thead>
                    <tbody>
                        {smell_rows}
                    </tbody>
                </table>
            </div>
        </section>

        <section class="section">
            <h2>Generated UML Diagrams</h2>
            {diagram_items}
        </section>

        <footer class="footer">
            Generated by CodeLens Lite
        </footer>

    </main>
</body>
</html>
"""

        destination = Path(output_path)
        destination.parent.mkdir(parents=True, exist_ok=True)

        destination.write_text(
            html_content,
            encoding="utf-8"
        )

        return destination
