import os 
from Geometry_setup import SetupDiscovery
import Mechanical_setup
from Mechanical_setup import Setup_mechanical
import Data_processing
from Data_processing import Data_setting
import time
from Ai_tuning import ModelSelectATuning


geometry_file_path = r"D:\ANSYS\Diplomka\hridel\hridel_new.dsco"
parameters_csv_file_path = r"D:\ANSYS\Diplomka\hridel\parametry_hridele.csv"
mechanical_file_path = r"D:\ANSYS\Diplomka\hridel\analyza_hridele 2.mechdb"
ai_model_file = r"D:\SKOLA\Vysoka skola\Inženýr\3.semestr\LIV\Projekt"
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
    
time.sleep(360)

print("vytvareni Ai modelu")

ai_model = ModelSelectATuning(data_path=results_directory_file_path)
ai_model.Open_csv()
best_ai_model = ai_model.model_select()
print(f"Zvoleny typ modelu: {best_ai_model}")

ai_model.model_tuning()
ai_model.model_save(ai_model_final_directory=ai_model_file)


#=============model predict =========== tzn zda chci aby mi model predpovedel napeti
decision = input("predikce pomoci modelu: y=yess/n=no: ")

if decision == "n":
    print("fin")
elif decision == "y":
    prumer = input("prumer hridele [m]: ") 
    napeti = ai_model.model_prediction(vstup=prumer)
    print(f"   -> Pro d={prumer} mm je napětí: {napeti:.2f} (cca {napeti/1e6:.2f} MPa)")