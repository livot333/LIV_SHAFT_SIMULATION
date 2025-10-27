import os 
import numpy as np
import csv

class Data_setting:
    def __init__(self, geometry_file_path, geometry_parameters_file_path):
        self.geometry_file_path = geometry_file_path
        self.geometry_parameters_file_path = geometry_parameters_file_path

    def read_parameters(self) -> dict:
        """
        Načte parametry z CSV souboru. 
        První řádek použije jako klíče slovníku (názvy parametrů).
        Zbývající řádky načte jako datové hodnoty (str) pro každý parametr.
s
        Návratová hodnota:
            dict: Slovník, kde klíče jsou názvy z hlavičky CSV a 
                hodnoty jsou seznamy dat (str) pro každou simulační variantu.
                Vrací prázdný slovník v případě chyby.
        """
        
        # 1. ZACHOVÁNO: Používáme atribut třídy pro cestu k souboru
        if not os.path.exists(self.geometry_parameters_file_path):
            print(f"CHYBA: CSV soubor s parametry nebyl nalezen na cestě: {self.geometry_parameters_file_path}")
            return {}

        header_keys = []
        data_rows = []
        
        try:
            # 2. ZACHOVÁNO: Otevíráme soubor z atributu třídy
            with open(self.geometry_parameters_file_path, 'r', newline='', encoding='utf-8') as file:
                reader = csv.reader(file)
                
                # 3. ZMĚNA: Načteme první řádek jako hlavičku (klíče)
                #    Místo pouhého 'next(reader)' pro přeskočení
                try:
                    header_keys = next(reader) 
                except StopIteration:
                    print("Varování: CSV soubor je prázdný.")
                    return {}

                # 4. ZACHOVÁNO: Načtení zbývajících datových řádků
                for row in reader:
                    data_rows.append(row)

        except Exception as e:
            print(f"Nastala chyba při čtení CSV: {e}")
            return {}
        
        if not data_rows:
            print("Varování: CSV soubor obsahuje pouze hlavičku (žádná data).")
            return {}
        
        # 5. ZMĚNA: Inicializace výstupní struktury pomocí klíčů z hlavičky
        num_columns = len(header_keys)
        # Místo 'output_data = {}' a 'column_lists' vytvoříme slovník rovnou
        output_data = {key: [] for key in header_keys}

        # 6. ZMĚNA: Distribuce dat do slovníku podle klíčů z hlavičky
        for row in data_rows:
            if len(row) != num_columns:
                print(f"Varování: Řádek '{row}' má nesoulad v počtu sloupců (očekáváno {num_columns}) a byl ignorován.")
                continue
                
            for i in range(num_columns):
                # Získáme název klíče z hlavičky (např. 'Param1')
                key_name = header_keys[i]
                # Přidáme hodnotu (např. '10.5') do seznamu pod tímto klíčem
                output_data[key_name].append(row[i])
        
        # 7. ZMĚNA (Oprava): Přiřazení 'self.parameters' přesunuto mimo cyklus.
        #    V tvém původním kódu bylo toto přiřazení uvnitř cyklu 'for i...',
        #    což není správně. Tady se přiřadí až finální slovník.
        self.parameters = output_data
        
        print(f"CSV parametry úspěšně načteny a připraveny k použití. Počet sad parametrů: {len(data_rows)}")
        return output_data
    
    def create_results_directory(self):
        base_directory = os.path.dirname(self.geometry_file_path)
        results_folder_name = "vzsledky_simulaci"
        full_results_path = os.path.join(base_directory, results_folder_name)
        os.makedirs(full_results_path, exist_ok=True)
        return full_results_path