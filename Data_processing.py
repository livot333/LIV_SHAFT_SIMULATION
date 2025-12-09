import os 
import numpy as np
import csv

class Data_setting:
    def __init__(self, geometry_file_path, geometry_parameters_file_path):
        self.geometry_file_path = geometry_file_path
        self.geometry_parameters_file_path = geometry_parameters_file_path

    def read_parameters(self):
        '''
        Funkce načte .csv soubor, u něj je předpoklad, že v prvním řádku jsou názvy jednotlivých hodnot.
        Z tohotu souboru vytvoří dictionary, ve kterém jsou jednotlivé hodnoty parametrů přiazené k názvům příslušných řádků
        '''
        if not os.path.exists(self.geometry_parameters_file_path):
            print(f"CHYBA: CSV soubor s parametry nebyl nalezen na cestě: {self.geometry_parameters_file_path}")
            return {}

        header_keys = []
        data_rows = []
        
        try:
            with open(self.geometry_parameters_file_path, 'r', newline='', encoding='utf-8-sig') as file:
                reader = csv.reader(file, delimiter=";")
                try:
                    header_keys = next(reader) 
                except StopIteration:
                    print("Varování: CSV soubor je prázdný.")
                    return {}

                for row in reader:
                    data_rows.append(row)

        except Exception as e:
            print(f"Nastala chyba při čtení CSV: {e}")
            return {}
        
        if not data_rows:
            print("Varování: CSV soubor obsahuje pouze hlavičku (žádná data).")
            return {}
        
        num_columns = len(header_keys)
        output_data = {key: [] for key in header_keys}

        for row in data_rows:
            if len(row) != num_columns:
                print(f"Varování: Řádek '{row}' má nesoulad v počtu sloupců (očekáváno {num_columns}) a byl ignorován.")
                continue
                
            for i in range(num_columns):
                key_name = header_keys[i]
                value_str = row[i]
                
                try:
                    value_float = float(value_str)
                    output_data[key_name].append(value_float)
                except ValueError:
                    print(f"Varování: Hodnotu '{value_str}' v řádku '{row}' nelze převést na float. Bude přeskočena.")
            
        self.parameters = output_data
        
        print(f"CSV parametry úspěšně načteny a připraveny k použití. Počet sad parametrů: {len(data_rows)}")
        return output_data
    
    def create_results_directory(self):
        '''
        Funkce vztvoří složku kam budou následně ukládána data
        '''
        base_directory = os.path.dirname(self.geometry_file_path)
        results_folder_name = "vysledky_simulaci"
        full_results_path = os.path.join(base_directory, results_folder_name)
        os.makedirs(full_results_path, exist_ok=True)
        return full_results_path
    
    def results_csv_file(self,parametry,results,results_folder):
        '''
        Funkce ve vytvořené složce vytvoří .csv file do kterého následně přidává řádky s výsledky ze simulace 
        '''
        try:
            os.makedirs(results_folder, exist_ok=True)
        except OSError as e:
            print(f"CHYBA: Nepodařilo se vytvořit složku pro výsledky na cestě: {results_folder}")
            print(f"Systémová chyba: {e}")
            return

        output_csv_path = os.path.join(results_folder, "simulation_results.csv")
        parameter_names = list(parametry.keys())
        header = parameter_names + ['max_stress_global']
        
        parameter_values = list(parametry.values())
        data_row = parameter_values + [results]

        file_exists = os.path.exists(output_csv_path)
        try:
            with open(output_csv_path, 'a', newline='', encoding='utf-8') as file:
                # Použijeme středník jako oddělovač, jak jsme se dohodli dříve
                writer = csv.writer(file, delimiter=';')
                
                if not file_exists:
                    writer.writerow(header)
                
                writer.writerow(data_row)
                
            print(f"Výsledek (Stress: {results}) pro parametry {parametry} byl úspěšně zapsán.")

        except Exception as e:
            print(f"Nastala chyba při zápisu do CSV souboru: {e}")
