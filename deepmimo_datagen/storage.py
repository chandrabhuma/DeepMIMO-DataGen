
import json
from pathlib import Path

import numpy as np


def save_result(result, output_dir):
    """
    Save generated DeepMIMO channel data.

    Each TX-RX combination is stored in a separate compressed NPZ file.
    Dataset-level information is stored in metadata.json.
    """

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    metadata = {
        "scene_name": result.scene_name,
        "config": result.config,
        "num_tx_rx_combinations": result.num_tx_rx_combinations,
        "total_receivers": result.total_receivers,
        "datasets": [],
    }

    for item in result.tx_rx_datasets:

        filename = f"tx_{item.tx_id:03d}.npz"
        filepath = output_dir / filename

        arrays = {
            "tx_position": np.asarray(item.tx_position),
            "rx_positions": np.asarray(item.rx_positions),
            "num_paths": np.asarray(item.num_paths),
            "delays": np.asarray(item.delays),
        }

        if item.csi is not None:
            arrays["csi"] = np.asarray(item.csi)

        if item.cir is not None:
            arrays["cir"] = np.asarray(item.cir)

        np.savez_compressed(filepath, **arrays)

        dataset_info = {
            "tx_id": item.tx_id,
            "filename": filename,
            "tx_position": np.asarray(item.tx_position).tolist(),
            "num_receivers": len(item.rx_positions),
            "arrays": {
                name: {
                    "shape": list(array.shape),
                    "dtype": str(array.dtype),
                }
                for name, array in arrays.items()
            },
        }

        metadata["datasets"].append(dataset_info)

        print(f"Saved: {filepath}")

    metadata_path = output_dir / "metadata.json"

    with open(metadata_path, "w") as f:
        json.dump(metadata, f, indent=4)

    print(f"\nMetadata saved: {metadata_path}")
    print("Total TX-RX combinations saved:", len(result.tx_rx_datasets))

    return output_dir
