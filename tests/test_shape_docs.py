"""The figures and snippets in docs/shapes.md are generated from examples/shapes/.

These fail when a snippet has changed and docs/build_shape_figures.py has not
been run since."""

import importlib.util

from conftest import ROOT

spec = importlib.util.spec_from_file_location("build_shape_figures", ROOT / "docs" / "build_shape_figures.py")
figures = importlib.util.module_from_spec(spec)
spec.loader.exec_module(figures)


def test_every_snippet_has_an_up_to_date_figure() -> None:
    on_disk = {path.name: path.read_text() for path in figures.FIGURES.glob("*.svg")}
    assert on_disk == figures.build()


def test_the_catalogue_shows_every_snippet_as_it_stands() -> None:
    text = figures.CATALOGUE.read_text()
    assert text == figures.catalogue(text)
    shown = {name for _, name, _, _ in figures.MARKER.findall(text)}
    assert shown == {path.stem for path in figures.SNIPPETS.glob("*.jsonld")}
