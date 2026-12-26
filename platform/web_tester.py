import requests
import sys

def run_tests(base_url="http://localhost:8000"):
    print(f"Iniciando Web Scraper Tester contra {base_url}...\n")
    
    # Usamos una sesión para mantener las cookies (CSRF, sessionid) automáticamente
    session = requests.Session()
    
    # 1. Verificar si el sitio está arriba y obtener el CSRF Token
    print("1. Probando acceso al home y obteniendo CSRF Token...")
    try:
        response = session.get(f"{base_url}/")
        if response.status_code != 200:
            print(f"Error: El sitio devolvió HTTP {response.status_code}")
            return False
            
        if 'csrftoken' not in session.cookies:
            print("Advertencia: No se recibió csrftoken en las cookies iniciales.")
        else:
            print("OK - CSRF Token obtenido correctamente.")
            
    except requests.exceptions.ConnectionError:
        print(f"Error crítico: No se pudo conectar a {base_url}. ¿Está corriendo el servidor de Django?")
        return False

    # 2. Testear endpoints públicos
    public_endpoints = [
        "/",
        "/accounts/login/"
    ]
    
    for endpoint in public_endpoints:
        url = f"{base_url}{endpoint}"
        print(f"2. Probando Endpoint Público: {endpoint}")
        res = session.get(url)
        if res.status_code == 200:
            print(f"OK ({res.status_code}) en {endpoint}")
        else:
            print(f"Fallo ({res.status_code}) en {endpoint}")
            
    # 3. Intentar Login (Simulación)
    print("\n3. Intentando Login como admin...")
    login_url = f"{base_url}/accounts/login/"
    # Asegurarnos de tener el token CSRF para el POST
    session.get(login_url) 
    csrftoken = session.cookies.get('csrftoken', '')
    
    login_data = {
        'csrfmiddlewaretoken': csrftoken,
        'username': 'admin',
        'password': '123'  # Cambia esto a tu contraseña de admin de desarrollo
    }
    
    # Nota: Si estás usando Django 5.x+ o DRF, verifica qué headers adicionales requiere
    headers = {'Referer': login_url}
    
    res = session.post(login_url, data=login_data, headers=headers)
    
    # Usualmente Django redirige (302) o responde 200 al hacer login
    if 'sessionid' in session.cookies:
        print("OK - Login aparentemente exitoso (se detectó sessionid en las cookies).")
        
        # 4. Probar Rutas Protegidas (Panel)
        protected_endpoints = [
            "/panel/",
            "/panel/datasources/",
        ]
        print("\n4. Probando Rutas Protegidas...")
        for endpoint in protected_endpoints:
            url = f"{base_url}{endpoint}"
            res = session.get(url)
            if res.status_code == 200:
                print(f"OK - Éxito en la ruta protegida: {endpoint}")
            elif res.status_code == 302:
                print(f"Redirección en {endpoint} - ¿Aún requiere más permisos o Auth?")
            else:
                print(f"Fallo ({res.status_code}) en {endpoint}")
    else:
        print("Fallo - Login fallido (no se detectó sessionid) o credenciales incorrectas.")

    print("\nPruebas Web (Scraping) completadas.")
    return True

if __name__ == "__main__":
    url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"
    run_tests(url)
