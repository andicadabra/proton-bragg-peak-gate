import itk
import numpy as np
import matplotlib.pyplot as plt
import opengate as gate

m = gate.g4_units.m
cm = gate.g4_units.cm
mm = gate.g4_units.mm
MeV = gate.g4_units.MeV


def distal_r80(depth, dose):
    i_max = np.argmax(dose)
    level = 0.8 * dose[i_max]
    for i in range(i_max, len(dose) - 1):
        if dose[i] >= level > dose[i + 1]:
            frac = (dose[i] - level) / (dose[i] - dose[i + 1])
            return depth[i] + frac * (depth[i + 1] - depth[i])
    return np.nan


def run_simulation(energy_mev, n_primaries=50000):
    sim = gate.Simulation()
    sim.output_dir = "output"
    sim.random_seed = 12345

    sim.world.size = [1 * m, 1 * m, 1 * m]
    sim.world.material = "G4_AIR"

    phantom = sim.add_volume("Box", "phantom")
    phantom.size = [10 * cm, 10 * cm, 40 * cm]
    phantom.translation = [0, 0, 20 * cm]
    phantom.material = "G4_WATER"

    sim.physics_manager.physics_list_name = "QGSP_BIC_EMZ"

    source = sim.add_source("GenericSource", "beam")
    source.particle = "proton"
    source.energy.mono = energy_mev * MeV
    source.position.type = "point"
    source.position.translation = [0, 0, -1 * cm]
    source.direction.type = "momentum"
    source.direction.momentum = [0, 0, 1]
    source.number_of_primaries = n_primaries

    dose = sim.add_actor("DoseActor", "dose")
    dose.attached_to = "phantom"
    dose.size = [1, 1, 400]
    dose.spacing = [10 * cm, 10 * cm, 1 * mm]
    dose.dose.active = True
    dose.output_filename = f"dose_{energy_mev}MeV.mhd"

    sim.run(start_new_process=True)

    image = itk.imread(str(dose.dose.get_output_path()))
    d = itk.array_from_image(image).flatten()
    depth = (np.arange(len(d)) + 0.5) * 1.0
    return depth, d

if __name__ == "__main__":
    energies = [100, 120, 150, 180, 200]
    nist_mm = {100: 77.18, 120: 106.6, 150: 157.70, 180: 216.5, 200: 259.6}

    print(f"{'E [MeV]':>8} {'R80 [mm]':>10} {'NIST [mm]':>10} {'Abw. [%]':>9}")
    for E in energies:
        depth, d = run_simulation(E)
        r80 = distal_r80(depth, d)
        ref = nist_mm.get(E, np.nan)
        dev = 100 * (r80 - ref) / ref
        print(f"{E:>8} {r80:>10.1f} {ref:>10.2f} {dev:>9.2f}")
        plt.plot(depth, 100 * d / d.max(), label=f"{E} MeV")

    plt.xlabel("Tiefe in Wasser [mm]")
    plt.ylabel("Relative Dosis [%]")
    plt.xlim(0, 300)
    plt.legend()
    plt.grid(alpha=0.3)
    plt.savefig("output/bragg_peaks.png", dpi=150)