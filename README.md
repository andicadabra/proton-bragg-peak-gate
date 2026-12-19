# Proton Bragg Peak in Water – Monte Carlo Simulation with GATE 10

Monte Carlo simulation of mono-energetic proton beams (100–200 MeV) in a water phantom using
[GATE 10](https://opengate-python.readthedocs.io/) (Python interface to Geant4).
The simulated depth–dose curves show the characteristic Bragg peak; the beam range is
validated against the NIST PSTAR CSDA ranges.

![Depth-dose curves](output/bragg_peaks.png)

## Setup

| Parameter | Value |
|---|---|
| World | 1 m³ air (`G4_AIR`) |
| Phantom | 10 × 10 × 40 cm³ water (`G4_WATER`), front face at z = 0 |
| Beam | point source, mono-energetic protons along +z, 50 000 primaries |
| Energies | 100, 120, 150, 180, 200 MeV |
| Physics list | `QGSP_BIC_EMZ` |
| Scoring | `DoseActor`, 1 × 1 × 400 voxels (1 mm depth resolution) |

The beam range is taken as the distal **R80** (depth behind the peak where the dose has dropped to
80 % of its maximum), the standard range definition in proton therapy, which corresponds closely to
the CSDA range.

## Validation against NIST PSTAR

![Validation](output/validation.png)

| E [MeV] | R80 simulated [mm] | NIST CSDA [mm] | Deviation [%] |
|---:|---:|---:|---:|
| 100 | 77.46 | 77.18 | 0.37 |
| 120 | 106.99 | 106.60 | 0.37 |
| 150 | 158.38 | 157.70 | 0.43 |
| 180 | 217.31 | 216.50 | 0.38 |
| 200 | 260.39 | 259.60 | 0.30 |

All simulated ranges agree with the NIST reference within 0.5 %.

## Files

| File | Purpose |
|---|---|
| `my_sim.py` | Single simulation at 150 MeV: depth–dose curve, Bragg peak position and R80 |
| `energy_scan.py` | Runs the simulation for all five energies and plots the depth–dose curves |
| `validation_plot.py` | Reads the dose files, computes R80, compares with NIST and writes `validation.csv` / `validation.png` |
| `output/` | Simulated dose distributions (`.mhd`/`.raw`), plots and validation table |

## Running

```bash
python -m venv opengate_env
source opengate_env/bin/activate
pip install -r requirements.txt

python my_sim.py          # single 150 MeV run
python energy_scan.py     # energy scan 100–200 MeV
python validation_plot.py # comparison with NIST
```

On the first run GATE downloads the Geant4 data sets, which takes a few minutes.

## Author

Andreas Rössler – MSc Physics student, University of Vienna · Postgraduate Course in Medical Physics, Medical University of Vienna
