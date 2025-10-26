import ansys
from ansys.geometry.core import launch_modeler
import os
import numpy as np 
import csv


class Discovery_geometry_setup():
    def __init__(self,file_path_discovery, geometry_parameters_file_path):
        self.file_path_discovery = file_path_discovery
        self.geometry_parameters_file_path = geometry_parameters_file_path

    def read_parameters(self) -> dict:
        """
        Načte parametry z CSV souboru, ignoruje první řádek (hlavičku) 
        a rozdělí hodnoty sloupců do seznamů.

        Návratová hodnota:
            dict: Slovník s klíči 'p0', 'p1', ... kde hodnoty jsou seznamy dat (str) 
                  pro každou simulační variantu. Vrací prázdný slovník v případě chyby.
        """
        
        if not os.path.exists(self.geometry_parameters_file_path):
            print(f"CHYBA: CSV soubor s parametry nebyl nalezen na cestě: {self.geometry_parameters_file_path}")
            return {}

        data_rows = []
        
        try:
            with open(self.geometry_parameters_file_path, 'r', newline='', encoding='utf-8') as file:
                reader = csv.reader(file)
                
                # Odfiltrování prvního řádku (Hlavička)
                try:
                    next(reader) 
                except StopIteration:
                    print("Varování: CSV soubor je prázdný.")
                    return {}

                # Načtení zbývajících datových řádků
                for row in reader:
                    data_rows.append(row)

        except Exception as e:
            print(f"Nastala chyba při čtení CSV: {e}")
            return {}
        
        if not data_rows:
            print("Varování: CSV soubor obsahuje pouze hlavičku (žádná data).")
            return {}
        
        # 1. Zjištění počtu sloupců a inicializace výstupní struktury
        num_columns = len(data_rows[0])
        # Vytvoříme 'num_columns' prázdných seznamů pro uložení dat
        column_lists = [[] for _ in range(num_columns)]
        output_data = {}

        # 2. Distribuce dat do seznamů podle sloupců
        for row in data_rows:
            # Zajistíme, že řádek má správný počet sloupců, jinak ho přeskočíme
            if len(row) != num_columns:
                print(f"Varování: Řádek '{row}' má nesoulad v počtu sloupců a byl ignorován.")
                continue
                
            for i in range(num_columns):
                # Data zůstanou jako řetězce (str). 
                # Konverzi na float/int uděláme později, až je budeme aplikovat v PyMechanicalu.
                column_lists[i].append(row[i])
        
        # 3. Sestavení finálního slovníku {p0: [...], p1: [...], ...}
        for i in range(num_columns):
            key_name = f"p{i}" 
            output_data[key_name] = column_lists[i]
            
            self.parameters = output_data
        print(f"CSV parametry úspěšně načteny a připraveny k použití. Počet sad parametrů: {len(data_rows)}")
        return output_data
        

    def Discovery_setup(self,number_of_parameter,parameter_value):

        modeler = None
        
        try:
            modeler = launch_modeler() # Použití správného importu
            design = modeler.open_file(self.file_path_discovery)
            
            my_parameters = design.parameters
            parameter_to_set = my_parameters[number_of_parameter]
            
            # Nastavujeme hodnotu parametru
            parameter_to_set.dimension_value = parameter_value 
            response = design.set_parameter(parameter_to_set)
            
            design.save(self.file_path_discovery)


        except IndexError:
            print(f"Chyba: Index parametru {number_of_parameter} je mimo rozsah.")
        
        except Exception as e:
            print(f"Chyba při nastavení Discovery: {e}")

        finally:
            if modeler:
                modeler.close()
                print("Ansys Discovery modelář bezpečně uzavřen.") # Volitelné: tisk pro úsporu místa
        


        
    




        
        

