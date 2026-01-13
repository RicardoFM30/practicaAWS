from faker import Faker
import random
import mysql.connector
from dotenv import load_dotenv
import os

load_dotenv()
fake = Faker()

def crear_tablas(endpoint):

    # Configura la conexión a MySQL
    config = {
        "user": os.getenv("DB_USER"),
        "password": os.getenv("DB_PASSWORD"),
        "host": endpoint
    }

    DB_NAME = os.getenv("DB_NAME")

    # Definición de las tablas
    TABLES = {}

    TABLES['profesores'] = (
        "CREATE TABLE IF NOT EXISTS profesores ("
        " id INT AUTO_INCREMENT PRIMARY KEY,"
        " nombre VARCHAR(100) NOT NULL,"
        " departamento VARCHAR(100))"
    )

    TABLES['clases'] = (
        "CREATE TABLE IF NOT EXISTS clases ("
        " id INT AUTO_INCREMENT PRIMARY KEY,"
        " id_profesor INT,"
        " materia VARCHAR(100) NOT NULL,"
        " horario VARCHAR(50),"
        " FOREIGN KEY (id_profesor) REFERENCES profesores(id))"
    )

    TABLES['asistencia'] = (
        "CREATE TABLE IF NOT EXISTS asistencia ("
        " id INT AUTO_INCREMENT PRIMARY KEY,"
        " id_estudiante VARCHAR(10),"
        " id_clase INT,"
        " fecha DATE,"
        " presente BOOLEAN,"
        " FOREIGN KEY (id_clase) REFERENCES clases(id))"
    )

    TABLES['examenes'] = (
        "CREATE TABLE IF NOT EXISTS examenes ("
        " id INT AUTO_INCREMENT PRIMARY KEY,"
        " id_clase INT,"
        " fecha DATE,"
        " tipo VARCHAR(50),"
        " FOREIGN KEY (id_clase) REFERENCES clases(id))"
    )

    TABLES['resultados'] = (
        "CREATE TABLE IF NOT EXISTS resultados ("
        " id INT AUTO_INCREMENT PRIMARY KEY,"
        " id_examen INT,"
        " id_estudiante VARCHAR(10),"
        " nota DECIMAL(3,1),"
        " FOREIGN KEY (id_examen) REFERENCES examenes(id))"
    )

    TABLES['departamentos'] = (
        "CREATE TABLE IF NOT EXISTS departamentos ("
        " id INT AUTO_INCREMENT PRIMARY KEY,"
        " nombre VARCHAR(100) NOT NULL,"
        " jefe VARCHAR(100))"
    )

    TABLES['materiales'] = (
        "CREATE TABLE IF NOT EXISTS materiales ("
        " id INT AUTO_INCREMENT PRIMARY KEY,"
        " nombre VARCHAR(100),"
        " id_clase INT,"
        " FOREIGN KEY (id_clase) REFERENCES clases(id))"
    )

    # Conexión y creación
    cnx = mysql.connector.connect(**config)
    cursor = cnx.cursor()

    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
    cursor.execute(f"USE {DB_NAME}")

    for name, ddl in TABLES.items():
        print(f"Creando tabla {name}...")
        cursor.execute(ddl)

    print("Base de datos escolar y tablas RDS creadas correctamente.")

    cursor.close()
    cnx.close()

def rellenar_tablas(endpoint):

    config = {
        "user": os.getenv("DB_USER"),
        "password": os.getenv("DB_PASSWORD"),
        "host": endpoint,
        "database": os.getenv("DB_NAME")
    }

    cnx = mysql.connector.connect(**config)
    cursor = cnx.cursor()

    num_profesores=5
    num_clases=10
    num_estudiantes=20
    num_examenes=15

    # -------------------------------
    # Profesores
    # -------------------------------
    profesores_ids = []
    for _ in range(num_profesores):
        nombre = fake.name()
        departamento = fake.word().capitalize()
        cursor.execute(
            "INSERT INTO profesores (nombre, departamento) VALUES (%s, %s)",
            (nombre, departamento)
        )
        profesores_ids.append(cursor.lastrowid)

    # -------------------------------
    # Clases
    # -------------------------------
    clases_ids = []
    materias = ["Matemáticas", "Lengua", "Ciencias", "Historia", "Inglés"]
    for _ in range(num_clases):
        id_profesor = random.choice(profesores_ids)
        materia = random.choice(materias)
        horario = f"{random.randint(8,17)}:00 - {random.randint(9,18)}:00"
        cursor.execute(
            "INSERT INTO clases (id_profesor, materia, horario) VALUES (%s, %s, %s)",
            (id_profesor, materia, horario)
        )
        clases_ids.append(cursor.lastrowid)

    # -------------------------------
    # Departamentos
    # -------------------------------
    departamentos = ["Matemáticas", "Lengua", "Ciencias", "Historia", "Idiomas"]
    for dept in departamentos:
        jefe = fake.name()
        cursor.execute(
            "INSERT INTO departamentos (nombre, jefe) VALUES (%s, %s)",
            (dept, jefe)
        )

    # -------------------------------
    # Materiales
    # -------------------------------
    for clase_id in clases_ids:
        for _ in range(random.randint(1,3)):
            nombre = fake.word().capitalize()
            cursor.execute(
                "INSERT INTO materiales (nombre, id_clase) VALUES (%s, %s)",
                (nombre, clase_id)
            )

    # -------------------------------
    # Examenes
    # -------------------------------
    examenes_ids = []
    for _ in range(num_examenes):
        id_clase = random.choice(clases_ids)
        fecha = fake.date_this_year()
        tipo = random.choice(["Parcial", "Final", "Quiz"])
        cursor.execute(
            "INSERT INTO examenes (id_clase, fecha, tipo) VALUES (%s, %s, %s)",
            (id_clase, fecha, tipo)
        )
        examenes_ids.append(cursor.lastrowid)

    # -------------------------------
    # Resultados
    # -------------------------------
    for examen_id in examenes_ids:
        for i in range(1, num_estudiantes + 1):
            nota = round(random.uniform(1, 10), 1)
            cursor.execute(
                "INSERT INTO resultados (id_examen, id_estudiante, nota) VALUES (%s, %s, %s)",
                (examen_id, f"e{i}", nota)
            )

    # -------------------------------
    # Asistencia
    # -------------------------------
    for clase_id in clases_ids:
        for i in range(1, num_estudiantes + 1):
            fecha = fake.date_this_year()
            presente = random.choice([True, False])
            cursor.execute(
                "INSERT INTO asistencia (id_estudiante, id_clase, fecha, presente) VALUES (%s, %s, %s, %s)",
                (f"e{i}", clase_id, fecha, presente)
            )

    cnx.commit()
    print("Tablas rellenas con datos de ejemplo correctamente.")

    cursor.close()
    cnx.close()

def ejecutar_consultas(endpoint):
    DB_NAME = os.getenv("DB_NAME")

    # Configuración de conexión a la base de datos específica
    config = {
        "user": os.getenv("DB_USER"),
        "password": os.getenv("DB_PASSWORD"),
        "host": endpoint,
        "database": DB_NAME
    }

    # Conectar
    cnx = mysql.connector.connect(**config)
    cursor = cnx.cursor(dictionary=True)  # dictionary=True para que devuelva diccionarios

    print("\nEjecutando consultas de ejemplo en RDS...\n")

    # Consulta 1: Listar todos los profesores
    print("Consulta 1: Todos los profesores")
    cursor.execute("SELECT * FROM profesores")
    for row in cursor.fetchall():
        print(row)

    # Consulta 2: Listar todas las clases de un profesor con id=1
    print("\nConsulta 2: Clases del profesor con id=1")
    cursor.execute("SELECT * FROM clases WHERE id_profesor=1")
    for row in cursor.fetchall():
        print(row)

    # Consulta 3: Listar resultados de exámenes del estudiante e1
    print("\nConsulta 3: Resultados de exámenes del estudiante e1")
    cursor.execute("SELECT * FROM resultados WHERE id_estudiante='e1'")
    for row in cursor.fetchall():
        print(row)

    cursor.close()
    cnx.close()
    print("\nConsultas ejecutadas correctamente.")
