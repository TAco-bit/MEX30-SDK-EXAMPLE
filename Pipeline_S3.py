def pipeline_procesamiento(archivo_origen, bucket_destino):
    s3 = boto3.client('s3')
    
    # 1. Leer contenido
    obj = s3.get_object(Bucket=BUCKET_NAME, Key=archivo_origen)
    contenido = obj['Body'].read().decode('utf-8')
    
    # 2. Procesar (Contar líneas y palabras)
    lineas = len(contenido.splitlines())
    palabras = len(contenido.split())
    resultado = {
        "archivo_original": archivo_origen,
        "total_lineas": lineas,
        "total_palabras": palabras,
        "fecha_procesamiento": datetime.now().isoformat()
    }
    
    # 3. Guardar resultado en otro bucket (o el mismo con prefijo)
    nombre_resultado = f"resultados/res_{archivo_origen}.json"
    s3.put_object(
        Bucket=bucket_destino,
        Key=nombre_resultado,
        Body=json.dumps(resultado, indent=4)
    )
    return nombre_resultado