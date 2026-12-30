
from unittest.mock import patch

from deepmimo_datagen import select_scene


MOCK_SCENES = [
    "asu_campus_3p5",
    "city_28_mumbai_3p5",
    "city_0_newyork_28",
]


@patch("deepmimo_datagen.scenes.dm.search")
@patch("builtins.input", side_effect=["mumbai", "1"])
def test_select_filtered_scene(mock_input, mock_search):
    mock_search.return_value = MOCK_SCENES

    selected = select_scene()

    assert selected == "city_28_mumbai_3p5"


@patch("deepmimo_datagen.scenes.dm.search")
@patch("builtins.input", side_effect=["", "2"])
def test_select_scene_from_all(mock_input, mock_search):
    mock_search.return_value = MOCK_SCENES

    selected = select_scene()

    assert selected == "city_28_mumbai_3p5"


@patch("deepmimo_datagen.scenes.dm.search")
@patch("builtins.input", side_effect=["tokyo", "mumbai", "1"])
def test_retry_after_no_matches(mock_input, mock_search):
    mock_search.return_value = MOCK_SCENES

    selected = select_scene()

    assert selected == "city_28_mumbai_3p5"


@patch("deepmimo_datagen.scenes.dm.search")
@patch("builtins.input", side_effect=["mumbai", "5", "mumbai", "1"])
def test_invalid_selection_then_valid(mock_input, mock_search):
    mock_search.return_value = MOCK_SCENES

    selected = select_scene()

    assert selected == "city_28_mumbai_3p5"


@patch("deepmimo_datagen.scenes.dm.search")
@patch("builtins.input", side_effect=["mumbai", "abc", "mumbai", "1"])
def test_non_numeric_selection(mock_input, mock_search):
    mock_search.return_value = MOCK_SCENES

    selected = select_scene()

    assert selected == "city_28_mumbai_3p5"


@patch("deepmimo_datagen.scenes.dm.search")
@patch("builtins.input", side_effect=["mumbai", "b", "newyork", "1"])
def test_back_to_search(mock_input, mock_search):
    mock_search.return_value = MOCK_SCENES

    selected = select_scene()

    assert selected == "city_0_newyork_28"


@patch("deepmimo_datagen.scenes.dm.search")
@patch("builtins.input", side_effect=["q"])
def test_cancel_at_filter(mock_input, mock_search):
    mock_search.return_value = MOCK_SCENES

    selected = select_scene()

    assert selected is None


@patch("deepmimo_datagen.scenes.dm.search")
@patch("builtins.input", side_effect=["mumbai", "q"])
def test_cancel_at_selection(mock_input, mock_search):
    mock_search.return_value = MOCK_SCENES

    selected = select_scene()

    assert selected is None
