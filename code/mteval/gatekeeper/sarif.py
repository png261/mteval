"""
Markdown formatting for CI/CD Pull Request summaries.
"""

from mteval.gatekeeper.checker import GateResult


def _ok(value, minimum) -> str:
    return '✅' if (value is not None and value == value and value >= minimum) else '❌'


def generate_pr_comment_markdown(gate_result: GateResult) -> str:
    """Generate a GitHub PR summary comment in Markdown (uses the thresholds the gate was run with)."""
    status_icon = "✅" if gate_result.passed else "❌"
    status_text = "**PASSED**" if gate_result.passed else "**FAILED**"
    g = gate_result

    lines = [
        f"### {status_icon} MTEval Quality Gatekeeper: {status_text}",
        "",
        "| Quality Dimension | Value | Threshold | Status |",
        "| :--- | :---: | :---: | :---: |",
        f"| **Statement Coverage ($C_{{stmt}}$)** | `{g.c_stmt:.1%}` | $\\ge {g.min_stmt * 100:.1f}\\%$ | {_ok(g.c_stmt, g.min_stmt)} |",
        f"| **Differential Coverage ($C_{{diff}}$)** | `{g.c_diff:.1%}` | $\\ge {g.min_diff * 100:.1f}\\%$ | {_ok(g.c_diff, g.min_diff)} |",
        f"| **Noether Diversity ($m_{{patterns}}$)** | `{g.noether_count}` | $\\ge {g.min_noether}$ | {_ok(g.noether_count, g.min_noether)} |",
        ""
    ]

    if not g.passed:
        lines.append("> [!WARNING]")
        lines.append("> **Action Required:** The following criteria failed acceptance:")
        for r in g.reasons:
            lines.append(f"> - {r}")
        lines.append("")

    return "\n".join(lines)
