"""Sphinx configuration file for Kata documentation."""

# -- Project information -----------------------------------------------------
project = "Mars Rover Kata"
copyright = "2026, Luka Todor"
author = "Luka Todor"
release = "1.0.0"

# -- General configuration ---------------------------------------------------
extensions = [
    "sphinx_wagtail_theme",
    "myst_parser",
    "sphinx_new_tab_link",
]

new_tab_link_show_external_link_icon = True

exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]

# -- Options for HTML output -------------------------------------------------
html_theme = "sphinx_wagtail_theme"

html_theme_options = {
    "project_name": "Mars Rover Kata",
    "github_url": "https://github.com/lukatodor/agentic-sdlc-luka-todor/blob/main/docs/",
    "footer_links": "",
}

html_show_copyright = True
html_last_updated_fmt = "%b %d, %Y"
html_show_sphinx = False

# -- MyST Parser configuration -----------------------------------------------
myst_enable_extensions = [
    "colon_fence",
    "deflist",
    "tasklist",
]

myst_heading_anchors = 3
exclude_patterns += ["architecture/arc42-notes.md"]
