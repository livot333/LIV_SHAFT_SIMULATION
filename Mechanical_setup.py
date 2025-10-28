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

        try:
            
            app = launch_mechanical()
            app.DataModel.Project.Open(self.mechanical_file_path)
            # mechanical = app.Mechanical
            # mechanical.open(self.mechanical_file_path)
            model = app.ExtAPI.DataModel.Project.Model

            model.AddStaticStructuralAnalysis()
            # static_structural_analysis = app.DataModel.AnalysisByName("Static Structural")
            # static_structural_analysis_solution = static_structural_analysis.Solution

            model.Geometry.UpdateGeometryFromSource()
            model.Mesh.GenerateMesh()
            model.Solution.Solve()
        
            solution = model.Solution 

            stress_result = solution.FindResult("EquivalentStress")
            if not stress_result:
                stress_result = solution.AddEquivalentStress()
                print("Přidán objekt pro ekvivalentní von Mises napětí.")

            stress_result.Evaluate()
            print("Ekvivalentní napětí vypočítáno (Evaluate).")

            max_stress_global = stress_result.Maximum
            print(f"Maximální von Mises napětí v celé doméně: {max_stress_global:.2f}")
            app.DataModel.Project.Save(self.mechanical_file_path)

        except Exception as e:
            print(f"CHYBA: Během Mechanical analýzy nastal problém: {e}")

        finally:
            if app:
                app.exit()
                print("Aplikace Mechanical byla bezpečně uzavřena.")
            else:
                print("Aplikace Mechanical nebyla ani spuštěna.")

        return max_stress_global
        