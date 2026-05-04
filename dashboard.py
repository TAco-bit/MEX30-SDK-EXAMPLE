import streamlit as st
import boto3
import pandas as pd
import json
from datetime import datetime, timedelta, timezone

# --- Configuración de AWS y Página ---
REGION = "us-west-2" # Asegúrate de que coincida con tu lab de Vocareum
BUCKET_NAME = "amzn-bucket-aco827"

st.set_page_config(page_title="AWS Automation Hub", page_icon="☁️", layout="wide")
st.title("🛠️ AWS Automation & Management Suite")

# --- Funciones de Utilidad ---
def get_s3_client(): return boto3.client('s3')
def get_ec2_res(): return boto3.resource('ec2', region_name=REGION)
def get_iam_client(): return boto3.client('iam')
def get_lambda_client(): return boto3.client('lambda', region_name=REGION)

def serializar_fecha(obj):
    if isinstance(obj, datetime): return obj.strftime("%Y-%m-%d %H:%M")
    return str(obj)

# --- Interfaz de Pestañas ---
# Definimos las pestañas claramente
tab_s3, tab_ec2, tab_iam, tab_inv = st.tabs([
    "📂 Almacenamiento (S3)", 
    "🖥️ Cómputo (EC2)", 
    "👤 Accesos (IAM)", 
    "📋 Inventario Global"
])

# --- TAB 1: GESTIÓN DE S3 ---
with tab_s3:
    st.header("Gestión de S3")
    col_up, col_list = st.columns([1, 2])

    with col_up:
        st.subheader("Subir Archivo")
        u_file = st.file_uploader("Arrastra aquí", key="s3_up")
        if st.button("Subir a S3") and u_file:
            try:
                s3 = get_s3_client()
                s3.upload_fileobj(u_file, BUCKET_NAME, u_file.name)
                st.success(f"¡{u_file.name} subido con éxito!")
            except Exception as e:
                st.error(f"Error al subir: {e}")

    with col_list:
        st.subheader("Archivos y Limpieza")
        try:
            s3_res = boto3.resource('s3')
            bucket = s3_res.Bucket(BUCKET_NAME)
            
            fecha_limite = datetime.now(timezone.utc) - timedelta(days=30)
            archivos = []
            for obj in bucket.objects.all():
                es_antiguo = obj.last_modified < fecha_limite
                archivos.append({
                    "Key": obj.key,
                    "Tamaño (KB)": round(obj.size/1024, 2),
                    "Modificado": obj.last_modified.strftime("%Y-%m-%d"),
                    "Estado": "⚠️ Antiguo" if es_antiguo else "✅ Reciente"
                })
            
            if archivos:
                df_s3 = pd.DataFrame(archivos)
                st.dataframe(df_s3, use_container_width=True)
                if st.button("🧹 Ejecutar Limpieza (>30 días)"):
                    eliminados = 0
                    for obj in bucket.objects.all():
                        if obj.last_modified < fecha_limite:
                            obj.delete()
                            eliminados += 1
                    st.warning(f"Se eliminaron {eliminados} archivos antiguos.")
                    st.rerun()
            else:
                st.info("El bucket está vacío.")
        except Exception as e:
            st.error(f"Error al conectar con S3: {e}")

# --- TAB 2: MONITOR EC2 ---
with tab_ec2:
    st.header(f"Instancias EC2 en {REGION}")
    try:
        ec2 = get_ec2_res()
        instancias_data = []
        
        for i in ec2.instances.all():
            estado = i.state['Name']
            color = "🟢" if estado == "running" else "🔴" if estado == "stopped" else "🟡"
            instancias_data.append({
                "ID": i.id,
                "Estado": f"{color} {estado}",
                "Tipo": i.instance_type,
                "IP Pública": i.public_ip_address or "N/A"
            })
        
        if instancias_data:
            st.table(instancias_data)
        else:
            st.info("No se encontraron instancias activas.")
    except Exception as e:
        st.error(f"Error al listar EC2: {e}")

# --- TAB 3: GENERADOR IAM ---
with tab_iam:  # Corregido: Quitamos el operador := que causaba el SyntaxError
    st.header("Generador de Usuarios")
    with st.form("iam_form"):
        new_user = st.text_input("Nombre del nuevo usuario")
        policy = st.selectbox("Política", ["AmazonS3ReadOnlyAccess", "AmazonEC2ReadOnlyAccess"])
        submit = st.form_submit_button("Crear Usuario y Keys")
        
        if submit and new_user:
            iam = get_iam_client()
            try:
                iam.create_user(UserName=new_user)
                iam.attach_user_policy(UserName=new_user, PolicyArn=f"arn:aws:iam::aws:policy/{policy}")
                key_res = iam.create_access_key(UserName=new_user)['AccessKey']
                
                st.success(f"Usuario '{new_user}' creado con éxito.")
                st.code(f"Access Key: {key_res['AccessKeyId']}\nSecret Key: {key_res['SecretAccessKey']}")
                st.warning("⚠️ IMPORTANTE: Copia el Secret Key ahora. No se volverá a mostrar.")
            except Exception as e:
                st.error(f"Error al crear usuario: {e}")

# --- TAB 4: INVENTARIO JSON ---
with tab_inv:
    st.header("Inventario de Recursos")
    if st.button("🔍 Escanear y Generar Reporte"):
        with st.spinner("Escaneando cuenta AWS..."):
            try:
                inv = {
                    "fecha_reporte": datetime.now().isoformat(),
                    "S3": [b['Name'] for b in get_s3_client().list_buckets()['Buckets']],
                    "EC2": [i.id for i in get_ec2_res().instances.all()],
                    "Lambda": [f['FunctionName'] for f in get_lambda_client().list_functions()['Functions']]
                }
                
                with open("aws_inventory.json", "w") as f:
                    json.dump(inv, f, indent=4)
                
                st.success("Reporte generado con éxito.")
                
                c1, c2, c3 = st.columns(3)
                c1.metric("Buckets S3", len(inv["S3"]))
                c2.metric("Instancias EC2", len(inv["EC2"]))
                c3.metric("Funciones Lambda", len(inv["Lambda"]))
                
                st.subheader("Vista Previa JSON")
                st.json(inv)
            except Exception as e:
                st.error(f"Error durante el inventario: {e}")