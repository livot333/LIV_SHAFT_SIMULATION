from ansys.mechanical.core import launch_mechanical
from ansys.mechanical import core as py_mech
from ansys.mechanical.core import App
import os


class Setup_mechanical():
    def __init__(self, geometry_file_path, mechanical_file_path):
        self.geometry_file_path = geometry_file_path
        self.mechanical_file_path = mechanical_file_path

    def run_mechanical_analysis(self):
        app = None
        max_stress_global = None


        app = launch_mechanical(
                additional_switches=[
                    "-file", self.mechanical_file_path  # Použijeme robustnější "-file"
                ], 
                batch=False # Necháme False, abys viděl okno. Změň na True pro běh na pozadí.
            )
        
        RESULT_NAME = "Equivalent Stress"
        ANALYSIS_NAME = "Static Structural"
        open_path_escaped = self.mechanical_file_path.replace("\\", "\\\\") 


        script_text = (
            "if ExtAPI.DataModel.Project:\n"
            "   ExtAPI.DataModel.Project.Close(False)\n"
            "\n"
            "# --- Otevřít projekt ---\n"
            "open_path = r'" + open_path_escaped + "'\n"
            "geometry_path = r'" + self.geometry_file_path + "'\n"
            "ExtAPI.DataModel.Project.Open(open_path)\n"
            "project = ExtAPI.DataModel.Project\n"
            "model = project.Model\n"

            "\n"
            "# --- Import geometrie ---\n"
            "geometry_import = model.GeometryImportGroup.AddGeometryImport()\n"

            "geometry_import_format = Ansys.Mechanical.DataModel.Enums.GeometryImportPreference.Format.Automatic\n"
            "geometry_import_preferences = Ansys.ACT.Mechanical.Utilities.GeometryImportPreferences()\n"
            "geometry_import_preferences.ProcessNamedSelections = True\n"

            "geometry_import.Import(geometry_path, geometry_import_format, geometry_import_preferences)\n" 

            "# --- Mesh ---\n"
            "mesh = model.Mesh\n"
            "mesh.GenerateMesh()\n"
            "\n"
            "# --- Spustit řešení ---\n"
            "solution =model.Analyses[0].Solution\n"
            "solution.Solve(True)\n"
            "# --- Vyhodnotit výsledky ---\n"
            "result_name = r'" + RESULT_NAME + "'\n"
            "stress_result = None\n"
            "for child in solution.Children:\n"
            "    try:\n"
            "        if child.Name == result_name:\n"
            "            stress_result = child\n"
            "            break\n"
            "    except:\n"
            "        continue\n"
            "stress_result = solution.AddEquivalentStress()\n"
            "stress_result.Name = result_name\n"
            "\n"
            "max_val = None\n"
            " stress_result.Evaluate()\n"
            "\n"
            "max_val = stress_result.Maximum.Value\n"
            "# --- Návrat hodnoty pro Python ---\n"
            "max_val\n"

            )


        solution = app.run_python_script(script_text)

        max_stress_global = solution
        app.exit(force=True)
        return max_stress_global
        
