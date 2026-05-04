import boto3
import json
from botocore.exceptions import ClientError

# --- Configuración ---
iam = boto3.client('iam')

def crear_nuevo_usuario(user_name):
    try:
        # 1. Crear el usuario
        print(f"👤 Creando usuario: {user_name}...")
        iam.create_user(UserName=user_name)
        
        # 2. Asignar una política (Ejemplo: AmazonS3ReadOnlyAccess)
        # Puedes cambiar el ARN por la política que necesites
        policy_arn = 'arn:aws:iam::aws:policy/AmazonS3ReadOnlyAccess'
        iam.attach_user_policy(
            UserName=user_name,
            PolicyArn=policy_arn
        )
        print(f"📜 Política '{policy_arn}' asignada.")

        # 3. Generar Access Keys
        response = iam.create_access_key(UserName=user_name)
        access_key = response['AccessKey']
        
        print("\n✅ Usuario creado exitosamente.")
        print("-" * 30)
        print(f"Access Key ID: {access_key['AccessKeyId']}")
        print(f"Secret Access Key: {access_key['SecretAccessKey']}")
        print("-" * 30)
        print("⚠️ GUARDA EL SECRET KEY AHORA. No podrás volver a verlo.")
        
        return access_key

    except ClientError as e:
        if e.response['Error']['Code'] == 'EntityAlreadyExists':
            print(f"❌ El usuario '{user_name}' ya existe.")
        else:
            print(f"❌ Error de AWS: {e}")

if __name__ == "__main__":
    nuevo_usuario = "usuario-auto-codespaces"
    crear_nuevo_usuario(nuevo_usuario)