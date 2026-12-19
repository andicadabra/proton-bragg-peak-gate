import opengate as gate
import itk
import numpy as np
import matplotlib.pyplot as plt

#R80 ist die Tiefe hinter dem Peak, bei der die Dosis auf 80 % des Maximums gefallen ist.
# In der Protonentherapie ist das die Standarddefinition der Reichweite,
# und sie stimmt gut mit der CSDA-Reichweite von NIST überein

def distal_r80(depth, dose):
    i_max = np.argmax(dose)
    level = 0.8 * dose[i_max]
    for i in range(i_max, len(dose) - 1):
        if dose[i] >= level > dose[i + 1]:
            frac = (dose[i] - level) / (dose[i] - dose[i + 1])
            return depth[i] + frac * (depth[i + 1] - depth[i])
    return np.nan

# --- 1. Simulation anlegen ---
sim = gate.Simulation()

# --- speichert alle ergebnisdaten in einem output ornder ---
sim.output_dir = "output"

# --- 2. Einheiten ---
m = gate.g4_units.m
cm = gate.g4_units.cm
mm = gate.g4_units.mm
MeV = gate.g4_units.MeV

# --- 3. Welt: 1 m Würfel aus Luft ---
world = sim.world
world.size = [1 * m, 1 * m, 1 * m]
world.material = "G4_AIR"

# --- 4. Wasserphantom: von z = 0 bis z = 40 cm ---
phantom = sim.add_volume("Box", "phantom")
phantom.size = [10 * cm, 10 * cm, 40 * cm]
phantom.translation = [0, 0, 20 * cm]
phantom.material = "G4_WATER"

# --- 5. Physik ---
sim.physics_manager.physics_list_name = "QGSP_BIC_EMZ"

# --- 6. Protonenstrahl ---
source = sim.add_source("GenericSource", "beam")
source.particle = "proton"
source.energy.mono = 150 * MeV
source.position.type = "point"
source.position.translation = [0, 0, -1 * cm]
source.direction.type = "momentum"
source.direction.momentum = [0, 0, 1]
source.number_of_primaries = 50000

# --- 7. Statistik ---
stats = sim.add_actor("SimulationStatisticsActor", "stats")

# --- Dose actor ---
dose = sim.add_actor("DoseActor", "dose")
dose.attached_to = "phantom" #legt ein Gitter aus Voxeln über das Phantom, das standardmäßig im Phantom zentriert ist.
dose.size = [1, 1, 400] #1 Voxel in x, 1 in y und 400 in z
dose.spacing = [10 * cm, 10 * cm, 1 * mm] #ist die Größe eines Voxels: 10 × 10 cm lateral und 1 mm in der Tiefe.
# Insgesamt deckt das Gitter also genau das Phantom ab, 400 × 1 mm = 40 cm.
dose.dose.active = True #aktiviert die Dosis in Gy, also deponierte Energie pro Masse.
# Ohne diese Zeile speichert GATE nur die deponierte Energie (edep) in MeV.
dose.output_filename = "dose.mhd"

# --- 8. Starten ---
sim.run()
print(stats)

# --- 10. Tiefendosis auslesen ---
image = dose.dose.image #ist das Dosisbild als ITK-Bild, ein Format aus der medizinischen Bildverarbeitung.
d = itk.array_from_image(image).flatten() # macht aus dem image ein numpyarray und flatten eine liste mit 400 Werten
depth = (np.arange(len(d)) + 0.5) * 1.0   # Voxelmitte in mm

peak = depth[np.argmax(d)]
print(f"Bragg-Peak bei {peak:.1f} mm")

r80 = distal_r80(depth, d)
print(f"R80 = {r80:.1f} mm")

# --- 11. Plot ---
plt.plot(depth, 100 * d / d.max())
plt.xlabel("Tiefe in Wasser [mm]")
plt.ylabel("Relative Dosis [%]")
plt.title("150 MeV Protonen in Wasser")
plt.grid(alpha=0.3)

plt.axvline(r80, ls="--", c="gray", label=f"R80 = {r80:.1f} mm")
plt.xlim(0, 200)
plt.legend()

plt.show()