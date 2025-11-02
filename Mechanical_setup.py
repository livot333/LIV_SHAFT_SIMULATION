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
            "print('Načítám projekt z disku: ' + open_path)\n"
            "ExtAPI.DataModel.Project.Open(open_path)\n"
            "project = ExtAPI.DataModel.Project\n"
            "model = project.Model\n"
            "\n"
            "# --- Reload geometrie přes konkrétní 'Geometry Import 2' ---\n"
            "try:\n"
            "    print('Hledám objekt Geometry Import 2...')\n"
            "    geom_import = None\n"
            "    for gi in model.GeometryImportGroup.Children:\n"
            "        print('  Nalezen import: ' + gi.Name)\n"
            "        if 'Geometry Import 2' in gi.Name:\n"
            "            geom_import = gi\n"
            "            break\n"
            "\n"
            "    if geom_import is not None:\n"
            "        print('Provádím reload geometrie pro: ' + geom_import.Name)\n"
            "        geom_import.Reload()\n"
            "        print('✅ Geometrie úspěšně reloadnuta přes Geometry Import 2.')\n"
            "    else:\n"
            "        print('⚠️ Nenalezen objekt Geometry Import 2 – vypisuji všechny dostupné Geometry Imports:')\n"
            "        for gi in model.GeometryImportGroup.Children:\n"
            "            print('  -> ' + gi.Name)\n"
            "\n"
            "    ExtAPI.Graphics.Refresh()\n"
            "except Exception as e:\n"
            "    print('❌ Chyba při reloadu geometrie: ' + str(e))\n"
            "\n"
            "# --- Vyčistit vygenerovaná data ---\n"
            "try:\n"
            "    print('Provádím Clear Generated Data...')\n"
            "    model.ClearGeneratedData()\n"
            "    print('✅ Data byla vyčištěna.')\n"
            "except Exception as e:\n"
            "    print('⚠️  ClearGeneratedData selhalo: ' + str(e))\n"
            "\n"
            "# --- Najít analýzu ---\n"
            "analysis_name = r'" + ANALYSIS_NAME + "'\n"
            "analysis = None\n"
            "for a in model.Analyses:\n"
            "    try:\n"
            "        if a.Name == analysis_name:\n"
            "            analysis = a\n"
            "            break\n"
            "    except:\n"
            "        continue\n"
            "if analysis is None:\n"
            "    if model.Analyses.Count > 0:\n"
            "        analysis = model.Analyses[0]\n"
            "        print('Analýza s názvem ' + analysis_name + \" nenalezena — používám první: \" + analysis.Name)\n"
            "    else:\n"
            "        raise Exception('V projektu není žádná analýza.')\n"
            "else:\n"
            "    print('Nalezena analýza: ' + analysis.Name)\n"
            "\n"
            "# --- Síťování ---\n"
            "try:\n"
            "    mesh = model.Mesh\n"
            "    print('Generuji síť podle aktuálních nastavení...')\n"
            "    mesh.GenerateMesh()\n"
            "    print('✅ Generování sítě dokončeno.')\n"
            "except Exception as e:\n"
            "    print('❌ Chyba při generování sítě: ' + str(e))\n"
            "\n"
            "# --- Spustit řešení ---\n"
            "solution = analysis.Solution\n"
            "print('Spouštím řešení (Solve)...')\n"
            "solution.Solve(True)\n"
            "print('✅ Řešení dokončeno.')\n"
            "\n"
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





        solution = app.run_python_script(script_text)
        # app.DataModel.Project.Open(self.mechanical_file_path)
        # mechanical = app.Mechanical
        # mechanical.open(self.mechanical_file_path)
        





        max_stress_global = solution
        return max_stress_global
        