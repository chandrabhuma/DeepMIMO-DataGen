
import pytest

from unittest.mock import patch

from deepmimo_datagen import list_scenes


MOCK_SCENES = [
    "asu_campus_3p5",
    "city_0_newyork_3p5",
    "city_28_mumbai_3p5",
    "city_0_newyork_28",
    "i3_60",
    "i3_2p4",
    "asu_campus_3p5",
]


@patch("deepmimo_datagen.scenes.dm.search")
def test_list_all_unique_scenes(mock_search):
    mock_search.return_value = MOCK_SCENES

    scenes = list_scenes(verbose=False)

    assert len(scenes) == 6
    assert scenes[0] == "asu_campus_3p5"
    assert len(scenes) == len(set(scenes))


@patch("deepmimo_datagen.scenes.dm.search")
def test_list_scenes_without_duplicate_removal(mock_search):
    mock_search.return_value = MOCK_SCENES

    scenes = list_scenes(unique=False, verbose=False)

    assert len(scenes) == 7


@patch("deepmimo_datagen.scenes.dm.search")
def test_filter_mumbai(mock_search):
    mock_search.return_value = MOCK_SCENES

    scenes = list_scenes(filter="mumbai", verbose=False)

    assert scenes == ["city_28_mumbai_3p5"]


@patch("deepmimo_datagen.scenes.dm.search")
def test_filter_case_insensitive(mock_search):
    mock_search.return_value = MOCK_SCENES

    scenes = list_scenes(filter="MUMBAI", verbose=False)

    assert scenes == ["city_28_mumbai_3p5"]


@patch("deepmimo_datagen.scenes.dm.search")
def test_filter_28(mock_search):
    mock_search.return_value = MOCK_SCENES

    scenes = list_scenes(filter="28", verbose=False)

    assert len(scenes) == 2


@patch("deepmimo_datagen.scenes.dm.search")
def test_filter_no_matches(mock_search):
    mock_search.return_value = MOCK_SCENES

    scenes = list_scenes(filter="tokyo", verbose=False)

    assert scenes == []


@patch("deepmimo_datagen.scenes.dm.search")
def test_filter_with_whitespace(mock_search):
    mock_search.return_value = MOCK_SCENES

    scenes = list_scenes(filter="  mumbai  ", verbose=False)

    assert scenes == ["city_28_mumbai_3p5"]


@patch("deepmimo_datagen.scenes.dm.search")
def test_verbose_output(mock_search, capsys):
    mock_search.return_value = MOCK_SCENES

    list_scenes(filter="mumbai", verbose=True)

    output = capsys.readouterr().out

    assert "Matching DeepMIMO scenes: 1" in output
    assert "city_28_mumbai_3p5" in output


@patch("deepmimo_datagen.scenes.dm.search")
def test_returns_list(mock_search):
    mock_search.return_value = MOCK_SCENES

    scenes = list_scenes(verbose=False)

    assert isinstance(scenes, list)
