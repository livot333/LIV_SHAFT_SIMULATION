import joblib
import numpy as np
import os

# --- NASTAVENÍ ---
# Název souboru s uloženým modelem (musí být stejný jako v trénovacím skriptu)
soubor_modelu = 'model_hridele_final.pkl'

print(f"--- NAČÍTÁNÍ AI MODELU: {soubor_modelu} ---")

# 1. Kontrola, zda soubor existuje
if not os.path.exists(soubor_modelu):
    print(f"CHYBA: Soubor '{soubor_modelu}' nebyl nalezen!")
    print("Ujisti se, že jsi spustil trénovací skript a že jsi ve správné složce.")
    exit()

# 2. Načtení modelu a pomocných nástrojů (scalerů)
try:
    balicek = joblib.load(soubor_modelu)
    model = balicek['model']
    scaler_x = balicek['scaler_x']
    scaler_y = balicek['scaler_y']
    presnost = balicek.get('presnost_r2', 'Neznámá')
    
    print(f"✅ Model úspěšně načten.")
    print(f"ℹ️  Přesnost tohoto modelu při tréninku byla R2 = {presnost:.4f}")
except Exception as e:
    print(f"CHYBA při otevírání modelu: {e}")
    exit()

# 3. Funkce pro výpočet
def vypocti_napeti(prumer_mm):
    # a) Příprava vstupu: Musíme udělat 2D pole [[hodnota]]
    vstup_array = np.array([[prumer_mm]])
    
    # b) Škálování vstupu (převedení na malá čísla, kterým AI rozumí)
    vstup_scaled = scaler_x.transform(vstup_array)
    
    # c) Samotná predikce AI
    vystup_scaled = model.predict(vstup_scaled)
    
    # d) Převod výstupu zpět na reálné jednotky (Pa)
    # .reshape(-1, 1) je nutný pro scaler_y
    vysledek_pa = scaler_y.inverse_transform(vystup_scaled.reshape(-1, 1))[0][0]
    
    return vysledek_pa

# --- HLAVNÍ SMYČKA PROGRAMU ---
print("\n" + "="*40)
print("KALKULAČKA NAPĚTÍ HŘÍDELE (AI PREDICITION)")
print("Zadej 'q' nebo 'exit' pro ukončení.")
print("="*40 + "\n")

while True:
    # Vstup od uživatele
    vstup = input("Zadej průměr hřídele d [mm]: ")
    
    # Ukončení programu
    if vstup.lower() in ['q', 'exit', 'konec']:
        print("Ukončuji...")
        break
    
    try:
        # Nahrazení čárky za tečku, kdyby to někdo napsal česky
        d = float(vstup.replace(',', '.'))
        
        # Ochrana před nesmysly (záporný průměr)
        if d <= 0:
            print("⚠️  Průměr musí být kladné číslo!")
            continue

        # VÝPOČET
        napeti_pa = vypocti_napeti(d)
        
        # PŘEVOD NA MPa (předpokládáme, že data byla v Pa)
        # Pokud ti trénink ukazoval už MPa, smaž dělení / 1e6
        napeti_mpa = napeti_pa / 1_000_000 
        
        # Výpis
        print(f"----------------------------------------")
        print(f"🎯 Pro d = {d} mm")
        print(f"   Napětí: {napeti_pa:,.0f} Pa")
        print(f"   Napětí: {napeti_mpa:.2f} MPa")
        print(f"----------------------------------------\n")
        
    except ValueError:
        print("❌ Chyba: Zadal jsi text místo čísla. Zkus to znovu.")