import os 
import numpy as np
import csv

class Data_setting:
    def __init__(self, geometry_file_path, geometry_parameters_file_path):
        self.geometry_file_path = geometry_file_path
        self.geometry_parameters_file_path = geometry_parameters_file_path

    def read_parameters(self):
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
            with open(self.geometry_parameters_file_path, 'r', newline='', encoding='utf-8-sig') as file:
                reader = csv.reader(file, delimiter=";")
                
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
                key_name = header_keys[i]
                value_str = row[i]
                
                # ÚPRAVA 2: Převod hodnoty na float
                try:
                    # Pokusíme se převést text na desetinné číslo
                    value_float = float(value_str)
                    output_data[key_name].append(value_float)
                except ValueError:
                    # Pokud to selže (např. v buňce je text místo čísla)
                    print(f"Varování: Hodnotu '{value_str}' v řádku '{row}' nelze převést na float. Bude přeskočena.")
            
        # 7. ZMĚNA (Oprava): Přiřazení 'self.parameters' přesunuto mimo cyklus.
        #    V tvém původním kódu bylo toto přiřazení uvnitř cyklu 'for i...',
        #    což není správně. Tady se přiřadí až finální slovník.
        self.parameters = output_data
        
        print(f"CSV parametry úspěšně načteny a připraveny k použití. Počet sad parametrů: {len(data_rows)}")
        return output_data
    
    def create_results_directory(self):
        base_directory = os.path.dirname(self.geometry_file_path)
        results_folder_name = "vysledky_simulaci"
        full_results_path = os.path.join(base_directory, results_folder_name)
        os.makedirs(full_results_path, exist_ok=True)
        return full_results_path
    
    def results_csv_file(self,parametry,results,results_folder):
    
        # 2. Vytvoření složky, pokud neexistuje
        try:
            # exist_ok=True zajistí, že program nespadne, pokud složka již existuje
            os.makedirs(results_folder, exist_ok=True)
        except OSError as e:
            print(f"CHYBA: Nepodařilo se vytvořit složku pro výsledky na cestě: {results_folder}")
            print(f"Systémová chyba: {e}")
            return

        # 3. Definice cesty k souboru a názvů sloupců
        output_csv_path = os.path.join(results_folder, "simulation_results.csv")
        
        # Získáme názvy parametrů ze slovníku
        parameter_names = list(parametry.keys())
        # Přidáme název sloupce pro výsledek (použijeme název, který jsi zmínil)
        header = parameter_names + ['max_stress_global']
        
        # Získáme hodnoty parametrů a přidáme výsledek
        parameter_values = list(parametry.values())
        data_row = parameter_values + [results]

        # 4. Kontrola, zda soubor již existuje (abychom věděli, zda psát hlavičku)
        file_exists = os.path.exists(output_csv_path)

        # 5. Zápis do souboru
        try:
            # Otevřeme soubor v režimu 'a' (append - připojit na konec)
            # newline='' je kriticky důležité pro správné fungování modulu csv
            with open(output_csv_path, 'a', newline='', encoding='utf-8') as file:
                # Použijeme středník jako oddělovač, jak jsme se dohodli dříve
                writer = csv.writer(file, delimiter=';')
                
                # Pokud soubor předtím neexistoval, zapíšeme hlavičku
                if not file_exists:
                    writer.writerow(header)
                
                # Zapíšeme řádek s daty
                writer.writerow(data_row)
                
            print(f"Výsledek (Stress: {results}) pro parametry {parametry} byl úspěšně zapsán.")

        except Exception as e:
            print(f"Nastala chyba při zápisu do CSV souboru: {e}")
