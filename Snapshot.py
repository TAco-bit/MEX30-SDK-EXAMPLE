def crear_snapshots_ebs():
    ec2 = boto3.resource('ec2', region_name=REGION)
    volumenes = ec2.volumes.all()
    snapshots_creados = []

    for vol in volumenes:
        description = f"Backup automático de {vol.id} - {datetime.now().strftime('%Y-%m-%d')}"
        snapshot = vol.create_snapshot(Description=description)
        snapshots_creados.append(snapshot.id)
        
    return snapshots_creados