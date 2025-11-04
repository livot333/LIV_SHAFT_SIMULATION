from ansys.geometry.core import launch_modeler
from ansys.geometry.core.parameters.parameter import ParameterUpdateStatus

class SetupDiscovery:
    def __init__(self, file_path_discovery):
        self.file_path_discovery = file_path_discovery

    def Discovery_setup(self, number_of_parameter, parameter_value_mm):
        """Nastaví parametr v Discovery (v mm, interně převede na metry)."""

        modeler = None
        try:
            # Spuštění Discovery Modeleru
            modeler = launch_modeler(mode='discovery')
            design = modeler.open_file(self.file_path_discovery)

            # Převod jednotek mm → m
            parameter_value_m = parameter_value_mm 

            # Výpis parametrů
            my_parameters = design.parameters
            print(f"Počet parametrů: {len(my_parameters)}")

            parameter_to_set = my_parameters[number_of_parameter]
            print(f"Vybraný parametr: {parameter_to_set.name}")

            # Nastavení nové hodnoty
            # print(f"Nastavuji dimension_value = {parameter_value_m} m (z {parameter_value_mm} mm)")
            parameter_to_set.dimension_value = parameter_value_m

            # Uložení parametru
            response = design.set_parameter(parameter_to_set)
            print(f"Výsledek set_parameter: {response}")

            if response != ParameterUpdateStatus.SUCCESS:
                print("⚠️  Nastavení parametru selhalo – pravděpodobně mimo rozsah nebo uzamčené.")
                return False

            # Uložení modelu
            design.save(self.file_path_discovery)
            print("Design uložen.")

            # Ověření změny po znovunačtení
            design_reopen = modeler.open_file(self.file_path_discovery)
            new_val = design_reopen.parameters[number_of_parameter].dimension_value
            print(f"Hodnota po reloadu: {new_val} m")

            print("✅ Parametr úspěšně změněn.")
            modeler.exit()
            return new_val

        except Exception as e:
            modeler.exit()
            print(f"❌ Chyba v Discovery_setup: {e}")
            return False
