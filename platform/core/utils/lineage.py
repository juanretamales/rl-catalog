import random
from core.models import DataSource, Artifact, DataSourceRelation
from core.utils.datasource_visibility import filter_visible_datasources

def get_global_lineage_graph(user):
    """
    Genera el grafo de linaje global interconectando todos los DataSources y Artifacts.
    Retorna un diccionario con 'nodes' y 'edges'.
    """
    visible_ds_qs = filter_visible_datasources(DataSource.objects.all(), user)
    visible_ds_map = {str(ds.code): ds for ds in visible_ds_qs.select_related('data_source_type')}
    
    artifacts = Artifact.objects.filter(status=Artifact.Status.CREATED).prefetch_related('inputs', 'outputs')
    relations = DataSourceRelation.objects.all().select_related('from_datasource', 'to_datasource')
    
    nodes = {}
    edges = []
    
    for code, ds in visible_ds_map.items():
        nodes[f"ds-{code}"] = {
            "id": f"ds-{code}",
            "type": "default",
            "label": ds.name,
            "data": {
                "label": ds.name, 
                "type": ds.data_source_type.name if ds.data_source_type else "Source",
                "is_datasource": True
            },
            "position": {"x": random.randint(0, 800), "y": random.randint(0, 600)},
        }
        
    for art in artifacts:
        nodes[f"art-{art.id}"] = {
            "id": f"art-{art.id}",
            "type": "default",
            "label": art.name,
            "data": {
                "label": art.name, 
                "type": art.get_artifact_type_display(),
                "is_artifact": True
            },
            "position": {"x": random.randint(0, 800), "y": random.randint(0, 600)},
        }
        
        for ds_in in art.inputs.all():
            if str(ds_in.code) in visible_ds_map:
                edges.append({
                    "id": f"edge-in-{art.id}-{ds_in.id}",
                    "source": f"ds-{ds_in.code}",
                    "target": f"art-{art.id}",
                    "label": "Input",
                    "animated": True,
                })
                
        for ds_out in art.outputs.all():
            if str(ds_out.code) in visible_ds_map:
                edges.append({
                    "id": f"edge-out-{art.id}-{ds_out.id}",
                    "source": f"art-{art.id}",
                    "target": f"ds-{ds_out.code}",
                    "label": "Output",
                    "animated": True,
                })
                
    for rel in relations:
        from_code = str(rel.from_datasource.code)
        to_code = str(rel.to_datasource.code)
        if from_code in visible_ds_map and to_code in visible_ds_map:
            edges.append({
                "id": f"edge-ds-{rel.id}",
                "source": f"ds-{from_code}",
                "target": f"ds-{to_code}",
                "label": rel.get_relation_type_display(),
                "animated": True,
            })
            
    return {
        "nodes": list(nodes.values()),
        "edges": edges
    }

def get_local_lineage_graph(datasource):
    """
    Genera el grafo de linaje local para un DataSource específico.
    Retorna un diccionario con 'nodes' y 'edges'.
    """
    relations = DataSourceRelation.objects.filter(
        from_datasource=datasource
    ) | DataSourceRelation.objects.filter(
        to_datasource=datasource
    )
    relations = relations.select_related("from_datasource", "to_datasource")
    
    nodes = {}
    edges = []
    
    nodes[str(datasource.code)] = {
        "id": str(datasource.code),
        "type": "default",
        "label": datasource.name,
        "data": {"label": datasource.name, "is_center": True, "type": datasource.data_source_type.name if datasource.data_source_type else "Source"},
        "position": {"x": 250, "y": 200},
    }
    
    x_in = 50
    y_in = 50
    x_out = 450
    y_out = 50
    
    for rel in relations:
        from_ds = rel.from_datasource
        to_ds = rel.to_datasource
        
        if str(from_ds.code) not in nodes:
            nodes[str(from_ds.code)] = {
                "id": str(from_ds.code),
                "type": "default",
                "label": from_ds.name,
                "data": {"label": from_ds.name, "is_center": False, "type": from_ds.data_source_type.name if from_ds.data_source_type else "Source"},
                "position": {"x": x_in, "y": y_in},
            }
            y_in += 100
            
        if str(to_ds.code) not in nodes:
            nodes[str(to_ds.code)] = {
                "id": str(to_ds.code),
                "type": "default",
                "label": to_ds.name,
                "data": {"label": to_ds.name, "is_center": False, "type": to_ds.data_source_type.name if to_ds.data_source_type else "Source"},
                "position": {"x": x_out, "y": y_out},
            }
            y_out += 100
            
        edges.append({
            "id": f"edge-{rel.id}",
            "source": str(from_ds.code),
            "target": str(to_ds.code),
            "label": rel.get_relation_type_display(),
            "animated": True,
        })
        
    return {
        "nodes": list(nodes.values()),
        "edges": edges
    }
