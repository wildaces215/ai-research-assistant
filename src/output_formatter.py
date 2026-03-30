"""
Output formatter for generating final markdown and LaTeX files
"""

from pathlib import Path
from datetime import datetime
import re


class OutputFormatter:
    def __init__(self, output_dir: str = "output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.template_dir = Path(__file__).parent.parent / "templates"

    def _sanitize_filename(self, title: str) -> str:
        sanitized = re.sub(r'[<>:"/\\|?*]', "", title)
        sanitized = re.sub(r"\s+", "_", sanitized)
        return sanitized[:50]

    def save_markdown(self, content: str, topic: str) -> Path:
        title = self._sanitize_filename(topic)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{title}_{timestamp}.md"
        filepath = self.output_dir / filename

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)

        return filepath

    def save_latex(self, markdown_content: str, topic: str) -> Path:
        latex_content = self._convert_to_latex(markdown_content, topic)

        title = self._sanitize_filename(topic)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{title}_{timestamp}.tex"
        filepath = self.output_dir / filename

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(latex_content)

        return filepath

    def _convert_to_latex(self, markdown: str, topic: str) -> str:
        lines = markdown.split("\n")
        latex_lines = []

        latex_lines.append("\\documentclass[12pt,a4paper]{article}")
        latex_lines.append("\\usepackage[utf8]{inputenc}")
        latex_lines.append("\\usepackage{graphicx}")
        latex_lines.append("\\usepackage{hyperref}")
        latex_lines.append("\\usepackage{natbib}")
        latex_lines.append("\\usepackage{geometry}")
        latex_lines.append("\\geometry{margin=1in}")
        latex_lines.append("")
        latex_lines.append(f"\\title{{{self._escape_latex(topic)}}}")
        latex_lines.append("\\author{Research Assistant}")
        latex_lines.append("\\date{\\today}")
        latex_lines.append("")
        latex_lines.append("\\begin{document}")
        latex_lines.append("\\maketitle")
        latex_lines.append("")

        in_list = False
        in_code = False

        for line in lines:
            stripped = line.strip()

            if stripped.startswith("```"):
                if in_code:
                    latex_lines.append("\\end{verbatim}")
                    in_code = False
                else:
                    latex_lines.append("\\begin{verbatim}")
                    in_code = True
                continue

            if in_code:
                latex_lines.append(line)
                continue

            if stripped.startswith("# ") and not stripped.startswith("## "):
                content = stripped[2:]
                continue
            elif stripped.startswith("## "):
                content = stripped[3:]
                latex_lines.append(f"\\section{{{self._escape_latex(content)}}}")
                latex_lines.append("")
            elif stripped.startswith("### "):
                content = stripped[4:]
                latex_lines.append(f"\\subsection{{{self._escape_latex(content)}}}")
                latex_lines.append("")
            elif stripped.startswith("#### "):
                content = stripped[5:]
                latex_lines.append(f"\\subsubsection{{{self._escape_latex(content)}}}")
                latex_lines.append("")
            elif stripped.startswith("- ") or stripped.startswith("* "):
                if not in_list:
                    latex_lines.append("\\begin{itemize}")
                    in_list = True
                item_content = stripped[2:]
                latex_lines.append(f"  \\item {self._escape_latex(item_content)}")
            elif stripped.startswith(tuple([f"{i}. " for i in range(1, 10)])):
                if not in_list:
                    latex_lines.append("\\begin{enumerate}")
                    in_list = True
                item_content = stripped[3:] if stripped[1] == "." else stripped[2:]
                latex_lines.append(f"  \\item {self._escape_latex(item_content)}")
            else:
                if in_list and not stripped:
                    if (
                        lines[lines.index(line) - 1]
                        .strip()
                        .startswith(("- ", "* ", "1. ", "2. ", "3. "))
                    ):
                        pass
                    else:
                        latex_lines.append(
                            "\\end{itemize}"
                            if "-" in lines[lines.index(line) - 1]
                            else "\\end{enumerate}"
                        )
                        latex_lines.append("")
                        in_list = False

                if stripped:
                    escaped = self._escape_latex(stripped)
                    escaped = self._format_markdown_to_latex(escaped)
                    latex_lines.append(escaped)
                    latex_lines.append("")

        if in_list:
            latex_lines.append("\\end{itemize}")

        latex_lines.append("")
        latex_lines.append("\\end{document}")

        return "\n".join(latex_lines)

    def _escape_latex(self, text: str) -> str:
        replacements = {
            "\\": r"\textbackslash{}",
            "&": r"\&",
            "%": r"\%",
            "$": r"\$",
            "#": r"\#",
            "_": r"\_",
            "{": r"\{",
            "}": r"\}",
            "~": r"\textasciitilde{}",
            "^": r"\textasciicircum{}",
        }

        for char, replacement in replacements.items():
            if char != "\\":
                text = text.replace(char, replacement)

        return text

    def _format_markdown_to_latex(self, text: str) -> str:
        import re

        text = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", text)
        text = re.sub(r"\*(.+?)\*", r"\\textit{\1}", text)
        text = re.sub(r"\[(.+?)\]\((.+?)\)", r"\\href{\2}{\1}", text)

        return text
