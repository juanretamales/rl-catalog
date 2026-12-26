# Configuración e Integración de RL Probe

RL Probe es un agente ligero e independiente (desarrollado en Go) que se instala cerca de las fuentes de datos (ej. bases de datos) para proveer metadatos de forma segura a RL Catalog, sin que la plataforma necesite acceso directo a las credenciales o redes internas de la base de datos.

Este documento explica cómo configurar la plataforma para comunicarse exitosamente con un RL Probe.

---

## 1. Configuración de Secretos (Variables de Entorno)

Por razones de seguridad, las credenciales criptográficas que la plataforma utiliza para firmar las peticiones hacia los Probes **no se guardan en la base de datos**, sino que deben ser inyectadas a través de variables de entorno.

En el archivo `.env` de RL Catalog, debes configurar la variable `RL_PROBE_SECRETS` como un diccionario JSON, donde la llave es el `probe_id` y el valor es el secreto compartido (HMAC-SHA256).

**Ejemplo en `.env`:**
```env
RL_PROBE_SECRETS={"mi-probe-principal": "mi-secreto-super-seguro-123"}
```

> **Nota:** Actualmente, el cliente de RL Catalog (`core/utils/probe_client.py`) utiliza firmas criptográficas HMAC-SHA256. Por lo tanto, asegúrate de que tu RL Probe esté configurado utilizando el algoritmo `hmac-sha256` con el mismo secreto.

---

## 2. Configuración en el Lado del Probe (`config.yaml`)

En el servidor donde se ejecuta el Probe, su archivo `config.yaml` debe tener una configuración de seguridad compatible, declarando el mismo `id` de llave y asegurando que espera firmas HMAC.

Ejemplo parcial de `config.yaml` del probe:
```yaml
probe:
  id: "mi-probe-principal"

security:
  allowed_sources:
    - "10.0.0.5/32" # IP de la máquina de RL Catalog
  authentication:
    keys:
      - id: "key-hmac-v1"
        algorithm: "hmac-sha256"
        secret_env: "RL_SECRET" # El probe leerá su secreto de la variable local RL_SECRET
```
*En el servidor del probe, la variable `RL_SECRET` deberá valer `"mi-secreto-super-seguro-123"` para coincidir con la plataforma.*

---

## 3. Registro del Probe en RL Catalog

Una vez que el secreto está en el `.env` de la plataforma y el Probe está ejecutándose:

1. Ingresa a RL Catalog con un usuario Administrador o Staff.
2. Ve al panel operativo operativo y navega a la sección **RL Probes** (`/panel/probenodes/`).
3. Haz clic en **Nuevo Probe**.
4. Completa el formulario con los datos correspondientes:
   - **Código:** Un identificador interno para la plataforma (ej. `probe-finanzas-01`).
   - **Nombre:** Nombre legible (ej. `Probe Base de Datos Finanzas`).
   - **Base URL:** La URL y puerto donde el probe atiende (ej. `http://10.0.0.15:8080`).
   - **Probe ID:** Debe coincidir exactamente con el ID definido en el `config.yaml` del probe (ej. `mi-probe-principal`).
   - **Key ID:** Debe coincidir exactamente con el ID de la llave en el `config.yaml` (ej. `key-hmac-v1`).
   - **Estado:** Activo.
5. Haz clic en **Guardar**.

### Validación de Conectividad (Health Check)
Al momento de intentar guardar el registro, RL Catalog intentará contactar automáticamente la ruta `/v1/health/ready` de la URL Base que ingresaste.
- Si el probe está accesible y responde correctamente, el registro se guardará con éxito.
- Si la conexión falla (timeout, conexión rechazada, etc.), la plataforma bloqueará el guardado y te mostrará el error en pantalla.

### Monitoreo
Desde la lista de Probes, puedes utilizar el botón **Validar Health** (ícono de pulso cardíaco) para ejecutar una prueba de conectividad manual bajo demanda en cualquier momento.
