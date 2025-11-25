from pycaret.regression import *
import pandas as pd
import os

# # --- 1. NAČTENÍ DAT ---
# path = "D:/SKOLA/Vysoka skola/Inženýr/3.semestr/LIV/Projekt/simulation_results.csv"

class ModelSelectATuning():
    def __init__(self,data_path):
        self.data_path = data_path

    def Open_csv(self):
        # Načtení s autodetekcí
        try:
            data = pd.read_csv(self.data_path, sep=None, engine='python')
        except Exception as e:
            print(f"❌ Chyba čtení: {e}")
            exit()

        # Výběr sloupců (předpoklad: 0=prumer, 1=napeti)
        data_subset = data.iloc[:, [0, 1]].copy()
        data_subset.columns = ['prumer', 'napeti']

        # --- 2. OPRAVA DATOVÝCH TYPŮ (Klíčová část!) ---

        def clean_currency(x):
            if isinstance(x, str):
                return float(x.replace(',', '.').replace(' ', ''))
            return x

        # Aplikujeme opravu na oba sloupce
        try:
            data_subset['prumer'] = data_subset['prumer'].apply(clean_currency)
            data_subset['napeti'] = data_subset['napeti'].apply(clean_currency)
            
            # Ujistíme se, že jsou to opravdu čísla (float)
            data_subset['prumer'] = data_subset['prumer'].astype(float)
            data_subset['napeti'] = data_subset['napeti'].astype(float)
        except Exception as e:
            print(f"❌ Chyba při převodu čísel: {e}")
            print("Zkontroluj, zda v datech nejsou písmena nebo divné znaky.")
            exit()

        print("-" * 30)
        print("Data po opravě (musí být float64):")
        print(data_subset.dtypes)
        print(data_subset.head(3))
        print("-" * 30)

        self.data_subset = data_subset
    # --- 3. PYCARET EXPERIMENT ---

    # Nastavení experimentu
    # Pokud máš málo dat (méně než 20 řádků), nastavíme 'fold' na 2, jinak to spadne
    def model_select(self):
        pocet_radku = len(self.data_subset)
        fold_strategy = 2 if pocet_radku < 20 else 5

        print(f"Startuji PyCaret s {pocet_radku} řádky (fold={fold_strategy})...")

        s = setup(self.data_subset, target='napeti', session_id=123, verbose=False, fold=fold_strategy)

        # --- 4. TRÉNOVÁNÍ ---
        # Seznam všech ID modelů pro regresi
        # vsechny_modely = [
        #     'lr',       # Linear Regression
        #     'lasso',    # Lasso Regression
        #     'ridge',    # Ridge Regression
        #     'en',       # Elastic Net
        #     'lar',      # Least Angle Regression
        #     'llar',     # Lasso Least Angle Regression
        #     'omp',      # Orthogonal Matching Pursuit
        #     'br',       # Bayesian Ridge
        #     'ard',      # Automatic Relevance Determination
        #     'par',      # Passive Aggressive Regressor
        #     'ransac',   # Random Sample Consensus
        #     'tr',       # TheilSen Regressor
        #     'huber',    # Huber Regressor
        #     'kr',       # Kernel Ridge
        #     'svm',      # Support Vector Regression
        #     'knn',      # K Neighbors Regressor
        #     'dt',       # Decision Tree Regressor
        #     'rf',       # Random Forest Regressor
        #     'et',       # Extra Trees Regressor
        #     'ada',      # AdaBoost Regressor
        #     'gbr',      # Gradient Boosting Regressor
        #     'mlp',      # MLP Regressor (Neural Network)
        #     'xgboost',  # Extreme Gradient Boosting (nutná instalace)
        #     'lightgbm', # Light Gradient Boosting (nutná instalace)
        #     'catboost'  # CatBoost Regressor (nutná instalace)
        # ]
        best_model = compare_models()

        if best_model is None or (isinstance(best_model, list) and not best_model):
            print("❌ PyCaret nenašel žádný model. Data jsou zřejmě příliš malá nebo konstantní.")
            exit()

        print(f"Vítězný model: {best_model}")
        self.best_model = best_model
        return best_model
    
    def model_tuning(self): 
        tuned_model = tune_model(self.best_model, optimize='R2', n_iter=50, verbose=False)
        final_model = finalize_model(tuned_model)
        self.final_model = final_model


    def model_save(self,ai_model_final_directory):
        nazev_souboru = 'MKP_Ai_model'
        cilova_slozka = ai_model_final_directory
        plna_cesta = os.path.join(cilova_slozka, nazev_souboru)
        save_model(self.final_model, plna_cesta)
        self.ai_model_path  =plna_cesta
        return print("tuning modelu dokoncen a model byl ulozen")

    def model_prediction(self,vstup): 
        model = load_model(self.ai_model_path)
        prumer = float(vstup.replace(',', '.'))
            
        # 3. Příprava dat pro PyCaret
        # POZOR: Název sloupce 'prumer' musí být STEJNÝ jako při trénování!
        data_pro_predikci = pd.DataFrame({'prumer': [prumer]})
        
        # 4. Predikce
        vysledek = predict_model(model, data=data_pro_predikci)
        
        # Vytažení hodnoty (sloupec se jmenuje 'prediction_label')
        napeti_hodnota = vysledek['prediction_label'].iloc[0]
        
        # Výpis (předpoklad: data jsou v Pa, převedeme na MPa)
        return napeti_hodnota