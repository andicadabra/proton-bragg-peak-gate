import itk
import numpy as np
import matplotlib.pyplot as plt

from energy_scan import distal_r80

energies = np.array([100, 120, 150, 180, 200])
nist_mm = np.array([77.18, 106.60, 157.70, 216.50, 259.60])

r80_sim = []
for E in energies:
    image = itk.imread(f"output/dose_{E}MeV_dose.mhd")
    d = itk.array_from_image(image).flatten()
    depth = (np.arange(len(d)) + 0.5) * 1.0
    r80_sim.append(distal_r80(depth, d))

r80_sim = np.array(r80_sim)
dev = 100 * (r80_sim - nist_mm) / nist_mm

np.savetxt(
    "output/validation.csv",
    np.column_stack([energies, r80_sim, nist_mm, dev]),
    delimiter=",",
    header="energy_MeV,r80_sim_mm,nist_csda_mm,deviation_percent",
    comments="",
    fmt="%.2f",
)

fig, (ax1, ax2) = plt.subplots(
    2, 1, figsize=(7, 6), sharex=True,
    gridspec_kw={"height_ratios": [3, 1]},
)

# Oberes Panel: Reichweite
ax1.plot(energies, nist_mm, "k-", label="NIST PSTAR (CSDA)")
ax1.plot(energies, r80_sim, "o", color="C0", label="GATE 10 (R80)")
ax1.set_ylabel("Reichweite in Wasser [mm]")
ax1.legend()
ax1.grid(alpha=0.3)
ax1.set_title("Validierung: Protonenreichweite in Wasser")

# Unteres Panel: Abweichung
ax2.axhspan(-1, 1, color="green", alpha=0.1, label="±1 %")
ax2.axhline(0, color="k", lw=0.8)
ax2.plot(energies, dev, "o", color="C0")
ax2.set_xlabel("Protonenenergie [MeV]")
ax2.set_ylabel("Abw. [%]")
ax2.set_ylim(-1.5, 1.5)
ax2.legend(loc="lower right")
ax2.grid(alpha=0.3)

fig.tight_layout()
fig.savefig("output/validation.png", dpi=150)
print("Gespeichert: output/validation.png")