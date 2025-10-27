from ansys.mechanical.core import launch_mechanical
from ansys.mechanical import core as py_mech
import os


class Setup_mechanical():
    def __init__(self, geometry_file_path, mechanical_file_path, geometry_parameter):
        self.geometry_file_path = geometry_file_path
        self.mechanical_file_path = mechanical_file_path
        self.geometry_parameter = geometry_parameter

    def run_mechanical_analysis(self):
        app = None
        app = launch_mechanical()
        app.open(self.mechanical_file_path)

        model.AddStaticStructuralAnalysis()
        static_structural_analysis = app.DataModel.AnalysisByName("Static Structural")
        static_structural_analysis_solution = static_structural_analysis.Solution

        model = app.ExtAPI.DataModel.Project.Model
        model.Geometry.UpdateGeometryFromSource()
        model.Mesh.GenerateMesh()
        model.Solution.Solve()
   
        solution = model.Solution # Předpokládáme, že toto je objekt řešení

        # 1. Přidání objektu výsledku pro ekvivalentní napětí (pokud již v projektu neexistuje)
        stress_result = solution.FindResult("EquivalentStress") # Zkusíme najít existující
        if not stress_result:
            stress_result = solution.AddEquivalentStress()
            print("Přidán objekt pro ekvivalentní von Mises napětí.")

        # 2. Vypočítání (vyhodnocení) výsledku
        stress_result.Evaluate()
        print("Ekvivalentní napětí vypočítáno (Evaluate).")

        # 3. Extrakce globálního maxima (pokud ji potřebuješ)
        max_stress_global = stress_result.Maximum
        print(f"Maximální von Mises napětí v celé doméně: {max_stress_global:.2f}")
        app.save(self.mechanical_file_path)
        app.close()



        return max_stress_global
    