import boto3
from datetime import datetime, timedelta, timezone
from botocore.exceptions import ClientError

# --- Configuración ---
BUCKET_NAME = "amzn-bucket-aco827"
DIAS_LIMITE = 30 

def limpiar_bucket_antiguo():
    s3 = boto3.resource('s3')
    bucket = s3.Bucket(BUCKET_NAME)
    
    # Calculamos la fecha límite (Hoy - 30 días)
    # Usamos timezone.utc porque las fechas de S3 vienen en UTC
    fecha_limite = datetime.now(timezone.utc) - timedelta(days=DIAS_LIMITE)
    
    print(f"🧹 Buscando archivos anteriores al: {fecha_limite.strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    objetos_eliminados = 0
    
    try:
        for obj in bucket.objects.all():
            # obj.last_modified ya es un objeto datetime en UTC
            if obj.last_modified < fecha_limite:
                print(f"🗑️  Eliminando: {obj.key} (Modificado el: {obj.last_modified.strftime('%Y-%m-%d')})")
                obj.delete()
                objetos_eliminados += 1
            else:
                print(f"✅ Manteniendo: {obj.key} (Reciente)")

        if objetos_eliminados == 0:
            print("\n✨ No se encontraron archivos antiguos para eliminar.")
        else:
            print(f"\n✅ Limpieza completada. Se eliminaron {objetos_eliminados} objetos.")

    except ClientError as e:
        print(f"❌ Error de AWS: {e}")

if __name__ == "__main__":
    limpiar_bucket_antiguo()