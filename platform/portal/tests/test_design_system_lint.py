"""Automated Design System lint tests for RL Catalog.

Enforces docs/design/design_system.md:
1. Single Source of Truth for institutional colors: ALL #hex / rgb() / rgba()
   color literals must live exclusively in portal/static/portal/css/base/variables.css.
2. Full Light & Dark mode parity + Bootstrap 5.3 bridge (--bs-*) in variables.css.
3. Unified Site/Panel base shells include base_head.html, theme.js, and dual theme attrs.
4. Responsive rules are intact (desktop anti-wrap sidebar + mobile/tablet breakpoints).
5. No invented --rl-* tokens, invalid @apply directives, or wrong dark selectors.
"""

from pathlib import Path
import re


PLATFORM_ROOT = Path(__file__).resolve().parents[2]
CSS_ROOT = PLATFORM_ROOT / "portal" / "static" / "portal" / "css"
PORTAL_TEMPLATES = PLATFORM_ROOT / "portal" / "templates"
PANEL_TEMPLATES = PLATFORM_ROOT / "panel" / "templates"
ACCOUNTS_TEMPLATES = PLATFORM_ROOT / "accounts" / "templates"

REQUIRED_RL_TOKENS = (
    "--color-bg",
    "--color-surface",
    "--color-surface-2",
    "--color-text",
    "--color-text-soft",
    "--color-border",
    "--color-primary",
    "--color-primary-rgb",
    "--color-primary-hover",
    "--color-on-primary",
    "--color-secondary",
    "--color-accent",
    "--color-success",
    "--color-warning",
    "--color-danger",
    "--color-focus-ring",
    "--color-hero-start",
    "--color-hero-end",
    "--shadow-soft",
    "--shadow-card",
)

REQUIRED_BOOTSTRAP_BRIDGE_TOKENS = (
    "--bs-body-bg",
    "--bs-body-color",
    "--bs-secondary-color",
    "--bs-tertiary-bg",
    "--bs-border-color",
    "--bs-primary",
    "--bs-primary-rgb",
    "--bs-link-color",
    "--bs-link-hover-color",
)


def _strip_css_comments(text: str) -> str:
    return re.sub(r"/\*.*?\*/", "", text, flags=re.DOTALL)


def test_variables_css_defines_canonical_light_dark_and_bootstrap_bridge():
    variables_css = _strip_css_comments(
        (CSS_ROOT / "base" / "variables.css").read_text(encoding="utf-8")
    )
    assert ":root" in variables_css
    assert '[data-theme="dark"]' in variables_css

    root_block, dark_block = variables_css.split('[data-theme="dark"]', 1)
    for token in REQUIRED_RL_TOKENS + REQUIRED_BOOTSTRAP_BRIDGE_TOKENS:
        assert f"{token}:" in root_block, f"Missing light token {token} in variables.css"
        assert f"{token}:" in dark_block, f"Missing dark token {token} in variables.css"


def test_site_and_panel_base_shells_share_theme_contract():
    for rel_path in (
        Path("portal/templates/portal/base.html"),
        Path("panel/templates/panel/base.html"),
    ):
        content = (PLATFORM_ROOT / rel_path).read_text(encoding="utf-8")
        assert 'data-theme="light"' in content, f"{rel_path} missing data-theme attribute"
        assert 'data-bs-theme="light"' in content, f"{rel_path} missing data-bs-theme attribute"
        assert "core/includes/base_head.html" in content, f"{rel_path} missing shared base_head.html"
        assert "portal/js/theme.js" in content, f"{rel_path} missing shared theme.js"


def test_responsive_layout_rules_are_present_in_css():
    sidebar_css = _strip_css_comments((CSS_ROOT / "layout" / "sidebar.css").read_text(encoding="utf-8"))
    app_css = _strip_css_comments((CSS_ROOT / "layout" / "app.css").read_text(encoding="utf-8"))
    filter_css = _strip_css_comments((CSS_ROOT / "layout" / "filter.css").read_text(encoding="utf-8"))

    assert "--color-primary-text" not in sidebar_css
    assert ".row:has(> .app-sidebar)" in sidebar_css
    assert "flex-wrap: nowrap" in sidebar_css
    assert "min-width: 0" in sidebar_css
    assert "@media (max-width: 991.98px)" in sidebar_css
    assert "@media (max-width: 991.98px)" in app_css
    assert "@media (max-width: 992px)" in filter_css


def test_single_source_of_colors_no_literals_outside_variables_css():
    """Every active CSS file (including pages/*.css) must be 100% free of raw #hex/rgb/rgba."""
    color_literal_re = re.compile(r"#[0-9a-fA-F]{3,8}\b|rgba?\s*\(", re.IGNORECASE)

    checked = 0
    for css_file in CSS_ROOT.rglob("*.css"):
        rel = css_file.relative_to(CSS_ROOT).as_posix()
        if "copy" in rel.lower() or rel == "base/variables.css":
            continue
        checked += 1
        cleaned = _strip_css_comments(css_file.read_text(encoding="utf-8"))
        assert "--rl-" not in cleaned, f"Non-existent --rl-* token in {rel}"
        assert "@apply" not in cleaned, f"Invalid @apply directive in {rel}"

        literals = color_literal_re.findall(cleaned)
        assert not literals, (
            f"Hardcoded color literals {literals} found in {rel}. "
            "All institutional and theme colors must live exclusively in base/variables.css."
        )

    assert checked >= 12, "Expected all modular and page CSS files to be linted"


def test_reset_css_defines_focus_visible_and_reduced_motion():
    reset_css = _strip_css_comments((CSS_ROOT / "base" / "reset.css").read_text(encoding="utf-8"))
    assert ":focus-visible" in reset_css
    assert "prefers-reduced-motion: reduce" in reset_css


def test_active_templates_follow_dark_mode_bs5_and_a11y_floor():
    banned_patterns = ("bg-white", "bg-light", "font-weight-bold", "javascript:void")
    for root in (PORTAL_TEMPLATES, PANEL_TEMPLATES, ACCOUNTS_TEMPLATES):
        for tpl in root.rglob("*.html"):
            if tpl.name == "password_reset_email.html":
                continue
            content = tpl.read_text(encoding="utf-8", errors="ignore")
            rel = tpl.relative_to(PLATFORM_ROOT).as_posix()
            for pattern in banned_patterns:
                assert pattern not in content, f"Banned pattern '{pattern}' found in {rel}"


def test_accounts_web_templates_extend_canonical_base():
    for name in (
        "login.html",
        "password_reset.html",
        "password_reset_done.html",
        "password_reset_confirm.html",
        "password_reset_complete.html",
        "perfil.html",
    ):
        content = (ACCOUNTS_TEMPLATES / "accounts" / name).read_text(encoding="utf-8")
        assert '{% extends "accounts/auth_base.html" %}' in content or '{% extends "portal/base.html" %}' in content, (
            f"accounts/templates/accounts/{name} must extend auth_base.html or portal/base.html"
        )


def test_active_templates_do_not_use_invented_rl_tokens_or_wrong_dark_selector():
    for root in (PORTAL_TEMPLATES, PANEL_TEMPLATES):
        for tpl in root.rglob("*.html"):
            content = tpl.read_text(encoding="utf-8", errors="ignore")
            rel = tpl.relative_to(PLATFORM_ROOT).as_posix()
            assert "--rl-" not in content, f"Non-existent --rl-* variable referenced in {rel}"
            assert '[data-bs-theme="dark"]' not in content, (
                f'Use [data-theme="dark"] instead of [data-bs-theme="dark"] in {rel}'
            )
