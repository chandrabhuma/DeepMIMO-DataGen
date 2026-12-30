
from unittest.mock import MagicMock, patch

import numpy as np

from deepmimo_datagen import (
    ChannelConfig,
    DeepMIMOGenerator,
    GenerationResult,
)


# Mock classes matching DeepMIMO v4 type names
class Dataset(MagicMock):
    pass


class MacroDataset(MagicMock):
    pass


def create_mock_dataset(num_receivers=5, max_paths=4):

    dataset = Dataset()

    dataset.max_paths = max_paths
    dataset.tx_pos = np.array([[0.0, 0.0, 10.0]])
    dataset.rx_pos = np.zeros((num_receivers, 3))
    dataset.num_paths = np.full(num_receivers, 2)
    dataset.delay = np.ones((num_receivers, max_paths))

    return dataset


@patch.object(DeepMIMOGenerator, "_ensure_scene_downloaded")
@patch("deepmimo_datagen.generator.dm.load")
@patch("deepmimo_datagen.generator.dm.ChannelParameters")
def test_single_tx_csi_generation(
    mock_parameters, mock_load, mock_download
):

    dataset = create_mock_dataset()
    mock_load.return_value = dataset

    expected_csi = np.ones((5, 1, 1, 512), dtype=np.complex64)
    dataset.compute_channels.return_value = expected_csi

    config = ChannelConfig(outputs=("csi",))

    result = DeepMIMOGenerator("test_scene", config).generate()

    assert result.num_tx_rx_combinations == 1
    assert result.total_receivers == 5
    assert np.array_equal(result.tx_rx_datasets[0].csi, expected_csi)
    assert result.tx_rx_datasets[0].cir is None


@patch.object(DeepMIMOGenerator, "_ensure_scene_downloaded")
@patch("deepmimo_datagen.generator.dm.load")
@patch("deepmimo_datagen.generator.dm.ChannelParameters")
def test_cir_only_generation(
    mock_parameters, mock_load, mock_download
):

    dataset = create_mock_dataset()
    mock_load.return_value = dataset

    expected_cir = np.ones((5, 1, 1, 4), dtype=np.complex64)
    dataset.compute_channels.return_value = expected_cir

    config = ChannelConfig(outputs=("cir",))

    result = DeepMIMOGenerator("test_scene", config).generate()

    item = result.tx_rx_datasets[0]

    assert item.cir is not None
    assert item.csi is None
    assert np.array_equal(item.cir, expected_cir)


@patch.object(DeepMIMOGenerator, "_ensure_scene_downloaded")
@patch("deepmimo_datagen.generator.dm.load")
@patch("deepmimo_datagen.generator.dm.ChannelParameters")
def test_csi_and_cir_generation(
    mock_parameters, mock_load, mock_download
):

    dataset = create_mock_dataset()
    mock_load.return_value = dataset

    csi = np.ones((5, 1, 1, 512), dtype=np.complex64)
    cir = np.ones((5, 1, 1, 4), dtype=np.complex64)

    dataset.compute_channels.side_effect = [csi, cir]

    config = ChannelConfig(outputs=("csi", "cir"))

    result = DeepMIMOGenerator("test_scene", config).generate()

    item = result.tx_rx_datasets[0]

    assert np.array_equal(item.csi, csi)
    assert np.array_equal(item.cir, cir)


@patch.object(DeepMIMOGenerator, "_ensure_scene_downloaded")
@patch("deepmimo_datagen.generator.dm.load")
@patch("deepmimo_datagen.generator.dm.ChannelParameters")
def test_multi_tx_generation(
    mock_parameters, mock_load, mock_download
):

    dataset1 = create_mock_dataset()
    dataset2 = create_mock_dataset()

    macro_dataset = MacroDataset()
    macro_dataset.datasets = [dataset1, dataset2]

    mock_load.return_value = macro_dataset

    dataset1.compute_channels.return_value = np.ones(
        (5, 1, 1, 512), dtype=np.complex64
    )

    dataset2.compute_channels.return_value = np.ones(
        (5, 1, 1, 512), dtype=np.complex64
    )

    config = ChannelConfig(outputs=("csi",))

    result = DeepMIMOGenerator("test_scene", config).generate()

    assert result.num_tx_rx_combinations == 2
    assert result.total_receivers == 10
    assert result.tx_rx_datasets[0].tx_id == 0
    assert result.tx_rx_datasets[1].tx_id == 1


@patch.object(DeepMIMOGenerator, "_ensure_scene_downloaded")
@patch("deepmimo_datagen.generator.dm.load")
@patch("deepmimo_datagen.generator.dm.ChannelParameters")
def test_scene_loading_parameters(
    mock_parameters, mock_load, mock_download
):

    dataset = create_mock_dataset()
    mock_load.return_value = dataset

    dataset.compute_channels.return_value = np.ones(
        (5, 1, 1, 512), dtype=np.complex64
    )

    config = ChannelConfig(outputs=("csi",))

    generator = DeepMIMOGenerator(
        "test_scene",
        config,
        load_params={"test_parameter": True}
    )

    generator.generate()

    mock_load.assert_called_once_with(
        "test_scene",
        test_parameter=True
    )


def test_generation_result_empty():

    result = GenerationResult(
        scene_name="test_scene",
        config={}
    )

    assert result.num_tx_rx_combinations == 0
    assert result.total_receivers == 0



def test_automatic_scene_download(tmp_path):
    generator = DeepMIMOGenerator(
        scene_name="test_scene",
        config=ChannelConfig(outputs=("csi",)),
    )

    with patch(
        "deepmimo_datagen.generator.dm.__file__",
        str(tmp_path / "deepmimo" / "__init__.py"),
    ):
        with patch(
            "deepmimo_datagen.generator.dm.download"
        ) as mock_download:
            with patch(
                "pathlib.Path.exists",
                side_effect=[False, True],
            ):
                generator._ensure_scene_downloaded()

            mock_download.assert_called_once_with("test_scene")


def test_scene_download_failure(tmp_path):
    generator = DeepMIMOGenerator(scene_name="missing_scene")

    with patch(
        "deepmimo_datagen.generator.dm.__file__",
        str(tmp_path / "deepmimo" / "__init__.py"),
    ):
        with patch("deepmimo_datagen.generator.dm.download"):
            with patch("pathlib.Path.exists", return_value=False):
                import pytest

                with pytest.raises(FileNotFoundError):
                    generator._ensure_scene_downloaded()


def test_unsupported_dataset_type():
    generator = DeepMIMOGenerator(scene_name="test_scene")

    unsupported_dataset = object()

    import pytest

    with pytest.raises(TypeError, match="Unsupported DeepMIMO dataset type"):
        generator._get_datasets(unsupported_dataset)


def test_default_configuration():
    generator = DeepMIMOGenerator(scene_name="test_scene")

    assert isinstance(generator.config, ChannelConfig)
    assert generator.config.outputs == ("csi",)
    assert generator.load_params == {}


def test_existing_scene_skips_download():
    generator = DeepMIMOGenerator(scene_name="existing_scene")

    with patch(
        "deepmimo_datagen.generator.Path.exists",
        return_value=True,
    ):
        with patch(
            "deepmimo_datagen.generator.dm.download"
        ) as mock_download:
            generator._ensure_scene_downloaded()

            mock_download.assert_not_called()
