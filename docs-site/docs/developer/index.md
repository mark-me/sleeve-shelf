---
icon: lucide/code-xml
---

# Developer guide

Sleeve & Shelf is a single-user Flask app, written in Python, that keeps its data in plain JSON files read and written through DuckDB. This guide explains how the code is laid out and why, so a change lands in the right place.

## 🛠️ What you need to know first

- **Python with [uv](https://docs.astral.sh/uv/).** Always use the module form — `uv run python -m sleeve_shelf`, `uv run python -m pytest` — not the generated console scripts; some managed machines refuse those.
- **Flask, server-rendered.** One blueprint per screen, Jinja templates, a little vanilla JavaScript. Bootstrap, SortableJS, Cytoscape.js and the letters are vendored, so the app works offline.
- **No database server.** Every entity is one JSON file in the data directory; DuckDB reads and writes them with SQL.
- **English in the code and the docs; the UI in English and Dutch.** UI copy goes through Flask-Babel.

## 📜 Principles

These hold for every change:

Strict separation of concerns
:   Domain objects know nothing of storage or the web; the sorting engine is pure functions on domain objects; blueprints read a form, call a service, and render a template. See [Architecture](architecture.md).

Nothing is moved or lost silently
:   A proposal sits next to the current layout until accepted. A later workbook upload changes only the layout. A shelf can only be removed when empty. Changing the layout by hand keeps a version to go back to.

Sorting follows the owner's layout
:   The sorting goes by the owner's clusters, families, rules and order, and has to make sense for any collection. When a rule is unclear, try it on real data rather than reasoning from first principles alone; one collection shows where a rule goes wrong, but is not the norm.

Tests accompany every feature
:   They live in `tests/`, use real files in `tmp_path`, and drive the web layer through Flask's test client.

## 📚 Reference

The [Reference](reference/domain.md) pages are generated from the docstrings of the domain, the sorting engine, the store and the network; the pages around them explain how it fits together. Docstrings follow the Google style, and `uv run python -m ruff check src tests` and `tests/test_architecture.py` check them.

## 🗂️ The functional design

What the app does, screen by screen, is the [functional design](../project/features/index.md): one page per feature, with its rules. It moves with the code: a change in behaviour is reflected on its page in the same piece of work. The [decisions](../project/decisions.md) are the choices that shape the app, and the [known issues](../project/known-issues.md) what is undecided or not fixed yet.
