import boto3
from botocore.exceptions import ClientError
from dotenv import load_dotenv
import os

# Cargar variables de entorno
load_dotenv()


def conectarseDynamoDBCliente():
    sesion = boto3.session.Session(
        aws_access_key_id=os.getenv("ACCESS_KEY"),
        aws_secret_access_key=os.getenv("SECRET_KEY"),
        aws_session_token=os.getenv("SESSION_TOKEN"),
        region_name=os.getenv("REGION")
    )

    cliente_dynamodb = sesion.client('dynamodb')
    return cliente_dynamodb


def conectarseDynamoDBRecurso():
    sesion = boto3.session.Session(
        aws_access_key_id=os.getenv("ACCESS_KEY"),
        aws_secret_access_key=os.getenv("SECRET_KEY"),
        aws_session_token=os.getenv("SESSION_TOKEN"),
        region_name=os.getenv("REGION")
    )

    recurso_dynamodb = sesion.resource('dynamodb')
    return recurso_dynamodb