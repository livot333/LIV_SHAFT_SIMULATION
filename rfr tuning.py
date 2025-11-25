import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import joblib  # <--- NOVÁ KNIHOVNA PRO UKLÁDÁNÍ
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import RBF, WhiteKernel, ConstantKernel
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import r2_score

# --- 1. NAČTENÍ A ČIŠTĚNÍ DAT ---
path = r"D:\SKOLA\Vysoka skola\Inženýr\3.semestr\LIV\Projekt\simulation_results.csv"

try:
    data = pd.read_csv(path, sep=';')
    if data.shape[1] < 2: data = pd.read_csv(path, sep=',')
except: exit()

data = data.iloc[:, [0, 1]]
data.columns = ['prumer', 'napeti']

def clean_currency(x):
    if isinstance(x, str): return float(x.replace(',', '.').replace(' ', ''))
    return x

data['prumer'] = data['prumer'].apply(clean_currency)
data['napeti'] = data['napeti'].apply(clean_currency)

# --- TRIK: PRŮMĚROVÁNÍ (Vyčistí "rozsypaný čaj") ---
data = data.groupby('prumer', as_index=False)['napeti'].mean()

# Seřazení
data = data.sort_values(by='prumer')

X = data['prumer'].values.reshape(-1, 1)
y = data['napeti'].values.reshape(-1, 1)

# --- 2. ŠKÁLOVÁNÍ ---
scaler_x = StandardScaler()
scaler_y = StandardScaler()

X_scaled = scaler_x.fit_transform(X)
y_scaled = scaler_y.fit_transform(y)

# --- 3. GAUSSOVSKÝ PROCES (AI) ---
# Kernel: Kombinace RBF (hladkost) a WhiteKernel (tolerance šumu)
kernel = ConstantKernel(1.0) * RBF(length_scale=1.0) + WhiteKernel(noise_level=0.1)

model = GaussianProcessRegressor(kernel=kernel, n_restarts_optimizer=10, normalize_y=False)
model.fit(X_scaled, y_scaled)

# --- 4. VÝSLEDEK ---
y_pred_scaled = model.predict(X_scaled)
y_pred = scaler_y.inverse_transform(y_pred_scaled.reshape(-1, 1))

r2 = r2_score(y, y_pred)
print(f"-----------------------------------")
print(f"PŘESNOST MODELU (R2): {r2:.5f}")
print(f"-----------------------------------")

# --- 5. PREDIKCE PRO TVŮJ PRŮMĚR ---
novy_prumer = 25.5
vstup_scaled = scaler_x.transform([[novy_prumer]])
vystup_scaled = model.predict(vstup_scaled)
vysledek = scaler_y.inverse_transform(vystup_scaled.reshape(-1, 1))[0][0]

print(f"Pro průměr {novy_prumer} mm je napětí: {vysledek:.2f}")

# --- 6. UKLÁDÁNÍ MODELU (NOVÁ ČÁST) ---
nazev_souboru = 'model_hridele_final.pkl'
print(f"\nUkládám model do souboru '{nazev_souboru}'...")

# Zabalíme model i scalery do jednoho balíčku
balicek = {
    'model': model,
    'scaler_x': scaler_x,
    'scaler_y': scaler_y,
    'presnost_r2': r2
}

joblib.dump(balicek, nazev_souboru)
print("✅ ULOŽENO. Nyní můžeš tento soubor načíst v jiné aplikaci.")

# --- 7. GRAF ---
plt.figure(figsize=(10, 6))

x_range = np.linspace(X.min(), X.max(), 200).reshape(-1, 1)
x_range_scaled = scaler_x.transform(x_range)
y_range_scaled = model.predict(x_range_scaled)
y_range = scaler_y.inverse_transform(y_range_scaled.reshape(-1, 1))

plt.scatter(X, y, color='red', label='Průměrovaná data', s=20)
plt.plot(x_range, y_range, color='blue', linewidth=2, label='AI Model (GPR)')

plt.title(f'GPR Model po vyčištění dat (R2={r2:.3f})')
plt.xlabel('Průměr hřídele')
plt.ylabel('Napětí')
plt.legend()
plt.grid(True)
plt.show()