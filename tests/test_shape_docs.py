"""The figures in docs/shapes.md are drawn from the JSON-LD shown beside them.

This fails when a snippet in the catalogue has changed and
docs/build_shape_figures.py has not been run since."""

from conftest import shape_figures


def test_every_shape_has_a_snippet_and_an_up_to_date_figure() -> None:
    text = shape_figures.CATALOGUE.read_text()
    assert text.count("<!-- shape:") == len(shape_figures.snippets()), "a shape marker has no JSON-LD block"
    on_disk = {path.name: path.read_text() for path in shape_figures.FIGURES.glob("*.svg")}
    assert on_disk == shape_figures.build()
