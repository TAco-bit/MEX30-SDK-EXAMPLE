import boto3
from datetime import datetime

# --- Configuración ---
NAMESPACE = "MiSistemaAutomatizado" # Nombre del grupo de métricas en CloudWatch
cloudwatch = boto3.client('cloudwatch', region_name='us-west-2')

def enviar_metrica_archivos(conteo_archivos, nombre_operacion="Backup"):
    """
    Envía el conteo de archivos procesados a CloudWatch
    """
    try:
        cloudwatch.put_metric_data(
            Namespace=NAMESPACE,
            MetricData=[
                {
                    'MetricName': 'ArchivosProcesados',
                    'Dimensions': [
                        {
                            'Name': 'TipoOperacion',
                            'Value': nombre_operacion
                        },
                    ],
                    'Value': float(conteo_archivos),
                    'Unit': 'Count'
                },
            ]
        )
        print(f"📊 Métrica enviada a CloudWatch: {conteo_archivos} archivos en {nombre_operacion}")
    except Exception as e:
        print(f"❌ Error al enviar métrica: {e}")

if __name__ == "__main__":
    # Prueba manual: enviamos que procesamos 15 archivos
    enviar_metrica_archivos(15, "LimpiezaS3")