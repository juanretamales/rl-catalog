import os
import re

file_ds = 'core/models/dataSourceAttachment.py'
file_art = 'core/models/artifactAttachment.py'

with open(file_ds, 'r', encoding='utf-8') as f:
    content_ds = f.read()

with open(file_art, 'r', encoding='utf-8') as f:
    content_art = f.read()

def update_docstring_ds(content):
    old_doc = r'    """\n    ES:\n    Representa un archivo adjunto o recurso documental asociado a un DataSource \(Enlace\)\..*?Represents a file or documentary resource attached to a DataSource\.\n    """'
    new_doc = '''    """
    ES:
    Representa una versión concreta de un adjunto lógico (familia de adjuntos) asociado a un DataSource.

    Una "familia lógica de adjuntos" es el recurso documental conceptual (ej. "Manual de operación",
    "Diccionario de datos"). La identidad de esta familia se forma por la combinación de:
        (datasource + attachment_code)

    Cada fila de este modelo representa una "versión del adjunto". Una versión se identifica de forma 
    única en la familia mediante:
        (datasource + attachment_code + version_number)

    Una versión referencia a un "contenido de la versión", que puede ser un archivo físico (`file`) o un 
    enlace externo (`external_url`). La fila no es solamente el archivo físico: es una versión documental 
    con identidad, propósito, metadata, estado y autoría.

    A diferencia de:
        - DataSource → representa el activo principal.
        - Archivo físico → es solo el contenido binario de una versión.
        
    Diferencias conceptuales:
        - `kind` vs `purpose`: `kind` es el formato técnico (ej. PDF, CSV), mientras que `purpose` es 
          la finalidad funcional (ej. documentation, evidence). Dos versiones pueden tener kind=pdf pero 
          distintos purposes.
        - `version_number` vs `version_label`: `version_number` es interno, numérico y marca la posición 
          en la familia. `version_label` es una etiqueta humana libre y opcional (ej. "2026-Q2").
        - `OBSOLETE` vs `DELETED`: `OBSOLETE` indica que la versión se conserva por trazabilidad pero existe 
          una más reciente o ya no se recomienda. `DELETED` es el borrado lógico del registro.

    Ejemplos de versiones de un mismo adjunto lógico:
        DataSource: Catálogo de clientes
        attachment_code: diccionario-datos
        version_number: 1
        version_label: 2025
        file: diccionario_clientes_2025.xlsx

        DataSource: Catálogo de clientes
        attachment_code: diccionario-datos
        version_number: 2
        version_label: 2026
        file: diccionario_clientes_2026.xlsx
    
    EN:
    Represents a specific version of a logical attachment (family of attachments) associated with a DataSource.
    """'''
    return re.sub(old_doc, new_doc, content, flags=re.DOTALL)

def update_docstring_art(content):
    old_doc = r'    """\n    ES:\n    Representa un archivo adjunto o recurso documental asociado a un Artifact \(Artefacto/Consumidor\)\..*?Represents a file or documentary resource attached to an Artifact\.\n    """'
    new_doc = '''    """
    ES:
    Representa una versión concreta de un adjunto lógico (familia de adjuntos) asociado a un Artifact.

    Una "familia lógica de adjuntos" es el recurso documental conceptual (ej. "Script de despliegue",
    "Configuración base"). La identidad de esta familia se forma por la combinación de:
        (artifact + attachment_code)

    Cada fila de este modelo representa una "versión del adjunto". Una versión se identifica de forma 
    única en la familia mediante:
        (artifact + attachment_code + version_number)

    Una versión referencia a un "contenido de la versión", que puede ser un archivo físico (`file`) o un 
    enlace externo (`external_url`). La fila no es solamente el archivo físico: es una versión documental 
    con identidad, propósito, metadata, estado y autoría.

    A diferencia de:
        - Artifact → representa el activo principal.
        - Archivo físico → es solo el contenido binario de una versión.
        
    Diferencias conceptuales:
        - `kind` vs `purpose`: `kind` es el formato técnico (ej. python, json), mientras que `purpose` es 
          la finalidad funcional (ej. script, config). Dos versiones pueden tener kind=txt pero 
          distintos purposes.
        - `version_number` vs `version_label`: `version_number` es interno, numérico y marca la posición 
          en la familia. `version_label` es una etiqueta humana libre y opcional (ej. "v2.1").
        - `OBSOLETE` vs `DELETED`: `OBSOLETE` indica que la versión se conserva por trazabilidad pero existe 
          una más reciente o ya no se recomienda. `DELETED` es el borrado lógico del registro.

    Ejemplos de versiones de un mismo adjunto lógico:
        Artifact: Pipeline de conciliación
        attachment_code: script-despliegue
        version_number: 1
        file: deploy_v1.py

        Artifact: Pipeline de conciliación
        attachment_code: script-despliegue
        version_number: 2
        file: deploy_v2.py
    
    EN:
    Represents a specific version of a logical attachment (family of attachments) associated with an Artifact.
    """'''
    return re.sub(old_doc, new_doc, content, flags=re.DOTALL)

def update_fields(content, is_ds=True):
    parent = 'DataSource' if is_ds else 'Artifact'
    
    c = content
    c = re.sub(r'help_text=["\'].*?asociado este adjunto\.["\']', f'help_text="Identifica el activo del catálogo al cual pertenece la familia documental. El attachment_code solo tiene significado dentro de su padre."', c)

    c = re.sub(r'help_text=\(\s*["\']Formato t.cnico del adjunto.*?["\']\s*\)', 
               f'help_text=(\n            "Representa el formato o mecanismo técnico del contenido (ej. PDF, CSV, Excel, Markdown, imagen, URL). "\n            "No expresa la finalidad de negocio y debe diferenciarse de purpose."\n        )', c, flags=re.DOTALL)
               
    c = re.sub(r'help_text=\(\s*["\']Prop.sito funcional del adjunto.*?["\']\s*\)',
               f'help_text=(\n            "Representa la finalidad funcional del recurso (ej. documentation, evidence, sample, contract). "\n            "Dos adjuntos del mismo kind pueden tener propósitos distintos."\n        )', c, flags=re.DOTALL)

    c = re.sub(r'help_text=\(\s*["\']Archivo f.sico asociado al.*?["\']\s*\)',
               f'help_text=(\n            "Contiene el archivo físico administrado por el storage configurado. Pertenece a esta versión concreta "\n            "y no representa a la familia completa. Puede estar vacío cuando la versión se representa mediante external_url. "\n            "Reemplazarlo puede alterar la trazabilidad."\n        )', c, flags=re.DOTALL)

    c = re.sub(r'help_text=\(\s*["\']Enlace externo asociado al.*?["\']\s*\)',
               f'help_text=(\n            "Representa contenido externo no almacenado por RL Catalog. Pertenece a una versión concreta "\n            "y puede apuntar a documentación, repositorios u otros sistemas. No es el identificador "\n            "del adjunto lógico y puede cambiar o dejar de estar disponible."\n        )', c, flags=re.DOTALL)

    c = re.sub(r'help_text=["\']Identidad estable del attachment dentro del.*?["\']',
               f'help_text=(\n            "Identificador estable de la familia lógica de adjuntos dentro del {parent} padre. "\n            "Todas las versiones del mismo recurso deben compartir este código. No identifica una "\n            "versión concreta ni necesariamente coincide con el nombre del archivo. "\n            "Ejemplo: \'manual-operacion\' (compartido por version_number 1, 2 y 3)."\n        )', c)

    c = re.sub(r'help_text=["\']Versi.n incremental interna administrada por el sistema\.["\']',
               f'help_text=(\n            "Número interno y positivo que identifica la posición de una versión dentro de la familia lógica definida por attachment_code. "\n            "Comienza en 1, pretende ser incremental y es administrado por el sistema. Se interpreta junto con el padre y attachment_code."\n        )', c)

    c = re.sub(r'help_text=["\']Versi.n visible definida por el usuario.*?["\']',
               f'help_text=(\n            "Etiqueta humana, libre y opcional (ej. \'v1\', \'2.1.0\', \'2026-Q2\', \'Edición aprobada\'). "\n            "No determina el orden, no reemplaza a version_number, puede repetirse y no participa en la unicidad lógica."\n        )', c)

    c = re.sub(r'help_text=\(\s*["\']T.tulo legible del adjunto.*?["\']\s*\)',
               f'help_text=(\n            "Nombre legible del recurso o versión presentado al usuario. Puede ser distinto del original_name y del attachment_code."\n        )', c, flags=re.DOTALL)

    c = re.sub(r'help_text=\(\s*["\']Descripci.n del contenido y prop.sito del adjunto.*?["\']\s*\)',
               f'help_text=(\n            "Describe el contenido, alcance o contexto de la versión registrada. Puede variar entre versiones."\n        )', c, flags=re.DOTALL)

    c = re.sub(r'help_text=\(\s*["\']Nombre original del archivo al momento.*?["\']\s*\)',
               f'help_text=(\n            "Conserva el nombre informado por el archivo al momento de cargar esta versión. "\n            "Es metadata histórica, no es el nombre definitivo en storage, no identifica la familia y puede repetirse. "\n            "Se completa automáticamente cuando existe file."\n        )', c, flags=re.DOTALL)

    c = re.sub(r'help_text=\(\s*["\']Tama.o del archivo en bytes.*?["\']\s*\)',
               f'help_text=(\n            "Corresponde al tamaño del archivo de esta versión en bytes. Se obtiene desde file, puede ser null para URLs "\n            "y es metadata técnica. No debe tratarse como valor funcional. El modelo intenta calcularlo en save()."\n        )', c, flags=re.DOTALL)

    c = re.sub(r'help_text=\(\s*["\']Hash SHA-256 del archivo.*?["\']\s*\)',
               f'help_text=(\n            "Huella criptográfica del contenido binario de una versión. Sirve para verificar integridad, comparar y detectar duplicados. "\n            "No identifica a la familia y dos versiones pueden compartir hash. URLs normalmente no disponen de hash. El modelo intenta calcularlo en save()."\n        )', c, flags=re.DOTALL)

    c = re.sub(r'help_text=["\']Usuario que carg. o registr. el adjunto\.["\']',
               f'help_text="Identifica al usuario que registró esta versión concreta en el sistema."', c)

    c = re.sub(r'help_text=["\']Fecha de creaci.n o registro del adjunto\.["\']',
               f'help_text="Indica cuándo se creó el registro de esta versión en RL Catalog."', c)

    c = re.sub(r'help_text=\(\s*["\']Estado actual del adjunto.*?["\']\s*\)',
               f'help_text=(\n            "Estado correspondiente a esta versión concreta. "\n            "ACTIVE: disponible y utilizable. "\n            "DISABLED: se conserva pero se oculta temporalmente en vistas normales. "\n            "OBSOLETE: se conserva por trazabilidad pero hay una más reciente o no recomendada. "\n            "DELETED: borrado lógico del registro (la fila y el archivo físico permanecen almacenados)."\n        )', c, flags=re.DOTALL)

    return c

def update_design_notes(content):
    old_notes_match = re.search(r'    """\n    =========================\n    NOTAS DE DISEÑO IMPORTANTES.*=========================\n    """', content, flags=re.DOTALL | re.IGNORECASE)
    
    new_notes = '''    """
    =========================
    NOTAS DE DISEÑO IMPORTANTES
    =========================

    INVARIANTES IMPLEMENTADAS:
    - Debe existir file o external_url.
    - kind=URL requiere external_url.
    - Un tipo distinto de URL normalmente requiere archivo según la validación actual.
    - Si falta attachment_code, el modelo intenta generarlo a partir del título, archivo original o un UUID seguro.
    - Se valida mediante consulta en clean() que no exista otra versión no eliminada con el mismo padre, código y número.
    - save() llama siempre a full_clean().
    - Cuando existe archivo, se intenta calcular y autocompletar original_name, size_bytes y sha256 (las excepciones se silencian).

    CONVENCIONES ACTUALES (NO GARANTIZADAS COMPLETAMENTE):
    - Las versiones de una familia lógica deberían compartir attachment_code.
    - version_number debería incrementarse secuencialmente (actualmente la API permite saltos o inyecciones arbitrarias).
    - Una nueva versión puede volver obsoleta una anterior, dependiendo del flujo utilizado (Panel sí, API no).
    - El binario (file) de una versión ya publicada idealmente no debería reemplazarse mediante actualizaciones directas (falta restricción a nivel API/servicio).

    AMBIGÜEDADES:
    - Título y Descripción: Actualmente se almacenan por fila (por versión), por lo que pueden variar. No está resuelto si el título pertenece conceptualmente a toda la familia o si está bien que cada versión lo altere.
    - El modelo permite múltiples versiones en estado ACTIVE.
    - Cambiar el file o external_url en una edición (PUT/PATCH) está permitido en el código base actual, lo que podría violar la trazabilidad si no se controla por servicio.
    - En caso de estado DELETED, ¿la versión debiese ser excluida siempre de la validación de unicidad o bloqueada permanentemente?
    - ¿El archivo de storage debe conservarse siempre al pasar a DELETED?
    =========================
    """'''
    
    if old_notes_match:
        return content.replace(old_notes_match.group(0), new_notes)
    else:
        return content + "\n" + new_notes

c_ds = update_docstring_ds(content_ds)
c_ds = update_fields(c_ds, is_ds=True)
c_ds = update_design_notes(c_ds)

c_art = update_docstring_art(content_art)
c_art = update_fields(c_art, is_ds=False)
c_art = update_design_notes(c_art)

with open(file_ds, 'w', encoding='utf-8') as f:
    f.write(c_ds)

with open(file_art, 'w', encoding='utf-8') as f:
    f.write(c_art)

print('Updated both files.')
