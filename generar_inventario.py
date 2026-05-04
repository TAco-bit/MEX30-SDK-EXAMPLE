import boto3
import json
from datetime import datetime

def serializar_fecha(obj):
    """Función para convertir fechas de AWS a strings (necesario para JSON)"""
    if isinstance(obj, datetime):
        return obj.isoformat()
    raise TypeError("Tipo no serializable")

def generar_inventario():
    print("🔍 Iniciando escaneo de recursos AWS...")
    
    # Inicializar clientes
    # Cambia la región si tus recursos están en otra (ej. 'us-east-1')
    region = 'us-west-2'
    s3_client = boto3.client('s3')
    ec2_client = boto3.client('ec2', region_name=region)
    lambda_client = boto3.client('lambda', region_name=region)

    inventario = {
        "fecha_escaneo": datetime.now().isoformat(),
        "region_principal": region,
        "recursos": {
            "s3_buckets": [],
            "ec2_instances": [],
            "lambda_functions": []
        }
    }

    # --- 1. Escanear S3 ---
    try:
        buckets = s3_client.list_buckets()
        for b in buckets['Buckets']:
            inventario["recursos"]["s3_buckets"].append({
                "nombre": b['Name'],
                "creacion": b['CreationDate']
            })
    except Exception as e:
        print(f"❌ Error S3: {e}")

    # --- 2. Escanear EC2 ---
    try:
        instancias = ec2_client.describe_instances()
        for reserva in instancias['Reservations']:
            for i in reserva['Instances']:
                inventario["recursos"]["ec2_instances"].append({
                    "id": i['InstanceId'],
                    "tipo": i['InstanceType'],
                    "estado": i['State']['Name'],
                    "ip_publica": i.get('PublicIpAddress', 'N/A')
                })
    except Exception as e:
        print(f"❌ Error EC2: {e}")

    # --- 3. Escanear Lambda ---
    try:
        funciones = lambda_client.list_functions()
        for f in funciones['Functions']:
            inventario["recursos"]["lambda_functions"].append({
                "nombre": f['FunctionName'],
                "runtime": f['Runtime'],
                "ultima_modificacion": f['LastModified']
            })
    except Exception as e:
        print(f"❌ Error Lambda: {e}")

    # --- Guardar a archivo JSON ---
    nombre_archivo = "aws_inventory.json"
    with open(nombre_archivo, "w", encoding="utf-8") as f:
        json.dump(inventario, f, indent=4, default=serializar_fecha)
    
    print(f"\n✅ Inventario generado con éxito: {nombre_archivo}")

if __name__ == "__main__":
    generar_inventario()