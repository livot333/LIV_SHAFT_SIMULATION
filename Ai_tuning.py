from pycaret.regression import *
import pandas as pd
import os
import matplotlib.pyplot as plt

# # --- 1. NAČTENÍ DAT ---
# path = "D:/SKOLA/Vysoka skola/Inženýr/3.semestr/LIV/Projekt/simulation_results.csv"

class ModelSelectATuning():
    def __init__(self,data_path):
        self.data_path = data_path

    def Open_csv(self):
        '''
        Načtení souboru s výsledky ze simulace a vytvoření listu které následně jsou vstupem pro PyCaret
        '''
        try:
            data = pd.read_csv(self.data_path, sep=None, engine='python')
        except Exception as e:
            print(f"❌ Chyba čtení: {e}")
            exit()

        data_subset = data.iloc[:, [0, 1]].copy()
        data_subset.columns = ['prumer', 'napeti']

        def clean_currency(x):
            if isinstance(x, str):
                return float(x.replace(',', '.').replace(' ', ''))
            return x

        try:
            data_subset['prumer'] = data_subset['prumer'].apply(clean_currency)
            data_subset['napeti'] = data_subset['napeti'].apply(clean_currency)
            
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

    def model_select(self):
        '''
        Funkce slouží k výběru nejvhodnějšího modelu 
        '''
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
        best_models = compare_models(turbo=False,n_select=5)

        if best_models is None or (isinstance(best_models, list) and not best_models):
            print("❌ PyCaret nenašel žádný model. Data jsou zřejmě příliš malá nebo konstantní.")
            exit()

        
        self.best_models = best_models
        results_table = pull()

        csv_nazev = 'vysledky_porovnani_modelu.csv'
        results_table.to_csv(csv_nazev)
        print(f"💾 Tabulka uložena do CSV: {csv_nazev}")

        return best_models,results_table
    
    def model_tuning(self,best_model): 
        '''
        Tuning modelu
        '''
        tuned_model, tuner = tune_model(best_model, optimize='R2', n_iter=150, verbose=False, return_tuner=True)
        results = pd.DataFrame(tuner.cv_results_)
        df_history = pd.DataFrame(results)
        df_history.to_csv('tuning_progress.csv', index=False)
        final_model = finalize_model(tuned_model)
        self.final_model = final_model


    def model_save(self,ai_model_final_directory):
        '''
        Uložení modelu
        '''
        nazev_souboru = 'MKP_Ai_model'
        cilova_slozka = ai_model_final_directory
        plna_cesta = os.path.join(cilova_slozka, nazev_souboru)
        save_model(self.final_model, plna_cesta)
        self.ai_model_path  =plna_cesta
        return print("tuning modelu dokoncen a model byl ulozen")

    def model_prediction(self,vstup): 
        '''
        Predikce z modelu
        '''
        model = load_model(self.ai_model_path)
        prumer = float(vstup.replace(',', '.'))
            
        data_pro_predikci = pd.DataFrame({'prumer': [prumer]})
        
        vysledek = predict_model(model, data=data_pro_predikci)
        
        napeti_hodnota = vysledek['prediction_label'].iloc[0]
        
        return napeti_hodnota 