"""
Visualisasi data tuning
"""
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

plt.rcParams.update({
    "font.family": "sans-serif",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.linestyle": "--",
    "grid.alpha": 0.5,
})

dt = pd.read_csv("sa_tuning_results.csv")
fig, ax = plt.subplots(figsize=(9, 5))
scatter = ax.scatter(dt["acceptance_rate"], dt["gap_vs_DP_pct"], 
                     s=dt["max_iter"]/50,  
                     c=dt["T_start"],      
                     cmap="cool", alpha=0.8, edgecolors="white", linewidth=1)
best_idx = dt["gap_vs_DP_pct"].idxmin()
best_row = dt.loc[best_idx]
ax.scatter(best_row["acceptance_rate"], best_row["gap_vs_DP_pct"], 
           s=best_row["max_iter"]/50 + 150, facecolors='none', edgecolors="#ff007f", lw=2.5, label="Parameter Optimal (Gap 0%)")
ax.annotate(f"Optimal (Gap {best_row['gap_vs_DP_pct']}%)",
            (best_row["acceptance_rate"], best_row["gap_vs_DP_pct"]),
            xytext=(15, 15), textcoords="offset points", fontsize=9, color="#333333", fontweight="bold",
            arrowprops=dict(arrowstyle="->", color="#333333", lw=1.5))
ax.set_title("Hubungan Acceptance Rate SA terhadap Akurasi", fontsize=12, fontweight="bold")
ax.set_xlabel("Acceptance Rate (%)", fontsize=10)
ax.set_ylabel("Gap terhadap DP (%)", fontsize=10)
cbar = plt.colorbar(scatter, ax=ax)
cbar.set_label("Suhu Awal (T₀)", rotation=270, labelpad=15)
ax.legend(loc="upper right")
plt.tight_layout()
plt.savefig("grafik_tuning.png", dpi=150, bbox_inches="tight")
plt.close()
print("Berhasil membuat: grafik_tuning.png")