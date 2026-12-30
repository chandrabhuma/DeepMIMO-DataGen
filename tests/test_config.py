
import pytest

from deepmimo_datagen import ChannelConfig


def test_default_configuration():
    config = ChannelConfig()

    assert config.outputs == ("csi",)
    assert config.bandwidth == 10e6
    assert config.num_subcarriers == 512
    assert config.doppler == 0


def test_csi_cir_configuration():
    config = ChannelConfig(outputs=("csi", "cir"))

    assert config.outputs == ("csi", "cir")


def test_output_case_normalization():
    config = ChannelConfig(outputs=("CSI", "CIR"))

    assert config.outputs == ("csi", "cir")


def test_empty_outputs():
    with pytest.raises(ValueError):
        ChannelConfig(outputs=())


def test_invalid_output():
    with pytest.raises(ValueError):
        ChannelConfig(outputs=("csi", "invalid"))


def test_invalid_bandwidth():
    with pytest.raises(ValueError):
        ChannelConfig(bandwidth=0)


def test_invalid_subcarriers():
    with pytest.raises(ValueError):
        ChannelConfig(num_subcarriers=0)


def test_invalid_num_paths():
    with pytest.raises(ValueError):
        ChannelConfig(num_paths=0)


def test_invalid_antenna_shape():
    with pytest.raises(ValueError):
        ChannelConfig(tx_antenna_shape=(1, 0))


def test_invalid_antenna_spacing():
    with pytest.raises(ValueError):
        ChannelConfig(antenna_spacing=0)


def test_static_channel_only():
    with pytest.raises(ValueError):
        ChannelConfig(doppler=1)


def test_deepmimo_parameter_conversion():
    config = ChannelConfig(
        outputs=("csi", "cir"),
        bandwidth=20e6,
        num_subcarriers=256,
        num_paths=10
    )

    params = config.to_deepmimo_dict(scene_max_paths=25)

    assert params["num_paths"] == 10
    assert params["doppler"] == 0
    assert params["freq_domain"] == 1
    assert params["ofdm"]["bandwidth"] == 20e6
    assert params["ofdm"]["subcarriers"] == 256
    assert len(params["ofdm"]["selected_subcarriers"]) == 256


def test_requested_paths_exceed_scene_limit():
    config = ChannelConfig(num_paths=30)

    with pytest.raises(ValueError):
        config.to_deepmimo_dict(scene_max_paths=25)


def test_default_paths_use_scene_maximum():
    config = ChannelConfig(num_paths=None)

    params = config.to_deepmimo_dict(scene_max_paths=10)

    assert params["num_paths"] == 10
