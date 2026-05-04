import streamlit as st
import boto3
import os

# Configuración
BUCKET_NAME = "amzn-bucket-aco827"
s3 = boto3.client('s3')

st.set_page_config(page_title="S3 Manager", page_icon="☁️")
st.title("☁️ S3 File Manager")

# --- Barra Lateral: Subida de Archivos ---
st.sidebar.header("Subir Archivo")
uploaded_file = st.sidebar.file_uploader("Elige un archivo")

if st.sidebar.button("Subir a S3"):
    if uploaded_file is not None:
        try:
            # Guardar temporalmente para subir
            with open(uploaded_file.name, "wb") as f:
                f.write(uploaded_file.getbuffer())
            
            s3.upload_file(uploaded_file.name, BUCKET_NAME, uploaded_file.name)
            st.sidebar.success(f"✅ {uploaded_file.name} subido!")
            os.remove(uploaded_file.name) # Limpiar archivo temporal
        except Exception as e:
            st.sidebar.error(f"Error: {e}")
    else:
        st.sidebar.warning("Selecciona un archivo primero.")

# --- Panel Principal: Listado y Descarga ---
st.subheader("Archivos en el Bucket")

try:
    response = s3.list_objects_v2(Bucket=BUCKET_NAME)
    
    if 'Contents' in response:
        for obj in response['Contents']:
            col1, col2 = st.columns([3, 1])
            file_key = obj['Key']
            
            col1.write(f"📄 {file_key}")
            
            # Botón de descarga
            try:
                # Generar una URL temporal para descargar directamente
                url = s3.generate_presigned_url('get_object',
                                              Params={'Bucket': BUCKET_NAME, 'Key': file_key},
                                              ExpiresIn=3600)
                col2.markdown(f"[Descargar]({url})")
            except Exception:
                col2.write("Error URL")
    else:
        st.info("El bucket está vacío.")

except Exception as e:
    st.error(f"No se pudo conectar con S3: {e}")

if st.button("Actualizar Lista"):
    st.rerun()




    st.divider()
st.header("🖥️ Monitor de Instancias EC2")

if st.button("Actualizar Estado EC2"):
    ec2_resource = boto3.resource('ec2')
    instancias = list(ec2_resource.instances.all())
    
    if instancias:
        # Crear una tabla visual
        datos_tabla = []
        for i in instancias:
            estado = i.state['Name']
            # Emoji según el estado
            icon = "🟢" if estado == "running" else "🔴" if estado == "stopped" else "🟡"
            
            datos_tabla.append({
                "ID": i.id,
                "Estado": f"{icon} {estado}",
                "Tipo": i.instance_type,
                "IP Pública": i.public_ip_address if i.public_ip_address else "N/A"
            })
        
        st.table(datos_tabla)
    else:
        st.info("No hay instancias detectadas.")
