import boto3
import os
from datetime import datetime
from botocore.exceptions import ClientError

# --- Configuración ---
BUCKET_NAME = "amzn-bucket-aco827"
CARPETA_LOCAL = "./mis_documentos"  # La carpeta que quieres respaldar
s3 = boto3.client('s3')

def ejecutar_backup():
    # 1. Generar el nombre de la carpeta con la fecha actual (ej: 2024-05-20)
    fecha_hoy = datetime.now().strftime("%Y-%m-%d")
    
    print(f"🚀 Iniciando backup de '{CARPETA_LOCAL}' hacia '{BUCKET_NAME}/{fecha_hoy}/'")

    # 2. Verificar si la carpeta local existe
    if not os.path.exists(CARPETA_LOCAL):
        print(f"❌ Error: La carpeta local '{CARPETA_LOCAL}' no existe.")
        return

    # 3. Escanear y subir archivos
    conteo = 0
    for raiz, directorios, archivos in os.walk(CARPETA_LOCAL):
        for nombre_archivo in archivos:
            # Ruta completa del archivo local
            ruta_completa = os.path.join(raiz, nombre_archivo)
            
            # Generar la ruta de destino en S3 (Estructura: fecha/nombre_archivo)
            # Nota: Si hay subcarpetas, esto las mantiene
            ruta_relativa = os.path.relpath(ruta_completa, CARPETA_LOCAL)
            destino_s3 = f"backups/{fecha_hoy}/{ruta_relativa}"

            try:
                s3.upload_file(ruta_completa, BUCKET_NAME, destino_s3)
                print(f"  ✅ Subido: {ruta_relativa}")
                conteo += 1
            except ClientError as e:
                print(f"  ❌ Error al subir {nombre_archivo}: {e}")

    print(f"\n✨ Backup finalizado. Se subieron {conteo} archivos.")

if __name__ == "__main__":
    # Crear carpeta de prueba si no existe para que puedas testearlo
    if not os.path.exists(CARPETA_LOCAL):
        os.makedirs(CARPETA_LOCAL)
        with open(f"{CARPETA_LOCAL}/archivo1.txt", "w") as f: f.write("Contenido 1")
        with open(f"{CARPETA_LOCAL}/archivo2.log", "w") as f: f.write("Log de sistema")

    ejecutar_backup()