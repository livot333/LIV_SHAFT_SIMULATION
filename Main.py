import os 
from Geometry_setup import SetupDiscovery
import Mechanical_setup
from Mechanical_setup import Setup_mechanical
import Data_processing
from Data_processing import Data_setting
import time


geometry_file_path = r"D:\ANSYS\Diplomka\hridel\hridel_new.dsco"
parameters_csv_file_path = r"D:\ANSYS\Diplomka\hridel\parametry_hridele.csv"
mechanical_file_path = r"D:\ANSYS\Diplomka\hridel\analyza_hridele 2.mechdb"
# results_from_mechanical_file_path = Mechanical_setup.Setup_mechanical.create_results_directory(geometry_file_path)

Input_data = Data_setting(geometry_file_path=geometry_file_path,geometry_parameters_file_path=parameters_csv_file_path)
parametry = Input_data.read_parameters()
results_directory_file_path = Input_data.create_results_directory()


for  idx, parametr in  enumerate(parametry["p0"]):

    geometry = SetupDiscovery(file_path_discovery=geometry_file_path)
    geometry.Discovery_setup(parameter_value_mm=parametr,number_of_parameter=0)
    print((f"parametr {idx} nastaven"))

    Model = Setup_mechanical(geometry_file_path=geometry_file_path,mechanical_file_path=mechanical_file_path)
    Simulation_results = Model.run_mechanical_analysis()
    time.sleep(20)
    Input_data.results_csv_file(results_folder=results_directory_file_path,results=Simulation_results,parametry={klic: parametry[klic][idx] for klic in parametry})

    print(f"dokoncen parametr{idx}")
    


