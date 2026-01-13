from RDS.connect_rds import create_rds_instance
from RDS.script_operaciones_rds import *

print("Iniciando proceso")

endpoint = create_rds_instance()
print(endpoint)
crear_tablas(endpoint)
rellenar_tablas(endpoint)
ejecutar_consultas(endpoint)
