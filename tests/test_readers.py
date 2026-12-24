"""Check the summary, figure and limited explorer payload against the pilot."""

from pathlib import Path
import json
from xml.etree import ElementTree

import pytest

from cascades.readers import FIGURE, ROOT, figure, overview, page, public_data
from cascades.report import update_markdown


def analysis():
    return json.loads(Path("results/analysis.json").read_bytes())


def test_public_payload_has_only_board_values():
    data = analysis()
    data["runs"][0]["request"] = "omitted-private-field"
    data["runs"][0]["probes"]["3"]["private"] = "omitted-private-field"
    data["model"] = "omitted-private-field"
    boards = public_data(data)
    site = page(boards)
    assert len(boards) == 4
    assert sum(len(r["predictions"]) for b in boards.values() for r in b.values()) == 84
    assert sum(len(r["probes"]) for b in boards.values() for r in b.values()) == 24
    assert "omitted-private-field" not in site
    assert "__BOARDS__" not in site
    assert "data/pilot" not in site
    assert boards["RRBBBBB"]["choices"]["probes"]["7"] == ["R", "R"]
    assert boards["RRBBBBB"]["transparent"]["probes"]["7"] == ["B", "B"]


def test_bad_or_incomplete_boards_fail():
    data = analysis()
    data["runs"][0]["predictions"] = "invalid"
    with pytest.raises(ValueError):
        public_data(data)
    data = analysis()
    data["runs"].pop()
    with pytest.raises(ValueError):
        public_data(data)


def test_readme_render_preserves_prose():
    boards = public_data(analysis())
    md = "Lead\n<!-- headline -->\nold\n<!-- /headline -->\nEnd"
    new = update_markdown(md, {"headline": overview(boards)})
    assert new == md.replace("old", overview(boards)[0])
    assert FIGURE.as_posix() in ROOT.read_text()
    svg = ElementTree.fromstring(figure(boards))
    assert len(svg.findall(".//{http://www.w3.org/2000/svg}circle")) == 56
