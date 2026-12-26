# 📦 Instalación y ejecución del proyecto Django

## 🚀 Requisitos

* Docker
* Docker Compose

---

## ▶️ Levantar el proyecto

Desde la raíz del proyecto (donde está el `docker-compose.yml`):

```bash
docker-compose build --no-cache
```

Esto creará las imagenes para ser levantadas, ademas las contstuye de cero.

```bash
docker-compose up -d
```

Esto levantará:

* PostgreSQL (puerto 5432)
* Django ([http://localhost:8000](http://localhost:8000))

Nota: Si falla solo web es por que PostgreSQL esta iniciando y creando la db, y no logra iniciar web, debe esperar un poco y volver a ejecutar el comando

---

## 🧠 Notas importantes

* La base de datos se crea automáticamente con:

  * DB: `rl`
  * Usuario: `user`
  * Password: `password`
* Django ejecuta automáticamente:

  * `migrate`
  * `runserver`

---

## 📥 Cargar datos de ejemplo (fixture)

Si deseas cargar el archivo `db.json` manualmente:

```bash
docker-compose exec web python manage.py loaddata db.json
```

---

## 👤 Crear superusuario

Para acceder al admin de Django:

```bash
docker-compose exec web python manage.py createsuperuser
```

Luego sigue las instrucciones en pantalla.

Acceso al admin:
👉 [http://localhost:8000/admin](http://localhost:8000/admin)

---

## 🛑 Detener el proyecto

```bash
docker-compose down
```

---

## 🧹 Reiniciar completamente (opcional)

Si quieres borrar la base de datos y partir desde cero:

```bash
docker-compose down -v
docker-compose up --build
```

---

## 🐞 Debug básico

Ver logs:

```bash
docker-compose logs -f
```

Entrar al contenedor:

```bash
docker-compose exec web bash
```
