import boto3
import os
from botocore.exceptions import ClientError

# --- Configuración ---
BUCKET_NAME = "amzn-bucket-aco827"
s3 = boto3.client('s3')

def subir_archivo(nombre_archivo_local, nombre_s3=None):
    """Sube un archivo al bucket amzn-bucket-aco827"""
    # Si no se define nombre en S3, usa el nombre original del archivo
    destino = nombre_s3 if nombre_s3 else nombre_archivo_local
    try:
        s3.upload_file(nombre_archivo_local, BUCKET_NAME, destino)
        print(f"✅ Subida exitosa: {nombre_archivo_local} -> {destino}")
    except FileNotFoundError:
        print("❌ Error: No se encontró el archivo local.")
    except ClientError as e:
        print(f"❌ Error de AWS: {e}")

def listar_archivos():
    """Lista los objetos dentro del bucket"""
    print(f"\n--- Contenido de {BUCKET_NAME} ---")
    try:
        response = s3.list_objects_v2(Bucket=BUCKET_NAME)
        if 'Contents' in response:
            for obj in response['Contents']:
                print(f"📄 {obj['Key']} | Tamaño: {obj['Size']} bytes")
        else:
            print("El bucket está vacío.")
    except ClientError as e:
        print(f"❌ Error al listar: {e}")

def descargar_archivo(nombre_s3, destino_local):
    """Descarga un archivo desde el bucket"""
    try:
        s3.download_file(BUCKET_NAME, nombre_s3, destino_local)
        print(f"✅ Descarga exitosa: {nombre_s3} guardado como {destino_local}")
    except ClientError as e:
        print(f"❌ Error al descargar: {e}")

# --- Pruebas Interactivas ---

# 1. Crear un archivo de prueba rápido en Codespaces
with open("prueba_s3.txt", "w") as f:
    f.write("Hola AWS desde GitHub Codespaces!")

# 2. Ejecutar acciones
subir_archivo("prueba_s3.txt", "mi_archivo_remoto.txt")
listar_archivos()
descargar_archivo("mi_archivo_remoto.txt", "archivo_recuperado.txt")