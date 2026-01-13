import json
import os
from decimal import Decimal
from dotenv import load_dotenv
from dynamodb.connect_dynamoDB import conectarseDynamoDBRecurso
import mysql.connector
from boto3.dynamodb.conditions import Attr

# Cargar variables de entorno
load_dotenv()

def convertir_decimal(obj):
    """Convierte recursivamente Decimal a float/int en listas y diccionarios."""
    if isinstance(obj, list):
        return [convertir_decimal(i) for i in obj]
    elif isinstance(obj, dict):
        return {k: convertir_decimal(v) for k, v in obj.items()}
    elif isinstance(obj, Decimal):
        return float(obj)
    else:
        return obj

def unir_datos_dynamo_rds(endpoint_rds, filtro_curso="1º ESO"):
    # Conexión DynamoDB
    dynamodb = conectarseDynamoDBRecurso()
    estudiantes_tabla = dynamodb.Table("Estudiantes")
    matriculas_tabla = dynamodb.Table("Matriculas")
    calificaciones_tabla = dynamodb.Table("Calificaciones")

    # Obtener estudiantes filtrados por curso
    estudiantes_resp = estudiantes_tabla.scan(
        FilterExpression=Attr("curso").eq(filtro_curso)
    )
    estudiantes = estudiantes_resp['Items']

    # Obtener matrículas de esos estudiantes
    matriculas = []
    for e in estudiantes:
        resp = matriculas_tabla.scan(
            FilterExpression=Attr("estudiante_id").eq(e['estudiante_id'])
        )
        matriculas.extend(resp['Items'])

    # Obtener calificaciones de esos estudiantes
    calificaciones = []
    for e in estudiantes:
        resp = calificaciones_tabla.scan(
            FilterExpression=Attr("estudiante_id").eq(e['estudiante_id'])
        )
        calificaciones.extend(resp['Items'])

    # Conexión RDS
    DB_NAME = os.getenv("DB_NAME")
    config = {
        "user": os.getenv("DB_USER"),
        "password": os.getenv("DB_PASSWORD"),
        "host": endpoint_rds,
        "database": DB_NAME
    }

    cnx = mysql.connector.connect(**config)
    cursor = cnx.cursor(dictionary=True)

    # Obtener todas las clases y resultados de exámenes
    cursor.execute("SELECT * FROM clases")
    clases = cursor.fetchall()

    cursor.execute("SELECT * FROM resultados")
    resultados = cursor.fetchall()

    cursor.close()
    cnx.close()

    # Unir información de DynamoDB y RDS
    datos_unificados = []
    for e in estudiantes:
        estudiante_info = {
            "estudiante_id": e["estudiante_id"],
            "nombre": e["nombre"],
            "curso": e["curso"],
            "matriculas": [m for m in matriculas if m["estudiante_id"] == e["estudiante_id"]],
            "calificaciones": [c for c in calificaciones if c["estudiante_id"] == e["estudiante_id"]],
            "clases": clases,  # aquí puedes filtrar si quieres solo las clases que correspondan al estudiante
            "resultados": [r for r in resultados if r["id_estudiante"] == e["estudiante_id"]]
        }
        datos_unificados.append(estudiante_info)

    # Guardar en JSON convirtiendo Decimals
    with open("datos_unificados.json", "w", encoding="utf-8") as f:
        json.dump(convertir_decimal(datos_unificados), f, indent=4, ensure_ascii=False)

    print(f"Archivo 'datos_unificados.json' generado con {len(datos_unificados)} estudiantes.")
