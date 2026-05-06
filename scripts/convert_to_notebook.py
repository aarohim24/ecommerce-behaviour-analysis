"""
convert_to_notebook.py
----------------------
Convert notebooks/ecommerce_analysis.py (percent-format script) to a
proper Jupyter .ipynb file.

Run from the project root:
    python scripts/convert_to_notebook.py
"""

import json, re, os

SRC  = os.path.join(os.path.dirname(__file__), "..", "notebooks", "ecommerce_analysis.py")
DEST = os.path.join(os.path.dirname(__file__), "..", "notebooks", "ecommerce_analysis.ipynb")


def parse_cells(script: str) -> list[dict]:
    """Split percent-format script into notebook cells."""
    cells = []
    # Split on cell markers
    parts = re.split(r"^# %%", script, flags=re.MULTILINE)

    for part in parts:
        if not part.strip():
            continue

        if part.startswith(" [markdown]"):
            # Markdown cell: strip the marker line, clean comment characters
            lines = part.split("\n")[1:]
            source = [re.sub(r"^# ?", "", l) + "\n" for l in lines if l.strip() or True]
            # Remove trailing blank lines
            while source and source[-1].strip() == "":
                source.pop()
            source = [l for l in source if not l.strip().startswith("# %%")]
            cells.append({
                "cell_type": "markdown",
                "metadata": {},
                "source": source,
            })
        else:
            # Code cell
            lines = part.split("\n")[1:]  # drop the blank first line after marker
            source = [l + "\n" for l in lines]
            while source and source[-1].strip() == "":
                source.pop()
            if not source:
                continue
            cells.append({
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": source,
            })

    return cells


def build_notebook(cells: list[dict]) -> dict:
    return {
        "nbformat": 4,
        "nbformat_minor": 5,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3"
            },
            "language_info": {
                "name": "python",
                "version": "3.11.0"
            }
        },
        "cells": cells
    }


if __name__ == "__main__":
    with open(SRC, "r") as f:
        script = f.read()

    cells    = parse_cells(script)
    notebook = build_notebook(cells)

    with open(DEST, "w") as f:
        json.dump(notebook, f, indent=1)

    print(f"Notebook written to: {DEST}")
    print(f"Total cells: {len(cells)}")
