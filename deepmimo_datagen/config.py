
from dataclasses import dataclass, field
from typing import Tuple


@dataclass
class ChannelConfig:
    """Configuration for static DeepMIMO channel generation."""

    # Requested outputs
    outputs: Tuple[str, ...] = ("csi",)

    # OFDM configuration
    bandwidth: float = 10e6
    num_subcarriers: int = 512

    # Channel paths
    num_paths: int | None = None  # None uses the scene's available maximum

    # Antenna configuration: (vertical, horizontal)
    tx_antenna_shape: Tuple[int, int] = (1, 1)
    rx_antenna_shape: Tuple[int, int] = (1, 1)

    # Antenna settings
    antenna_spacing: float = 0.5
    radiation_pattern: str = "isotropic"

    # Static channel configuration
    doppler: int = 0
    rx_filter: int = 0

    def __post_init__(self):

        self.outputs = tuple(x.lower() for x in self.outputs)

        if not self.outputs:
            raise ValueError("At least one output must be requested.")

        if not set(self.outputs).issubset({"csi", "cir"}):
            raise ValueError("Supported outputs are 'csi' and 'cir'.")

        if self.bandwidth <= 0:
            raise ValueError("Bandwidth must be positive.")

        if self.num_subcarriers <= 0:
            raise ValueError("Number of subcarriers must be positive.")

        if self.num_paths is not None and self.num_paths <= 0:
            raise ValueError("num_paths must be positive or None.")

        for name, shape in [
            ("tx_antenna_shape", self.tx_antenna_shape),
            ("rx_antenna_shape", self.rx_antenna_shape),
        ]:
            if len(shape) != 2 or any(x <= 0 for x in shape):
                raise ValueError(f"{name} must contain two positive integers.")

        if self.antenna_spacing <= 0:
            raise ValueError("Antenna spacing must be positive.")

        if self.doppler != 0:
            raise ValueError("This version supports static channels only.")

    def to_deepmimo_dict(self, scene_max_paths: int):
        """Convert configuration into a DeepMIMO-compatible dictionary."""

        paths = self.num_paths if self.num_paths is not None else scene_max_paths

        if paths > scene_max_paths:
            raise ValueError(
                f"Requested {paths} paths, but scene supports "
                f"only {scene_max_paths}."
            )

        antenna_config = {
            "radiation_pattern": self.radiation_pattern,
            "rotation": [0, 0, 0],
            "spacing": self.antenna_spacing,
        }

        return {
            "bs_antenna": {
                **antenna_config,
                "shape": list(self.tx_antenna_shape),
            },
            "ue_antenna": {
                **antenna_config,
                "shape": list(self.rx_antenna_shape),
            },
            "doppler": 0,
            "num_paths": paths,
            "freq_domain": 1,
            "ofdm": {
                "bandwidth": self.bandwidth,
                "subcarriers": self.num_subcarriers,
                "selected_subcarriers": list(range(self.num_subcarriers)),
                "rx_filter": self.rx_filter,
            },
        }
