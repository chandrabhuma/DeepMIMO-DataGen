
import json
import numpy as np

from deepmimo_datagen import GenerationResult, TXRXChannel, save_result


def create_channel(tx_id=0, num_receivers=5):
    return TXRXChannel(
        tx_id=tx_id,
        tx_position=np.array([[0.0, 0.0, 10.0]], dtype=np.float32),
        rx_positions=np.zeros((num_receivers, 3), dtype=np.float32),
        num_paths=np.full(num_receivers, 2),
        delays=np.ones((num_receivers, 4), dtype=np.float32),
        csi=np.ones((num_receivers, 1, 1, 8), dtype=np.complex64)
            * (1 + 2j),
        cir=np.ones((num_receivers, 1, 1, 4), dtype=np.complex64)
            * (3 + 4j),
    )


def test_save_result_creates_files(tmp_path):
    result = GenerationResult(
        scene_name="test_scene",
        config={"bandwidth": 10e6},
        tx_rx_datasets=[create_channel()],
    )

    output = save_result(result, tmp_path)

    assert output == tmp_path
    assert (tmp_path / "metadata.json").exists()
    assert (tmp_path / "tx_000.npz").exists()


def test_metadata_content(tmp_path):
    result = GenerationResult(
        scene_name="test_scene",
        config={"bandwidth": 10e6},
        tx_rx_datasets=[create_channel()],
    )

    save_result(result, tmp_path)

    with open(tmp_path / "metadata.json") as f:
        metadata = json.load(f)

    assert metadata["scene_name"] == "test_scene"
    assert metadata["num_tx_rx_combinations"] == 1
    assert metadata["total_receivers"] == 5
    assert metadata["datasets"][0]["num_receivers"] == 5


def test_complex_data_preserved(tmp_path):
    result = GenerationResult(
        scene_name="test_scene",
        config={},
        tx_rx_datasets=[create_channel()],
    )

    save_result(result, tmp_path)

    with np.load(tmp_path / "tx_000.npz", allow_pickle=False) as data:
        assert data["csi"].dtype == np.complex64
        assert data["cir"].dtype == np.complex64
        assert np.all(data["csi"] == 1 + 2j)
        assert np.all(data["cir"] == 3 + 4j)


def test_nan_delays_preserved(tmp_path):
    channel = create_channel()
    channel.delays[0, 2:] = np.nan

    result = GenerationResult(
        scene_name="test_scene",
        config={},
        tx_rx_datasets=[channel],
    )

    save_result(result, tmp_path)

    with np.load(tmp_path / "tx_000.npz", allow_pickle=False) as data:
        assert np.isnan(data["delays"][0, 2:]).all()


def test_optional_channel_outputs(tmp_path):
    channel = create_channel()
    channel.csi = None

    result = GenerationResult(
        scene_name="test_scene",
        config={},
        tx_rx_datasets=[channel],
    )

    save_result(result, tmp_path)

    with np.load(tmp_path / "tx_000.npz", allow_pickle=False) as data:
        assert "csi" not in data
        assert "cir" in data


def test_multiple_tx_combinations(tmp_path):
    result = GenerationResult(
        scene_name="test_scene",
        config={},
        tx_rx_datasets=[
            create_channel(tx_id=0, num_receivers=5),
            create_channel(tx_id=1, num_receivers=8),
        ],
    )

    save_result(result, tmp_path)

    assert (tmp_path / "tx_000.npz").exists()
    assert (tmp_path / "tx_001.npz").exists()

    with open(tmp_path / "metadata.json") as f:
        metadata = json.load(f)

    assert metadata["num_tx_rx_combinations"] == 2
    assert metadata["total_receivers"] == 13
