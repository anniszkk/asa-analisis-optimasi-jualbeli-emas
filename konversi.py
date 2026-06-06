import pandas as pd

# Konversi tabel hasil eksperimen
# df = pd.read_csv("experiment_results.csv")
# df.to_excel("experiment_results.xlsx", index=False)

# # Konversi tabel tuning
# dt = pd.read_csv("sa_tuning_results.csv")
# dt.to_excel("sa_tuning_results.xlsx", index=False)

df = pd.read_excel("sa_tuning_results.xlsx", sheet_name="Sheet1")
df.to_csv("sa_tuning_results.csv", index=False)

print("Konversi ke Excel selesai.")