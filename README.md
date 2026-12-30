
# DeepMIMO-DataGen

**A lightweight Python toolkit for generating wireless channel datasets using DeepMIMO v4.**

DeepMIMO-DataGen simplifies the generation, organization, and storage of Channel State Information (CSI) and Channel Impulse Response (CIR) data from DeepMIMO ray-tracing scenarios.

It provides a simple Python interface for researchers and students to discover DeepMIMO scenarios, select a scene, generate channel datasets, and save the results without repeatedly implementing DeepMIMO loading and configuration routines.

---

## Features

- Simple Python API for channel generation.
- Online discovery of available DeepMIMO scenes.
- Interactive scene selection using numbered options.
- Keyword-based scene filtering.
- Automatic downloading of scenes when unavailable locally.
- Frequency-domain CSI generation.
- Complex path-domain CIR coefficient generation.
- Independent CSI-only and CIR-only generation.
- Simultaneous CSI and CIR generation.
- Single-TX and multi-TX scene support.
- Receiver positions and path-count preservation.
- Propagation delay information.
- Preservation of complex-valued channel data.
- Compressed NumPy storage.
- Automatic metadata generation.

---

## Installation

### Requirements

- Python 3.11 or later
- DeepMIMO v4
- NumPy

### Install from GitHub

```bash
git clone https://github.com/YOUR_USERNAME/DeepMIMO-DataGen.git
cd DeepMIMO-DataGen
pip install .
```

For development:

```bash
pip install -e ".[dev]"
```

---

## 1. Discover Available DeepMIMO Scenes

DeepMIMO-DataGen provides `list_scenes()` to retrieve available scenarios directly from the online DeepMIMO database.

Users do not need to manually visit the DeepMIMO website to find scene names.

```python
from deepmimo_datagen import list_scenes

scenes = list_scenes()
```

The function returns a Python list of unique scene names while preserving their original order.

### Filter scenes by keyword

Users can search for scenes using a case-insensitive keyword.

```python
list_scenes(filter="mumbai")

list_scenes(filter="newyork")

list_scenes(filter="3p5")

list_scenes(filter="28")
```

To retrieve the matching scenes without printing them:

```python
scenes = list_scenes(
    filter="3p5",
    verbose=False
)
```

The function supports:

| Parameter | Description | Default |
|---|---|---|
| unique | Remove duplicate scene names | True |
| verbose | Print matching scene names | True |
| filter | Keyword used to filter scene names | None |

**Note:** Filtering is based on scene-name substring matching. It does not classify scenes by their actual operating frequency.

---

## 2. Interactive Scene Selection

The `select_scene()` function provides an interactive interface for selecting a DeepMIMO scenario.

```python
from deepmimo_datagen import select_scene

scene_name = select_scene()
```

The selector allows users to:

1. View the available scene count.
2. Filter scenes using a keyword.
3. View matching scenes with numbered options.
4. Select a scene by entering its number.
5. Return to filtering using `b`.
6. Exit using `q`.

Example interaction:

```text
=======================================================
          DeepMIMO Scene Selector
=======================================================

Total available scenes: 196

Enter a keyword to filter scenes.
Press Enter to display all scenes.
Type 'q' to exit.

Filter: mumbai

Matching scenes: 1

   1. city_28_mumbai_3p5

Enter the scene number to select.
Enter 'b' to search again.

Select scene: 1

Selected scene: city_28_mumbai_3p5
```

The selected scene is returned as a Python string.

If the user exits without selecting a scene, the function returns `None`.

---

## 3. Quick Start: Channel Generation

Once a scene has been selected, it can be passed directly to the channel generator.

```python
from deepmimo_datagen import (
    select_scene,
    ChannelConfig,
    DeepMIMOGenerator,
    save_result
)

# Select a DeepMIMO scene
scene = select_scene()

if scene is not None:

    # Configure channel generation
    config = ChannelConfig(
        outputs=("csi", "cir"),
        bandwidth=10e6,
        num_subcarriers=512
    )

    # Initialize generator
    generator = DeepMIMOGenerator(
        scene_name=scene,
        config=config
    )

    # Generate channels
    result = generator.generate()

    # Save generated dataset
    save_result(
        result,
        output_dir=f"output/{scene}"
    )
```

If the selected scene is not available locally, DeepMIMO-DataGen automatically downloads it before loading.

---

## 4. Channel Configuration

Channel generation is controlled using `ChannelConfig`.

```python
from deepmimo_datagen import ChannelConfig

config = ChannelConfig(
    outputs=("csi",),
    bandwidth=10e6,
    num_subcarriers=512,
    num_paths=None,
    tx_antenna_shape=(1, 1),
    rx_antenna_shape=(1, 1),
    antenna_spacing=0.5,
    radiation_pattern="isotropic"
)
```

### Configuration parameters

| Parameter | Description | Default |
|---|---|---|
| outputs | Requested channel outputs | ("csi",) |
| bandwidth | OFDM bandwidth in Hz | 10 MHz |
| num_subcarriers | Number of subcarriers | 512 |
| num_paths | Maximum requested propagation paths; None uses scene maximum | None |
| tx_antenna_shape | Transmitter antenna array shape | (1, 1) |
| rx_antenna_shape | Receiver antenna array shape | (1, 1) |
| antenna_spacing | Antenna spacing in wavelengths | 0.5 |
| radiation_pattern | Antenna radiation pattern | isotropic |

Supported output selections:

```python
outputs=("csi",)          # CSI only
outputs=("cir",)          # CIR only
outputs=("csi", "cir")    # Both
```

The current implementation supports static channels with Doppler set to zero.

---

## 5. CSI Generation

CSI represents the frequency-domain channel response.

```python
from deepmimo_datagen import (
    ChannelConfig,
    DeepMIMOGenerator
)

config = ChannelConfig(
    outputs=("csi",),
    bandwidth=10e6,
    num_subcarriers=512
)

result = DeepMIMOGenerator(
    scene_name="asu_campus_3p5",
    config=config
).generate()

item = result.tx_rx_datasets[0]

print("CSI shape:", item.csi.shape)
print("CSI data type:", item.csi.dtype)
```

Example verified output:

```text
CSI shape: (131931, 1, 1, 512)
Data type: complex64
```

For this SISO configuration, the dimensions represent receiver, receiver antenna, transmitter antenna, and selected subcarrier axes.

---

## 6. CIR Generation

CIR generation returns complex path coefficients. Corresponding propagation delays are stored separately.

```python
config = ChannelConfig(
    outputs=("cir",)
)

result = DeepMIMOGenerator(
    scene_name="asu_campus_3p5",
    config=config
).generate()

item = result.tx_rx_datasets[0]

print("CIR shape:", item.cir.shape)
print("Path delays:", item.delays.shape)
print("Path counts:", item.num_paths.shape)
```

Example verified output:

```text
CIR shape: (131931, 1, 1, 10)
Path delays: (131931, 10)
Path counts: (131931,)
```

**Note:** The CIR output contains complex path coefficients, not a uniformly sampled time-domain impulse response. Path delays are provided separately.

---

## 7. Multi-TX Scene Support

DeepMIMO-DataGen supports scenes containing multiple transmitter-receiver combinations.

```python
config = ChannelConfig(
    outputs=("csi", "cir"),
    bandwidth=10e6,
    num_subcarriers=512
)

result = DeepMIMOGenerator(
    scene_name="city_0_newyork_28",
    config=config
).generate()

print("TX-RX combinations:", result.num_tx_rx_combinations)
print("Total receiver entries:", result.total_receivers)

for item in result.tx_rx_datasets:

    print("\nTX ID:", item.tx_id)
    print("TX position:", item.tx_position)
    print("CSI:", item.csi.shape)
    print("CIR:", item.cir.shape)
```

Each TX-RX combination is maintained independently, preserving transmitter position, receiver positions, path counts, delays, CSI, and CIR.

The total receiver count represents receiver entries across combinations, not necessarily unique physical receiver locations.

---

## 8. Generated Data Structure

The generator returns a `GenerationResult` object.

```python
result = generator.generate()
```

The result contains:

| Attribute | Description |
|---|---|
| scene_name | DeepMIMO scenario name |
| config | Channel-generation configuration |
| tx_rx_datasets | List of TX-RX channel datasets |
| num_tx_rx_combinations | Number of TX-RX combinations |
| total_receivers | Total receiver entries across combinations |

Each element in `tx_rx_datasets` is a `TXRXChannel` object containing:

- `tx_id`
- `tx_position`
- `rx_positions`
- `num_paths`
- `delays`
- `csi`
- `cir`

---

## 9. Saving Generated Data

Use `save_result()` to save generated datasets.

```python
from deepmimo_datagen import save_result

save_result(
    result,
    output_dir="output/my_scenario"
)
```

Each TX-RX combination is saved separately.

Example output structure:

```text
output/
└── city_0_newyork_28/
    ├── metadata.json
    ├── tx_000.npz
    ├── tx_001.npz
    └── tx_002.npz
```

### NPZ file contents

| Array | Description |
|---|---|
| tx_position | Transmitter position |
| rx_positions | Receiver positions |
| num_paths | Valid path count per receiver |
| delays | Propagation delays |
| csi | Frequency-domain channel coefficients, when requested |
| cir | Complex path coefficients, when requested |

### Metadata

The `metadata.json` file records:

- Scene name.
- Channel configuration.
- Number of TX-RX combinations.
- Total receiver entries.
- Transmitter positions.
- File names.
- Array shapes and data types.

Complex channel values and NaN padding in delay arrays are preserved during storage.

---

## 10. Tested DeepMIMO Scenarios

The initial implementation has been tested using:

| Scenario | Frequency | TX-RX combinations | Status |
|---|---:|---:|---|
| asu_campus_3p5 | 3.5 GHz | 1 | Verified |
| city_0_newyork_28 | 28 GHz | 3 | Verified |
| city_2_chicago_28 | 28 GHz | 3 | Verified |
| city_6_miami_28 | 28 GHz | 3 | Verified |

Both CSI and CIR generation have been verified, including independent CSI-only and CIR-only modes.

---

## 11. Project Structure

```text
DeepMIMO-DataGen/
│
├── deepmimo_datagen/
│   ├── __init__.py
│   ├── config.py
│   ├── generator.py
│   ├── scenes.py
│   └── storage.py
│
├── examples/
│
├── tests/
│
├── output/
│
├── pyproject.toml
├── README.md
└── LICENSE
```

---

## 12. Current Scope and Limitations

DeepMIMO-DataGen v0.1.0 focuses on static channel dataset generation.

Current scope:

- Static channel generation.
- Frequency-domain CSI.
- Complex path-domain CIR coefficients.
- Single-TX and multi-TX scenarios.
- Configurable OFDM parameters and antenna arrays.
- Online scene discovery and interactive selection.
- Automatic scene downloading.
- Compressed dataset storage.

The current implementation does not include:

- Mobility-aware or time-varying channel generation.
- User trajectory simulation.
- Time-dependent Doppler evolution.
- Automatic channel normalization.
- Modulation or waveform generation.

These functionalities may be considered in future versions.

---

## 13. Roadmap

- [x] DeepMIMO v4 integration.
- [x] Channel configuration module.
- [x] CSI generation.
- [x] CIR generation.
- [x] Single-TX support.
- [x] Multi-TX support.
- [x] Automatic scene downloading.
- [x] Online scene discovery.
- [x] Keyword-based scene filtering.
- [x] Interactive scene selection.
- [x] Compressed channel storage.
- [x] Metadata generation.
- [ ] Comprehensive automated test suite.
- [ ] Additional dataset export formats.
- [ ] PyPI distribution.
- [ ] Advanced time-varying channel generation.

---

## Acknowledgements

DeepMIMO-DataGen builds upon the DeepMIMO framework for ray-tracing-based wireless channel generation.

DeepMIMO project:

https://github.com/DeepMIMO/DeepMIMO

Please cite the original DeepMIMO publications when using the underlying DeepMIMO dataset and framework in academic research.

---

## License

MIT License.

---

**DeepMIMO-DataGen | Version 0.1.0**

*A simple interface for discovering scenes and generating wireless channel datasets.*
