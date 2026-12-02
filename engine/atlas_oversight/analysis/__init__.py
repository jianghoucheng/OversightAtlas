"""Analysis, metrics, SVG scaling charts, and frontend JSON export."""

from .certification import (
    bootstrap_rate_ci95,
    build_trust_card,
    render_trust_badge_svg,
    render_trust_card_html,
    write_trust_card_bundle,
)
from .export_atlas import build_atlas_export, export_atlas_json
from .metrics import (
    compute_auroc,
    compute_full_report,
    paired_bootstrap_auroc_test,
    summarize_agent_group,
    summarize_oversight_protocol,
)
from .scaling_laws import generate_all_figures

__all__ = [
    "bootstrap_rate_ci95",
    "build_atlas_export",
    "build_trust_card",
    "compute_auroc",
    "compute_full_report",
    "export_atlas_json",
    "generate_all_figures",
    "paired_bootstrap_auroc_test",
    "render_trust_badge_svg",
    "render_trust_card_html",
    "summarize_agent_group",
    "summarize_oversight_protocol",
    "write_trust_card_bundle",
]
