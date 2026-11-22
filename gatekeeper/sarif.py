"""
SARIF and Markdown formatting for CI/CD Pull Request summaries.
"""

from typing import Dict, Any
from mteval.gatekeeper.checker import GateResult

def generate_pr_comment_markdown(gate_result: GateResult) -> str:
    """Generate a GitHub PR summary comment in Markdown."""
    status_icon = "✅" if gate_result.passed else "❌"
    status_text = "**PASSED**" if gate_result.passed else "**FAILED**"

    lines = [
        f"### {status_icon} MTEval Quality Gatekeeper: {status_text}",
        "",
        "| Quality Dimension | Value | Threshold | Status |",
        "| :--- | :---: | :---: | :---: |",
        f"| **Statement Coverage ($C_{{stmt}}$)** | `{gate_result.c_stmt:.1%}` | $\\ge 85.0\\%$ | {'✅' if gate_result.c_stmt >= 0.85 else '❌'} |",
        f"| **Differential Coverage ($C_{{diff}}$)** | `{gate_result.c_diff:.1%}` | $\\ge 70.0\\%$ | {'✅' if gate_result.c_diff >= 0.70 else '❌'} |",
        f"| **Noether Diversity ($m_{{patterns}}$)** | `{gate_result.noether_count}` | $\\ge 3$ | {'✅' if gate_result.noether_count >= 3 else '❌'} |",
        ""
    ]

    if not gate_result.passed:
        lines.append("> [!WARNING]")
        lines.append("> **Action Required:** The following criteria failed acceptance:")
        for r in gate_result.reasons:
            lines.append(f"> - {r}")
        lines.append("")

    return "\n".join(lines)
