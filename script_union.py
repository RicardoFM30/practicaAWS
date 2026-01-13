from RDS.connect_rds import create_rds_instance
from unionJSOn.script import unir_datos_dynamo_rds

endpoint_rds = create_rds_instance()
print(endpoint_rds)

# Unir y generar JSON
unir_datos_dynamo_rds(endpoint_rds, filtro_curso="1º ESO")
