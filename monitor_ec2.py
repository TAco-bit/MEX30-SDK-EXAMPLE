import boto3
from botocore.exceptions import ClientError

def monitorear_instancias():
    try:
        # Definimos el servicio primero, luego la región
        ec2 = boto3.resource('ec2', region_name='us-west-2')

        print(f"\n{'ID de Instancia':<20} | {'Estado':<12} | {'Tipo':<12} | {'IP Pública':<15}")
        print("-" * 65)

        instancias = ec2.instances.all()
        
        conteo = 0
        for i in instancias:
            instancia_id = i.id
            estado = i.state['Name']
            tipo = i.instance_type
            ip_publica = i.public_ip_address if i.public_ip_address else "N/A"

            print(f"{instancia_id:<20} | {estado:<12} | {tipo:<12} | {ip_publica:<15}")
            conteo += 1
        
        if conteo == 0:
            print("No se encontraron instancias en la región us-west-2.")

    except ClientError as e:
        print(f"❌ Error de AWS: {e}")
    except Exception as e:
        print(f"❌ Ocurrió un error inesperado: {e}")

if __name__ == "__main__":
    monitorear_instancias()