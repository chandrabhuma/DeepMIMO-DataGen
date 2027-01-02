
from dataclasses import dataclass, field, asdict
from typing import Optional
from pathlib import Path

import deepmimo as dm

from .config import ChannelConfig


@dataclass
class TXRXChannel:
    """Channel data associated with one TX-RX combination."""

    tx_id: int
    tx_position: object
    rx_positions: object
    num_paths: object
    delays: object

    csi: Optional[object] = None
    cir: Optional[object] = None


@dataclass
class GenerationResult:
    """Complete output from DeepMIMO channel generation."""

    scene_name: str
    config: dict
    tx_rx_datasets: list = field(default_factory=list)

    @property
    def num_tx_rx_combinations(self):
        return len(self.tx_rx_datasets)

    @property
    def total_receivers(self):
        return sum(
            len(item.rx_positions)
            for item in self.tx_rx_datasets
        )


class DeepMIMOGenerator:
    """Generate static CSI and CIR using DeepMIMO v4."""

    def __init__(
        self,
        scene_name: str,
        config: Optional[ChannelConfig] = None,
        load_params: Optional[dict] = None,
    ):

        self.scene_name = scene_name
        self.config = config or ChannelConfig()
        self.load_params = load_params or {}

    def _ensure_scene_downloaded(self):
    """Automatically download the scene if it is not available locally."""

        scene_path = Path(
            dm.get_scenario_folder(self.scene_name)
        )
    
        if scene_path.exists():
            print("Scene already available locally.")
            return
    
        print(f"Scene not found locally. Downloading: {self.scene_name}")
    
        dm.download(self.scene_name)
    
        # Resolve the path again after downloading
        scene_path = Path(
            dm.get_scenario_folder(self.scene_name)
        )
    
        if not scene_path.exists():
            raise FileNotFoundError(
                f"Scene download failed or expected directory was not found: "
                f"{scene_path}"
            )
    
        print("Scene downloaded successfully.")

    def _get_datasets(self, scene_data):
        """Extract individual Dataset objects."""

        if type(scene_data).__name__ == "MacroDataset":
            return list(scene_data.datasets)

        if type(scene_data).__name__ == "Dataset":
            return [scene_data]

        raise TypeError(
            f"Unsupported DeepMIMO dataset type: "
            f"{type(scene_data).__name__}"
        )

    def _generate_channel(self, dataset, freq_domain):

        dm_config = self.config.to_deepmimo_dict(
            scene_max_paths=dataset.max_paths
        )

        dm_config["freq_domain"] = freq_domain

        params = dm.ChannelParameters(data=dm_config)

        return dataset.compute_channels(params)

    def generate(self):

        print(f"Preparing scene: {self.scene_name}")

        # Automatically download missing scene
        self._ensure_scene_downloaded()

        # Load the scene
        print(f"Loading scene: {self.scene_name}")

        scene_data = dm.load(
            self.scene_name,
            **self.load_params
        )

        datasets = self._get_datasets(scene_data)

        print(f"TX-RX combinations: {len(datasets)}")

        results = []

        for tx_id, dataset in enumerate(datasets):

            print(f"\nGenerating TX-RX combination {tx_id}")

            csi = None
            cir = None

            if "csi" in self.config.outputs:
                csi = self._generate_channel(dataset, 1)
                print("CSI shape:", csi.shape)

            if "cir" in self.config.outputs:
                cir = self._generate_channel(dataset, 0)
                print("CIR shape:", cir.shape)

            results.append(
                TXRXChannel(
                    tx_id=tx_id,
                    tx_position=dataset.tx_pos,
                    rx_positions=dataset.rx_pos,
                    num_paths=dataset.num_paths,
                    delays=dataset.delay,
                    csi=csi,
                    cir=cir,
                )
            )

        result = GenerationResult(
            scene_name=self.scene_name,
            config=asdict(self.config),
            tx_rx_datasets=results,
        )

        print("\nChannel generation completed.")
        print("TX-RX combinations:", result.num_tx_rx_combinations)
        print("Total receivers across combinations:", result.total_receivers)

        return result
