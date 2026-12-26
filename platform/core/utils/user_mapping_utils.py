import re

def safe_slice_string(val: str, slice_str: str) -> str:
    """
    ES:
    Aplica una notación de partición (slicing) estilo Python a una cadena de forma segura.
    Ejemplos de slice_str: ':8', '0:5', '1', '-1'
    
    EN:
    Applies Python-style slicing notation to a string safely.
    """
    if not val:
        return ""
        
    try:
        # Check if it's a simple index
        if ':' not in slice_str:
            idx = int(slice_str)
            if -len(val) <= idx < len(val):
                return val[idx]
            return ""
            
        # Parse start:stop
        parts = slice_str.split(':')
        start = int(parts[0]) if parts[0] else None
        stop = int(parts[1]) if len(parts) > 1 and parts[1] else None
        
        return val[start:stop]
    except (ValueError, TypeError, IndexError):
        return val

def generate_username_from_format(user, format_str: str) -> str:
    """
    ES:
    Genera un username sugerido a partir de un objeto User de RL Catalog basado en un formato.
    El formato soporta [nombre] y [apellido] con notación de partición opcional.
    Ejemplo: "[nombre][:1][apellido][:8]" -> primera letra del nombre + hasta 8 del apellido.
    
    EN:
    Generates a suggested username from a RL Catalog User object based on a format string.
    Supports [nombre] and [apellido] with optional slicing notation.
    """
    if not user or not format_str:
        return ""
        
    def replacer(match):
        field = match.group(1).lower()
        slice_modifier = match.group(2)
        
        val = ""
        if field == "nombre":
            val = user.first_name.lower().strip()
        elif field == "apellido":
            val = user.last_name.lower().strip()
            
        if slice_modifier:
            val = safe_slice_string(val, slice_modifier)
            
        return val

    # RegEx to match [nombre] or [apellido] optionally followed by slicing [slice]
    # Match examples: [nombre], [apellido], [nombre][:1], [apellido][0:8]
    pattern = r'\[(nombre|apellido)\](?:\[([:\-\d]+)\])?'
    
    # We do re.IGNORECASE to support [Nombre] or [APELLIDO]
    result = re.sub(pattern, replacer, format_str, flags=re.IGNORECASE)
    
    return result

def suggest_user_mapping(probe_users, rl_users, format_str: str):
    """
    ES:
    Dada una lista de usuarios del probe (strings) y una lista de usuarios de RL Catalog (objetos),
    retorna un diccionario mapeando probe_username -> user_id de RL Catalog,
    basado en el format_str suministrado.
    
    EN:
    Given a list of probe usernames and RL Catalog User objects, returns a dict mapping
    probe_username to RL Catalog user_id based on the format_str.
    """
    suggestions = {}
    
    # Pre-calcular el nombre de usuario esperado para cada usuario de RL Catalog
    # según la fórmula, para no reevaluarla por cada usuario del probe.
    rl_mappings = {}
    for user in rl_users:
        generated = generate_username_from_format(user, format_str)
        if generated:
            # En caso de colisiones, nos quedamos con el primero que aparece
            # o podríamos guardar una lista. Para simplificar, 1 a 1.
            if generated not in rl_mappings:
                rl_mappings[generated] = user.id
                
    for p_user in probe_users:
        username = p_user.probe_username.lower().strip()
        if username in rl_mappings:
            suggestions[p_user.probe_username] = rl_mappings[username]
            
    return suggestions

def suggest_local_user(probe_username: str):
    """
    ES:
    Intenta buscar un usuario local en RL Catalog que coincida exactamente con el probe_username
    (por username, o ignorando mayúsculas/minúsculas). Si lo encuentra, retorna el objeto User.
    
    EN:
    Attempts to find a local RL Catalog user that exactly matches the probe_username.
    """
    if not probe_username:
        return None
        
    from django.contrib.auth import get_user_model
    User = get_user_model()
    
    # Intento 1: match exacto por username
    user = User.objects.filter(username__iexact=probe_username).first()
    if user:
        return user
        
    # Intento 2: match por email
    user = User.objects.filter(email__iexact=probe_username).first()
    if user:
        return user
        
    return None
