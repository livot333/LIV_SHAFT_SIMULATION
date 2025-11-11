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


        # --- Zde začíná proměnná script_text ---

        script_text = (
                                   "# --- Tento kód běží UVNITŘ Mechanical ---\n"
            "import clr\n"
            "import sys\n"
            "print('Skript spuštěn uvnitř Mechanical...')\n"
            "\n"
            "# --- Zavřít starý projekt, pokud existuje ---\n"
            "try:\n"
            "    if ExtAPI.DataModel.Project:\n"
            "        ExtAPI.DataModel.Project.Close(False)\n"
            "        print('Starý projekt zavřen.')\n"
            "except Exception:\n"
            "    pass\n"
            "\n"
            "# --- Otevřít projekt ---\n"
            "open_path = r'" + open_path_escaped + "'\n"
            "geometry_path = r'" + self.geometry_file_path + "'\n"
            "print('Načítám projekt z disku: ' + open_path)\n"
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
             "try:\n"
            "    mesh = model.Mesh\n"
            "    print('Generuji síť podle aktuálních nastavení...')\n"
            "    mesh.GenerateMesh()\n"
            "    print('✅ Generování sítě dokončeno.')\n"
            "except Exception as e:\n"
            "    print('❌ Chyba při generování sítě: ' + str(e))\n"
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
            "if not stress_result:\n"
            "    print('Výsledek ' + result_name + ' nenalezen — vytvářím nový Equivalent Stress.')\n"
            "    try:\n"
            "        stress_result = solution.AddEquivalentStress()\n"
            "        stress_result.Name = result_name\n"
            "    except Exception as e:\n"
            "        print('Nelze vytvořit výsledkový objekt: ' + str(e))\n"
            "\n"
            "max_val = None\n"
            "if stress_result:\n"
            "    print('Vyhodnocuji výsledky...')\n"
            "    try:\n"
            "        stress_result.Evaluate()\n"
            "    except Exception as e:\n"
            "        print('Chyba při vyhodnocení: ' + str(e))\n"
            "\n"
            "    try:\n"
            "        max_val = stress_result.Maximum.Value\n"
            "        print('Maximální napětí: {}'.format(max_val))\n"
            "    except Exception as e:\n"
            "        print('Nelze získat maximum: ' + str(e))\n"
            "else:\n"
            "    print('Žádný výsledkový objekt k vyhodnocení.')\n"
            "\n"
            "# --- Návrat hodnoty pro Python ---\n"
            "max_val\n"

            )

# --- Zde končí proměnná script_text ---





        solution = app.run_python_script(script_text)
        # app.DataModel.Project.Open(self.mechanical_file_path)
        # mechanical = app.Mechanical
        # mechanical.open(self.mechanical_file_path)
        





        max_stress_global = solution
        app.exit(force=True)
        return max_stress_global
        

# solution = app.run_python_script("geometry_import=ExtAPI.DataModel.Project.Model.GeometryImportGroup[0]\n"
# "geometry_import.Import(geometry_path)\n")

# solution = app.run_python_script("geopartdel=ExtAPI.DataModel.GeoData.Assemblies[0].AllParts\n"

# "Model.DeleteParts(geopartdel)\n")

  