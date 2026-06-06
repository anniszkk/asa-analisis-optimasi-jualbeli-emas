"""
visualisasi hasil eksperimen utama untuk berbagai nilai K (jumlah transaksi maksimal) dan ukuran data (n)
"""
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

C_BF = "#ff007f"  
C_DP = "#00f0ff"  
C_SA = "#b026ff"  

plt.rcParams.update({
    "font.family": "sans-serif",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.linestyle": "--",
    "grid.alpha": 0.5,
})

df = pd.read_csv("experiment_results.csv")
k_vals = sorted(df["k"].unique())
for k_val in k_vals:
    sub = df[df["k"] == k_val].sort_values("n")
    if sub.empty:
        continue
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(sub["n"], sub["Dynamic Programming_time_ms"], "o-", color=C_DP, lw=2.5, ms=8, label="Dynamic Programming")
    ax.plot(sub["n"], sub["Simulated Annealing_time_ms"], "s--", color=C_SA, lw=2.5, ms=8, label="Simulated Annealing")
    ax.plot(sub["n"], sub["Brute Force_time_ms"], "^-", color=C_BF, lw=2.5, ms=8, label="Brute Force")
    ax.set_yscale("log")
    ax.set_title(f"Kompleksitas Waktu Komputasi (Batas Transaksi K = {k_val})", fontsize=12, fontweight="bold")
    ax.set_xlabel("Ukuran Data (hari)", fontsize=10)
    ax.set_ylabel("Waktu Eksekusi (ms) dalam Skala Logaritmik", fontsize=10)
    ax.set_xticks(sub["n"].tolist())
    for _, row in sub.iterrows():
        ax.annotate(f"{row['Dynamic Programming_time_ms']:.2f} ms", 
                    (row["n"], row["Dynamic Programming_time_ms"]),
                    xytext=(0, -15), textcoords="offset points", ha="center", fontsize=8, color="#008899")
        ax.annotate(f"{row['Simulated Annealing_time_ms']:.1f} ms", 
                    (row["n"], row["Simulated Annealing_time_ms"]),
                    xytext=(0, 10), textcoords="offset points", ha="center", fontsize=8, color="#7a1aab")
        if row['Brute Force_time_ms'] > 3000000:
            teks = f"{row['Brute Force_time_ms']/3600000:.1f} jam"
        elif row['Brute Force_time_ms'] > 1000:
            teks = f"{row['Brute Force_time_ms']/1000:.1f} s"
        else:
            teks = f"{row['Brute Force_time_ms']:.0f} ms" 
        ax.annotate(teks, (row["n"], row["Brute Force_time_ms"]), 
                    xytext=(-15, 10) if row["n"] > 100 else (0, 15), 
                    textcoords="offset points", ha="right" if row["n"] > 100 else "center", 
                    fontsize=8, color="#cc0066", fontweight="bold")
    ax.legend(fontsize=9)
    plt.tight_layout()
    nama_file_waktu = f"grafik_waktu_K{k_val}.png"
    plt.savefig(nama_file_waktu, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"Berhasil membuat: {nama_file_waktu}")

    fig, ax = plt.subplots(figsize=(8, 5))
    n_vals_str = [f"N={val}" for val in sub["n"]]
    x = np.arange(len(n_vals_str))
    w = 0.25
    b1 = ax.bar(x - w, sub["Brute Force_profit"], w, label="Brute Force", color=C_BF, alpha=0.9)
    b2 = ax.bar(x,     sub["Dynamic Programming_profit"], w, label="Dynamic Programming", color=C_DP, alpha=0.9)
    b3 = ax.bar(x + w, sub["Simulated Annealing_profit"], w, label="Simulated Annealing", color=C_SA, alpha=0.9)
    for bars in [b1, b2, b3]:
        for bar in bars:
            h = bar.get_height()
            if h > 0:
                ax.annotate(f"${h:.0f}", xy=(bar.get_x() + bar.get_width()/2, h),
                            xytext=(0, 3), textcoords="offset points", ha="center", fontsize=8)  
    ax.set_title(f"Total Profit Maksimal (Batas Transaksi K = {k_val})", fontsize=12, fontweight="bold")
    ax.set_xlabel("Ukuran Data (hari)", fontsize=10)
    ax.set_ylabel("Total Profit (USD/oz)", fontsize=10)
    ax.set_xticks(x)
    ax.set_xticklabels(n_vals_str)
    ax.legend(fontsize=9, loc='upper left')
    plt.tight_layout()
    nama_file_profit = f"grafik_profit_K{k_val}.png"
    plt.savefig(nama_file_profit, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"Berhasil membuat: {nama_file_profit}")

print("\nSelesai!.")