"""
Optimasi Keputusan Jual-Beli Emas
Perbandingan: Brute Force vs Dynamic Programming vs Simulated Annealing
"""

import numpy as np
import pandas as pd
import time
import math
import random
import itertools


# LOAD DATA
def load_data(filepath: str, n: int = None) -> list[float]:
    """
    Load harga emas dari CSV.
    Melakukan sorting kronologis berdasarkan tanggal (jika ada).
    Kolom yang dibutuhkan: 'Date' dan ('Price' atau 'Close').
    N: ambil N hari pertama (None = semua data)
    """
    df = pd.read_csv(filepath)
    date_col = None
    for col in ['Date', 'date', 'Tanggal', 'tanggal']:
        if col in df.columns:
            date_col = col
            break       
    if date_col is not None:
        df[date_col] = pd.to_datetime(df[date_col])
        df = df.sort_values(date_col, ascending=True).reset_index(drop=True)

    price_col = None
    for col in ['Price', 'Close', 'price', 'close']:
        if col in df.columns:
            price_col = col
            break   
    if price_col is None:
        raise ValueError(f"Kolom harga tidak ditemukan. Kolom tersedia: {df.columns.tolist()}")
    prices = df[price_col].dropna().tolist()
    if n is not None:
        prices = prices[:n]
    return prices

# VALIDASI TRANSAKSI
def validate_transactions(transactions: list[tuple], n: int) -> bool:
    """
    Cek apakah daftar transaksi valid:
    - buy < sell (dalam hari yang sama tidak valid)
    - transaksi tidak overlap
    - indeks dalam range
    """
    if not transactions:
        return True
    sorted_t = sorted(transactions, key=lambda x: x[0])
    prev_sell = -1
    for buy, sell in sorted_t:
        if buy < 0 or sell >= n:
            return False
        if buy >= sell:
            return False
        if buy <= prev_sell:
            return False
        prev_sell = sell
    return True

def compute_profit(prices: list[float], transactions: list[tuple]) -> float:
    """
    Menghitung total profit dari daftar transaksi [(buy_idx, sell_idx), ...].
    Profit per transaksi = prices[sell] - prices[buy].
    """
    total = 0.0
    for buy, sell in transactions:
        total += prices[sell] - prices[buy]
    return total

# ALGORITMA 1: BRUTE FORCE
def brute_force(prices: list[float], k: int) -> dict:
    """
    Mencoba semua kombinasi k pasangan transaksi yang tidak overlap.
    Parameter:
        prices : list harga harian
        k      : jumlah transaksi maksimal (1, 2, atau 3)
    Return: dict berisi profit, transaksi, dan waktu eksekusi.
    """
    n = len(prices)
    start = time.perf_counter()
    best_profit = 0.0
    best_transactions = []
    all_pairs = [(b, s) for b in range(n) for s in range(b + 1, n)]
    for combo in itertools.combinations(all_pairs, k):
        sorted_combo = sorted(combo, key=lambda x: x[0])
        valid = True
        prev_sell = -1
        for buy, sell in sorted_combo:
            if buy <= prev_sell:
                valid = False
                break
            prev_sell = sell
        if valid:
            profit = compute_profit(prices, sorted_combo)
            if profit > best_profit:
                best_profit = profit
                best_transactions = sorted_combo
    elapsed = time.perf_counter() - start
    return {
        "algorithm": "Brute Force",
        "profit": round(best_profit, 2),
        "transactions": best_transactions,
        "time_ms": round(elapsed * 1000, 3),
    }

# ALGORITMA 2: DYNAMIC PROGRAMMING
def dynamic_programming(prices: list[float], k: int) -> dict:
    """
    State:
        dp[i][j] = profit maksimal menggunakan sampai dengan i transaksi
                   dengan mempertimbangkan harga hingga hari ke-j.
    Rekurens:
        dp[i][j] = max(dp[i][j-1],
                       max over m<j of (prices[j] - prices[m] + dp[i-1][m]))
                       prices[j] adalah harga jual di hari j, prices[m] adalah harga beli di hari m,
                       dp[i-1][m] adalah profit maksimal dengan i-1 transaksi sampai hari m, 
                       jadi (prices[j] - prices[m] + dp[i-1][m]) adalah profit jika kita melakukan transaksi ke-i dengan membeli di hari m dan menjual di hari j, 
                       ditambah profit maksimal dari i-1 transaksi sebelumnya sampai hari m.
        Dioptimasi dengan menyimpan max_so_far = max(dp[i-1][m] - prices[m]) (diperbaiki oleh bantuan AI)
    Parameter:
        prices : list harga harian
        k      : jumlah transaksi maksimal
    """
    n = len(prices)
    start = time.perf_counter()
    if k == 0 or n < 2:
        return {"algorithm": "Dynamic Programming", "profit": 0.0,
                "transactions": [], "time_ms": 0.0}
    if k >= n // 2:
        profit = sum(max(prices[i+1] - prices[i], 0) for i in range(n-1))
        elapsed = time.perf_counter() - start
        return {"algorithm": "Dynamic Programming", "profit": round(profit, 2),
                "transactions": [], "time_ms": round(elapsed * 1000, 3)}
    dp = [[0.0] * n for _ in range(k + 1)]
    for i in range(1, k + 1):
        #max_so_far = saldo di dompetku skrng, awalnya 0, lalu ngutang buat beli emas jadi minus
        max_so_far = -prices[0]   # max(dp[i-1][m] - prices[m]) untuk m < j
        for j in range(1, n):
            dp[i][j] = max(dp[i][j-1], prices[j] + max_so_far)
            #terus yg ini brrt pilih antara max_so_far di hari ini mau kupertahanin dari hari kmrn 
            # (ttp ngutang) atau dari (profit transaksi sblmnya di hari yg sama - harga hari ini, artinya 
            # aku beli emas pakai profit yg udh aku dapatkan sblmnya, bukan ngambil dari saldo dompetku)
            max_so_far = max(max_so_far, dp[i-1][j] - prices[j])
    best_profit = dp[k][n-1]
    transactions = []
    remaining_k = k
    j = n - 1
    while remaining_k > 0 and j > 0:
        if dp[remaining_k][j] == dp[remaining_k][j-1]:
            j -= 1
            continue
        best_buy = j - 1
        for m in range(j - 1, -1, -1):
            #beli emas pakai sesuai hari itu pakai profit yg udh terkumpul sejauh hari itu di transaksi ssebelumnya
            buy_val = dp[remaining_k-1][m] - prices[m]
            best_val = dp[remaining_k-1][best_buy] - prices[best_buy]
            if buy_val > best_val:
                best_buy = m
        if prices[j] - prices[best_buy] > 0:
            transactions.append((best_buy, j))
        j = best_buy
        remaining_k -= 1
    transactions = sorted(transactions, key=lambda x: x[0])
    elapsed = time.perf_counter() - start
    return {
        "algorithm": "Dynamic Programming",
        "profit": round(best_profit, 2),
        "transactions": transactions,
        "time_ms": round(elapsed * 1000, 3),
    }

# ALGORITMA 3: SIMULATED ANNEALING
def simulated_annealing(
    prices: list[float],
    k: int,
    T_start: float = 1000.0,
    T_end: float = 0.1,
    cooling_rate: float = 0.995,
    max_iter: int = 10000,
    seed: int = 42,
) -> dict:
    """
    Simulated Annealing untuk optimasi transaksi emas (dominan dibantu AI)
    Representasi solusi:
        List k pasangan [(buy1, sell1), ..., (buyK, sellK)]
        yang sudah diurutkan dan tidak overlap.
    Neighborhood (pergerakan):
        - Geser satu buy atau sell ±1 hari (atau acak dalam ±5 hari)
        - Bila menghasilkan overlap, skip / perbaiki
    Penerimaan solusi buruk:
        P(terima) = exp(-ΔE / T) di mana ΔE = profit_lama - profit_baru
    Parameter yang bisa di-tuning:
        T_start     : temperatur awal (lebih tinggi = lebih banyak eksplorasi awal)
        T_end       : temperatur akhir (titik berhenti)
        cooling_rate: laju pendinginan per iterasi (0.99-0.9995 umum dipakai)
        max_iter    : batas iterasi maksimum
        seed        : random seed untuk reproducibility
    """
    n = len(prices)
    random.seed(seed)
    np.random.seed(seed)
    start_time = time.perf_counter()
    def init_solution():
        segment_len = n // (k + 1)
        sol = []
        for i in range(k):
            buy = segment_len * (i + 1) - 2
            sell = segment_len * (i + 1)
            buy = max(0, min(buy, n - 2))
            sell = max(buy + 1, min(sell, n - 1))
            sol.append((buy, sell))
        return sol
    
    def profit_of(sol):
        return compute_profit(prices, sol)

    def is_valid(sol):
        return validate_transactions(sol, n)

    def get_neighbor(sol):
        new_sol = [list(t) for t in sol]
        tx_idx = random.randint(0, k - 1)          
        side = random.randint(0, 1)                 # 0=buy, 1=sell
        delta = random.choice([-3, -2, -1, 1, 2, 3])
        new_sol[tx_idx][side] += delta
        new_sol[tx_idx][0] = max(0, min(new_sol[tx_idx][0], n - 2))
        new_sol[tx_idx][1] = max(0, min(new_sol[tx_idx][1], n - 1))
        if new_sol[tx_idx][0] >= new_sol[tx_idx][1]:
            new_sol[tx_idx][1] = new_sol[tx_idx][0] + 1
            if new_sol[tx_idx][1] >= n:
                new_sol[tx_idx][0] = n - 2
                new_sol[tx_idx][1] = n - 1
        result = [tuple(t) for t in new_sol]
        if is_valid(result):
            return result
        return sol   

    current_sol = init_solution()
    current_profit = profit_of(current_sol)
    best_sol = current_sol[:]
    best_profit = current_profit
    T = T_start
    history = []   
    accepted = 0
    total = 0
    while T > T_end:
        for _ in range(100):   
            new_sol = get_neighbor(current_sol)
            new_profit = profit_of(new_sol)
            delta = new_profit - current_profit
            total += 1
            if delta > 0:
                current_sol = new_sol
                current_profit = new_profit
                accepted += 1
                if current_profit > best_profit:
                    best_profit = current_profit
                    best_sol = current_sol[:]
            else:
                prob = math.exp(delta / T)
                if random.random() < prob:
                    current_sol = new_sol
                    current_profit = new_profit
                    accepted += 1
        history.append((T, best_profit))
        T *= cooling_rate
        if total >= max_iter:
            break
    elapsed = time.perf_counter() - start_time
    acceptance_rate = round(accepted / total * 100, 2) if total > 0 else 0
    return {
        "algorithm": "Simulated Annealing",
        "profit": round(best_profit, 2),
        "transactions": sorted(best_sol, key=lambda x: x[0]),
        "time_ms": round(elapsed * 1000, 3),
        "sa_params": {
            "T_start": T_start,
            "T_end": T_end,
            "cooling_rate": cooling_rate,
            "max_iter": max_iter,
            "acceptance_rate_pct": acceptance_rate,
            "iterations_done": total,
        },
        "convergence_history": history,
    }

# TUNING PARAMETER SA
def tune_sa_parameters(prices: list[float], k: int) -> pd.DataFrame:
    """
    Grid search untuk menemukan kombinasi parameter SA terbaik.
    Membandingkan hasil SA terhadap DP (solusi optimal).
    Parameter yang di-tune:
        T_start      : [100, 500, 1000, 5000]
        cooling_rate : [0.990, 0.995, 0.999]
        max_iter     : [5000, 10000, 20000]
    """
    dp_result = dynamic_programming(prices, k)
    dp_profit = dp_result['profit']
    print(f"\nDP Optimal Profit (baseline): ${dp_profit:.2f}")
    print("Tuning SA parameters...\n")
    param_grid = {
        "T_start":      [100, 500, 1000, 5000],
        "cooling_rate": [0.990, 0.995, 0.999],
        "max_iter":     [5000, 10000, 20000],
    }
    rows = []
    for T_start in param_grid["T_start"]:
        for cr in param_grid["cooling_rate"]:
            for mi in param_grid["max_iter"]:
                res = simulated_annealing(
                    prices, k,
                    T_start=T_start,
                    cooling_rate=cr,
                    max_iter=mi,
                    seed=42,
                )
                gap_pct = abs(dp_profit - res['profit']) / dp_profit * 100 if dp_profit > 0 else 0
                rows.append({
                    "T_start": T_start,
                    "cooling_rate": cr,
                    "max_iter": mi,
                    "SA_profit": res['profit'],
                    "gap_vs_DP_pct": round(gap_pct, 3),
                    "time_ms": res['time_ms'],
                    "acceptance_rate": res['sa_params']['acceptance_rate_pct'],
                })
    df = pd.DataFrame(rows).sort_values("gap_vs_DP_pct")
    print(df.to_string(index=False))
    return df

# EKSPERIMEN: PERBANDINGAN SEMUA ALGORITMA
def run_experiment(
    prices: list[float],
    k: int,
    label: str = "",
    run_bf: bool = True,
    **sa_params 
) -> dict:
    """
    Parameter:
        prices    : data harga emas
        k         : jumlah transaksi
        label     : label skenario (untuk laporan)
        run_bf    : False untuk skip Brute Force jika N terlalu besar
        sa_params : Parameter optimal SA hasil dari proses tuning
    """
    print(f"Skenario: {label} | n={len(prices)} hari | k={k} transaksi")
    results = {}
    if run_bf:
        bf = brute_force(prices, k)
        results["Brute Force"] = bf
        print(f"[BF]  Profit: ${bf['profit']:.2f} | Waktu: {bf['time_ms']} ms")
        print(f"      Transaksi: {bf['transactions']}")
    dp = dynamic_programming(prices, k)
    results["Dynamic Programming"] = dp
    print(f"[DP]  Profit: ${dp['profit']:.2f} | Waktu: {dp['time_ms']} ms")
    print(f"      Transaksi: {dp['transactions']}")
    sa = simulated_annealing(prices, k, **sa_params)
    results["Simulated Annealing"] = sa
    print(f"[SA]  Profit: ${sa['profit']:.2f} | Waktu: {sa['time_ms']} ms")
    print(f"      Transaksi: {sa['transactions']}")
    print(f"      SA Params: {sa['sa_params']}")
    if dp['profit'] > 0:
        gap = abs(dp['profit'] - sa['profit'])
        gap_pct = gap / dp['profit'] * 100
        print(f"\n  Gap SA vs DP: ${gap:.2f} ({gap_pct:.2f}%)")
    return results

# MAIN
if __name__ == "__main__":
    DATA_FILE = "xauusd_d.csv"
    all_prices = load_data(DATA_FILE)
    print(f"Total data: {len(all_prices)} hari")
    print(f"Harga min: ${min(all_prices):.2f}, max: ${max(all_prices):.2f}")

    # FASE 1: TUNING PARAMETER SA dengan N=200, K=2
    print("FASE 1: TUNING PARAMETER SIMULATED ANNEALING")
    tuning_df = tune_sa_parameters(all_prices[:200], k=2)
    tuning_df.to_csv("sa_tuning_results.csv", index=False)
    print("\nHasil tuning disimpan ke sa_tuning_results.csv")
    print(f"\nParameter SA terbaik:")
    best = tuning_df.iloc[0]
    print(f"  T_start={best.T_start}, cooling_rate={best.cooling_rate}, max_iter={int(best.max_iter)}")
    print(f"  SA Profit: ${best.SA_profit:.2f} | Gap vs DP: {best.gap_vs_DP_pct:.3f}%")
    optimal_sa_params = {
        "T_start": best.T_start,
        "cooling_rate": best.cooling_rate,
        "max_iter": int(best.max_iter)
    }

    # FASE 2: SKENARIO EKSPERIMEN UTAMA
    print("FASE 2: MENJALANKAN EKSPERIMEN UTAMA DENGAN PARAMETER TERBAIK")
    # n = ukuran data, k = jumlah transaksi
    scenarios = [
        {"n": 50,  "k": 1, "run_bf": True},
        {"n": 50,  "k": 2, "run_bf": True},
        {"n": 50,  "k": 3, "run_bf": True},
        {"n": 100, "k": 1, "run_bf": True},
        {"n": 100, "k": 2, "run_bf": True},
        {"n": 100, "k": 3, "run_bf": True},  # BF terlalu lambat
        {"n": 200, "k": 2, "run_bf": True},
        {"n": 321, "k": 2, "run_bf": True},
    ]
    all_results = []
    for s in scenarios:
        prices = all_prices[:s["n"]]
        label = f"n={s['n']}, k={s['k']}"
        res = run_experiment(prices, s["k"], label=label, run_bf=s["run_bf"], **optimal_sa_params)
        row = {"n": s["n"], "k": s["k"]}
        for algo, r in res.items():
            row[f"{algo}_profit"] = r["profit"]
            row[f"{algo}_time_ms"] = r["time_ms"]
        all_results.append(row)

    print("RINGKASAN HASIL EKSPERIMEN UTAMA")
    summary_df = pd.DataFrame(all_results)
    print(summary_df.to_string(index=False))
    summary_df.to_csv("experiment_results.csv", index=False)
    print("\nHasil eksperimen disimpan ke experiment_results.csv")