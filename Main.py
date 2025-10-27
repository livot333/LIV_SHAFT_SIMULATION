import os 
from Geometry_setup import Discovery_geometry_setup as dgs
import Mechanical_setup
import Data_processing
from Data_processing import Data_setting


geometry_file_path = r"D:\ANSYS\Diplomka\hridel\Hridel_discovery.dsco"
parameters_csv_file_path = r"D:\ANSYS\Diplomka\hridel\parametry_hridele.csv"
mechanical_file_path = r"D:\ANSYS\Diplomka\hridel\analyza_hridele.mechdb"
# results_from_mechanical_file_path = Mechanical_setup.Setup_mechanical.create_results_directory(geometry_file_path)

Input_data = Data_setting(geometry_file_path=geometry_file_path,geometry_parameters_file_path=parameters_csv_file_path)
parametry = Input_data.read_parameters()


for parametr in parametry[0]:





