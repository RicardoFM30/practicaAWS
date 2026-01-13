from boto3.dynamodb.conditions import Attr, Key
from botocore.exceptions import ClientError
from dynamodb.connect_dynamoDB import conectarseDynamoDBRecurso


dynamodb = conectarseDynamoDBRecurso()


def crear_tablas():
    print("\nCreando tablas escolares...\n")

    # TABLA 1: Estudiantes
    tabla_estudiantes = dynamodb.create_table(
        TableName="Estudiantes",
        KeySchema=[{"AttributeName": "estudiante_id", "KeyType": "HASH"}],
        AttributeDefinitions=[{"AttributeName": "estudiante_id", "AttributeType": "S"}],
        BillingMode="PAY_PER_REQUEST"
    )
    tabla_estudiantes.wait_until_exists()
    print("Tabla 'Estudiantes' creada")

    # TABLA 2: Matriculas Índice local
    tabla_matriculas = dynamodb.create_table(
        TableName="Matriculas",
        KeySchema=[
            {"AttributeName": "estudiante_id", "KeyType": "HASH"},
            {"AttributeName": "materia", "KeyType": "RANGE"}
        ],
        AttributeDefinitions=[
            {"AttributeName": "estudiante_id", "AttributeType": "S"},
            {"AttributeName": "materia", "AttributeType": "S"},
            {"AttributeName": "estado", "AttributeType": "S"}
        ],
        LocalSecondaryIndexes=[{
            "IndexName": "estado-index",
            "KeySchema": [
                {"AttributeName": "estudiante_id", "KeyType": "HASH"},
                {"AttributeName": "estado", "KeyType": "RANGE"}
            ],
            "Projection": {"ProjectionType": "ALL"}
        }],
        BillingMode="PAY_PER_REQUEST"
    )
    tabla_matriculas.wait_until_exists()
    print("Tabla 'Matriculas' creada (con índice local).")

    # TABLA 3: Calificaciones Índice global
    tabla_calificaciones = dynamodb.create_table(
        TableName="Calificaciones",
        KeySchema=[{"AttributeName": "calificacion_id", "KeyType": "HASH"}],
        AttributeDefinitions=[
            {"AttributeName": "calificacion_id", "AttributeType": "S"},
            {"AttributeName": "materia", "AttributeType": "S"}
        ],
        GlobalSecondaryIndexes=[{
            "IndexName": "materia-index",
            "KeySchema": [
                {"AttributeName": "materia", "KeyType": "HASH"}
            ],
            "Projection": {"ProjectionType": "ALL"}
        }],
        BillingMode="PAY_PER_REQUEST"
    )
    tabla_calificaciones.wait_until_exists()
    print("Tabla 'Calificaciones' creada (índice global).")

def insertar_registros():
    print("\nInsertando 10 registros de ejemplo...\n")
    estudiantes = dynamodb.Table("Estudiantes")
    matriculas = dynamodb.Table("Matriculas")
    calificaciones = dynamodb.Table("Calificaciones")

    materias = ["Matemáticas", "Lengua", "Historia", "Ciencias", "Inglés"]

    for i in range(1, 11):
        estudiante_id = f"e{i}"
        estudiantes.put_item(
            Item={
                "estudiante_id": estudiante_id,
                "nombre": f"Estudiante {i}",
                "curso": f"{(i-1)//5 + 1}º ESO"
            }
        )

        # Insertamr varias materias para cada estudiante
        for j, materia in enumerate(materias[:3]):
            matriculas.put_item(
                Item={
                    "estudiante_id": estudiante_id,
                    "materia": materia,
                    "estado": "ACTIVA" if j % 2 == 0 else "FINALIZADA"
                }
            )
            calificaciones.put_item(
                Item={
                    "calificacion_id": f"c{i}_{j+1}",
                    "estudiante_id": estudiante_id,
                    "materia": materia,
                    "nota": 5 + (i + j) % 6
                }
            )

        print(f"Registros insertados para estudiante {estudiante_id}")

    print("\nTodos los 10 registros insertados correctamente.\n")

def obtener_registro():
    print("Obteniendo registros de ejemplo...\n")
    estudiante = dynamodb.Table("Estudiantes").get_item(
        Key={"estudiante_id": "e1"}
    ).get("Item")
    matricula = dynamodb.Table("Matriculas").get_item(
        Key={"estudiante_id": "e1", "materia": "Matemáticas"}
    ).get("Item")
    calificacion = dynamodb.Table("Calificaciones").get_item(
        Key={"calificacion_id": "c1_1"}
    ).get("Item")

    print("Estudiante e1:", estudiante)
    print("Matrícula e1:", matricula)
    print("Calificación c1_1:", calificacion)
    print("\nRegistro de ejemplo obtenido correctamente.\n")


def actualizar_registro():
    print("Actualizando registros de ejemplo...\n")
    
    estudiantes = dynamodb.Table("Estudiantes")
    matriculas = dynamodb.Table("Matriculas")
    calificaciones = dynamodb.Table("Calificaciones")

    # --- Estudiante ---
    estudiante_antiguo = estudiantes.get_item(
        Key={"estudiante_id": "e1"},
        ConsistentRead=True
    ).get("Item")
    print("Registro de estudiante antes de actualizar:", estudiante_antiguo)

    estudiantes.update_item(
        Key={"estudiante_id": "e1"},
        UpdateExpression="SET curso = :c",
        ExpressionAttributeValues={":c": "2º ESO"}
    )

    estudiante_nuevo = estudiantes.get_item(
        Key={"estudiante_id": "e1"},
    ).get("Item")
    print("Registro de estudiante después de actualizar:", estudiante_nuevo)

    # --- Matrícula ---
    matricula_antigua = matriculas.get_item(
        Key={"estudiante_id": "e1", "materia": "Matemáticas"},
    ).get("Item")
    print("Registro de matrícula antes de actualizar:", matricula_antigua)

    matriculas.update_item(
        Key={"estudiante_id": "e1", "materia": "Matemáticas"},
        UpdateExpression="SET estado = :e",
        ExpressionAttributeValues={":e": "FINALIZADA"}
    )

    matricula_nueva = matriculas.get_item(
        Key={"estudiante_id": "e1", "materia": "Matemáticas"},
    ).get("Item")
    print("Registro de matrícula después de actualizar:", matricula_nueva)

    # --- Calificación ---
    calificacion_antigua = calificaciones.get_item(
        Key={"calificacion_id": "c1_1"},
    ).get("Item")
    print("Registro de calificación antes de actualizar:", calificacion_antigua)

    calificaciones.update_item(
        Key={"calificacion_id": "c1_1"},
        UpdateExpression="SET nota = :n",
        ExpressionAttributeValues={":n": 10}
    )

    calificacion_nueva = calificaciones.get_item(
        Key={"calificacion_id": "c1_1"},
    ).get("Item")
    print("Registro de calificación después de actualizar:", calificacion_nueva)

    print("\nTodos los registros actualizados correctamente.\n")


def eliminar_registro():
    print("Eliminando registros de ejemplo...\n")

    estudiantes = dynamodb.Table("Estudiantes")
    matriculas = dynamodb.Table("Matriculas")
    calificaciones = dynamodb.Table("Calificaciones")

    # --- Estudiante ---
    estudiante = estudiantes.get_item(
        Key={"estudiante_id": "e3"},
        ConsistentRead=True
    ).get("Item")
    print("Registro de estudiante que se eliminará:", estudiante)
    estudiantes.delete_item(Key={"estudiante_id": "e3"})

    # --- Matrícula ---
    matricula = matriculas.get_item(
        Key={"estudiante_id": "e3", "materia": "Matemáticas"},
        ConsistentRead=True
    ).get("Item")
    print("Registro de matrícula que se eliminará:", matricula)
    matriculas.delete_item(Key={"estudiante_id": "e3", "materia": "Matemáticas"})

    # --- Calificación ---
    calificacion = calificaciones.get_item(
        Key={"calificacion_id": "c3_1"},
        ConsistentRead=True
    ).get("Item")
    print("Registro de calificación que se eliminará:", calificacion)
    calificaciones.delete_item(Key={"calificacion_id": "c3_1"})

    print("\nTodos los registros eliminados correctamente.\n")

def obtener_todos_los_registros():
    print("Obteniendo todos los registros de la tabla 'Estudiantes'...")
    estudiantes = dynamodb.Table("Estudiantes")
    resultados = estudiantes.scan()
    print(f"Total de estudiantes: {len(resultados['Items'])}")
    for r in resultados['Items']:
        print(r)

    print("\nObteniendo todos los registros de la tabla 'Matriculas'...")
    matriculas = dynamodb.Table("Matriculas")
    resultados = matriculas.scan()
    print(f"Total de matriculas: {len(resultados['Items'])}")
    for r in resultados['Items']:
        print(r)

    print("\nObteniendo todos los registros de la tabla 'Calificaciones'...")
    calificaciones = dynamodb.Table("Calificaciones")
    resultados = calificaciones.scan()
    print(f"Total de calificaciones: {len(resultados['Items'])}")
    for r in resultados['Items']:
        print(r)

    print("\nTodos los registros obtenidos.\n")


def scan_con_filtro():
    print("Obteniendo estudiantes cuyo curso sea '2º ESO'...")
    estudiantes = dynamodb.Table("Estudiantes")
    resultados = estudiantes.scan(
        FilterExpression=Attr("curso").eq("2º ESO"),
    )
    print(f"Se encontraron {len(resultados['Items'])} estudiantes en 2º ESO")
    for r in resultados['Items']:
        print(r)

    print("\nObteniendo matriculas activas...")
    matriculas = dynamodb.Table("Matriculas")
    resultados = matriculas.scan(
        FilterExpression=Attr("estado").eq("ACTIVA"),
    )
    print(f"Se encontraron {len(resultados['Items'])} matriculas activas")
    for r in resultados['Items']:
        print(r)

    print("\nObteniendo calificaciones de la materia 'Matemáticas' usando índice global...")
    calificaciones = dynamodb.Table("Calificaciones")

    # Usamos query sobre el índice global
    resultados = calificaciones.query(
        IndexName="materia-index",
        KeyConditionExpression=Key("materia").eq("Matemáticas")
)
    print(f"Se encontraron {len(resultados['Items'])} calificaciones de Matemáticas")
    for r in resultados['Items']:
        print(r)
        
    print("\nFiltrados obtenidos con éxito.\n")


def eliminacion_condicional():
    estudiantes = dynamodb.Table("Estudiantes")
    matriculas = dynamodb.Table("Matriculas")
    calificaciones = dynamodb.Table("Calificaciones")

    print("Eliminando estudiante e2 solo si su curso es '1º ESO'...")
    estudiante = estudiantes.get_item(
        Key={"estudiante_id": "e2"},
        ConsistentRead=True
    ).get("Item")
    if estudiante:
        print("Registro que se eliminará:", estudiante)
        estudiantes.delete_item(
            Key={"estudiante_id": "e2"},
            ConditionExpression=Attr("curso").eq("1º ESO")
        )
    else:
        print("Estudiante e2 no encontrado o no cumple condición.")

    print("\nEliminando matrícula de e4 en Matemáticas solo si está ACTIVA...")
    matricula = matriculas.get_item(
        Key={"estudiante_id": "e4", "materia": "Matemáticas"},
        ConsistentRead=True
    ).get("Item")
    if matricula:
        print("Registro que se eliminará:", matricula)
        matriculas.delete_item(
            Key={"estudiante_id": "e4", "materia": "Matemáticas"},
            ConditionExpression=Attr("estado").eq("ACTIVA")
        )
    else:
        print("Matrícula no encontrada o no cumple condición.")

    print("\nEliminando calificación c5_1 solo si la nota es menor a 6...")
    calificaciones = dynamodb.Table("Calificaciones")
    calificacion = calificaciones.get_item(
        Key={"calificacion_id": "c5_1"},
        ConsistentRead=True
    ).get("Item")

    if calificacion:
        print("Registro que se intentará eliminar:", calificacion)
        try:
            calificaciones.delete_item(
                Key={"calificacion_id": "c5_1"},
                ConditionExpression=Attr("nota").lt(6)
            )
            print("Calificación eliminada correctamente")
        except ClientError as e:
            if e.response['Error']['Code'] == "ConditionalCheckFailedException":
                print("No se pudo eliminar la calificación: la condición no se cumplió")
            else:
                raise

    print("\nEliminaciones condicionales completadas.\n")


def scan_varios_filtros():
    print("Buscando estudiantes en '2º ESO' y nombre contiene '3'...")
    estudiantes = dynamodb.Table("Estudiantes")
    resultados = estudiantes.scan(
        FilterExpression=Attr("curso").eq("2º ESO") & Attr("nombre").contains("1"),
        ConsistentRead=True
    )
    print(f"Se encontraron {len(resultados['Items'])} estudiantes que cumplen ambos filtros")
    for r in resultados['Items']:
        print(r)
    print("\nBuscando matriculas ACTIVAS de estudiantes e1, e2 o e3...")
    matriculas = dynamodb.Table("Matriculas")
    resultados = matriculas.scan(
        FilterExpression=Attr("estado").eq("ACTIVA") & Attr("estudiante_id").is_in(["e1", "e2", "e3"]),
        ConsistentRead=True
    )
    print(f"Se encontraron {len(resultados['Items'])} matriculas que cumplen ambos filtros")
    for r in resultados['Items']:
        print(r)

    print("\nBuscando calificaciones de Matemáticas con nota >= 8 usando índice global...")
    calificaciones = dynamodb.Table("Calificaciones")

    resultados = calificaciones.query(
        IndexName="materia-index",  # GSI
        KeyConditionExpression=Key("materia").eq("Matemáticas"),
        FilterExpression=Attr("nota").gte(8)
    )

    print(f"Se encontraron {len(resultados['Items'])} calificaciones que cumplen ambos filtros")
    for r in resultados['Items']:
        print(r)

    print("\nConsultas con múltiples filtros completadas.\n")


def partiql_statements():
    print("Ejecutando consultas PartiQL...\n")
    client = dynamodb.meta.client  # cliente para PartiQL

    # Obtener un estudiante
    print("\nConsulta PartiQL: Estudiante e1")
    resp = client.execute_statement(
        Statement="SELECT * FROM \"Estudiantes\" WHERE estudiante_id='e1'"
    )
    if resp['Items']:
        for item in resp['Items']:
            print("  ", item)
    else:
        print("  No se encontró el estudiante e1")

    # Obtener matriculas de e1
    print("\nConsulta PartiQL: Matrículas de e1")
    resp = client.execute_statement(
        Statement="SELECT * FROM \"Matriculas\" WHERE estudiante_id='e1'"
    )
    if resp['Items']:
        for item in resp['Items']:
            print("  ", item)
    else:
        print("  No se encontraron matrículas para e1")

    # Obtener calificaciones de Matemáticas
    print("\nConsulta PartiQL: Calificaciones de Matemáticas")
    resp = client.execute_statement(
        Statement="SELECT * FROM \"Calificaciones\" WHERE materia='Matemáticas'"
    )
    if resp['Items']:
        for item in resp['Items']:
            print("  ", item)
    else:
        print("  No se encontraron calificaciones de Matemáticas")

    print("\nTodas las consultas PartiQL ejecutadas con éxito.\n")

