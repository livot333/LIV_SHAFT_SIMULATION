from Geometry_setup import SetupDiscovery
import Mechanical_setup
from Mechanical_setup import Setup_mechanical
from Data_processing import Data_setting
import time
from Ai_tuning import ModelSelectATuning

#-------------Adresy souboru---------------------------------------
geometry_file_path = r"D:\SKOLA\Vysoka skola\Inženýr\3.semestr\LIV\Projekt\LIV_SHAFT_SIMULATION\pasovina.dsco"
parameters_csv_file_path = r"D:\SKOLA\Vysoka skola\Inženýr\3.semestr\LIV\Projekt\LIV_SHAFT_SIMULATION\parametry.csv"
mechanical_file_path = r"D:\SKOLA\Vysoka skola\Inženýr\3.semestr\LIV\Projekt\LIV_SHAFT_SIMULATION\pasovina.mechdb"
ai_model_file = r"D:\SKOLA\Vysoka skola\Inženýr\3.semestr\LIV\Projekt\LIV_SHAFT_SIMULATION"

# ------------------ nacteni parametru a vytvoreni vystupnich slozek----------------------------
Input_data = Data_setting(geometry_file_path=geometry_file_path,geometry_parameters_file_path=parameters_csv_file_path)
parametry = Input_data.read_parameters() # vytvoření z csv souboru dictionary s názvy jednotlivých parametrů
results_directory_file_path = Input_data.create_results_directory() # vytvoreni slozky kam budou ukladany vysledky

# ----------- nastaveni geometrie a spusteni simulace -----------------------
for  idx, parametr in  enumerate(parametry["p0"]):

    geometry = SetupDiscovery(file_path_discovery=geometry_file_path) # načtení Discovery
    geometry.Discovery_setup(parameter_value_mm=parametr,number_of_parameter=0) # otevření Discovery a změna parametrů
    print((f"parametr {idx} nastaven"))

    Model = Setup_mechanical(geometry_file_path=geometry_file_path,mechanical_file_path=mechanical_file_path) # Načtení Mechanicalu
    Simulation_results = Model.run_mechanical_analysis() # Spuštění mechanical a provedení simulace
    time.sleep(20)
    Input_data.results_csv_file(results_folder=results_directory_file_path,results=Simulation_results,parametry={klic: parametry[klic][idx] for klic in parametry}) #Přidání výsledků z mechanical do .csv souboru

    print(f"dokoncen parametr{idx}")
    
time.sleep(50)

#----------------------- výběr nejvhodnějšího modelu pro naučení dat ====================
print("vytvareni Ai modelu")
# results_directory_file_path = r"C:\Users\livor\Downloads\simulation_results (1).csv"
ai_model = ModelSelectATuning(data_path=results_directory_file_path)
ai_model.Open_csv() # Načtení souboru s výsledky z Mechanical
kandidati, results_table = ai_model.model_select() # Výběr nejvhodnějšího modelu pro naučení výstupních dat

print(f"Zvolene typy modelu: {kandidati}")
print(results_table[['Model', 'R2', 'MAPE', 'TT (Sec)']].head(5))

vybrany_model = None

# ============== výběr jednoho z 5 nejvhodnějších modelů =================
while True:
    volba = input("\nVyber číslo modelu (1-5) pro finální trénink (q pro konec): ")
    
    if volba.lower() == 'q':
        exit()
        
    try:
        index = int(volba) - 1
        if 0 <= index < len(kandidati):
            vybrany_model = kandidati[index]
            nazev_modelu = results_table.iloc[index]['Model']
            print(f"\n✅ Vybral jsi: {nazev_modelu}")
            break
        else:
            print("⚠️  Zadej číslo 1 až 5.")
    except ValueError:
        print("⚠️  Neplatný vstup.")

#=================== tuning modelu ===================
ai_model.model_tuning(best_model=vybrany_model)
ai_model.model_save(ai_model_final_directory=ai_model_file)


#=============model predict volba zda chci aby mi model predpovedel napeti a jeho predpoved=========== 
decision = input("predikce pomoci modelu: y=yess/n=no: ")

while True:
    if decision == "n":
        print("fin")
    elif decision == "y":
        prumer = input("prumer otvoru [m]: ") 
        napeti = ai_model.model_prediction(vstup=prumer)
        print(f"   -> Pro d={prumer} m je napětí: {napeti} MPa)")