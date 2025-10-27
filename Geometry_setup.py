import ansys
from ansys.geometry.core import launch_modeler
import os
import numpy as np 
import csv


class Discovery_geometry_setup():
    def __init__(self,file_path_discovery, geometry_parameters_file_path):
        self.file_path_discovery = file_path_discovery
        self.geometry_parameters_file_path = geometry_parameters_file_path
      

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
        


        
    




        
        

