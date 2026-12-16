# Instalar el Centro de Aprendizaje en Ubuntu 20.04.2 LTS con Apache 2.4.41

Guía para instalar el sitio en el servidor de destino. **Regla fija del proyecto: todo deploy tiene que ser
compatible con Ubuntu 20.04.2 LTS y Apache 2.4.41.**

Cómo queda armado:

```
Navegador ──HTTPS──▶ Apache 2.4.41 ──▶ /static/  (archivos, directo del disco)
                          │
                          └──▶ gunicorn 127.0.0.1:8003 ──▶ aplicación Flask ──▶ SQLite (instance/)
                               (servicio de systemd «timbo-capacitaciones», usuario sin login)
```

Archivos que se usan (todos en el repo):

| Archivo | Para qué |
|---|---|
| `scripts/servidor/instalar_ubuntu2004_apache.sh` | Instala todo de una vez (pasos 1 a 10 de abajo) |
| `deploy/apache/timbo-capacitaciones.conf` | Sitio de Apache (HTTP→HTTPS, estáticos, proxy) |
| `deploy/apache/timbo-capacitaciones.service` | Servicio de systemd (gunicorn) |
| `deploy/apache/timbo-capacitaciones.env.example` | Variables: contraseña del panel, clave secreta, mail |
| `scripts/deploy_servidor.sh` | Actualizar el sitio después (cada vez que hay cambios) |

---

## Antes de empezar

Hace falta:

1. **Acceso como root** (o un usuario con `sudo`) al servidor.
2. **El nombre del sitio** (ej. `capacitacion.hospital.gob.ar`) apuntando a la IP del servidor.
3. **El certificado HTTPS** del dominio (archivo `.crt` y su clave `.key`) — o usar Let's Encrypt (paso
   «Certificado»).
4. **La contraseña del panel** `/admin`.
5. **Salida a internet** desde el servidor hacia GitHub y PyPI (para bajar el código y las librerías) y hacia
   `www.santafe.gob.ar` (comparación diaria con el Catálogo WEB de TIMBÓ).

Revisar que el servidor sea el correcto:

```bash
lsb_release -ds          # Ubuntu 20.04.x LTS
apache2 -v               # Server version: Apache/2.4.41 (Ubuntu)
ss -ltnp | grep 8003     # no tiene que mostrar nada (el puerto interno está libre)
```

Si el 8003 está ocupado, se elige otro con `PUERTO=8013` (ver abajo).

### Por qué Python 3.9

Ubuntu 20.04 trae Python 3.8 y dos librerías del sitio (Flask 3.1 y python-docx 1.2) piden 3.9 o más. **Se usa
el paquete `python3.9` de los repositorios oficiales de Ubuntu 20.04** (no hace falta ningún repositorio externo)
y el Python del sistema no se toca. Verificado: el código funciona desde Python 3.7 y todas las librerías tienen
versión para Python 3.9 en Linux.

---

## Instalación rápida (recomendada)

```bash
sudo -i
cd /root
curl -fsSLO https://raw.githubusercontent.com/bereail/GIT-HEEP/main/centroAprendizaje/scripts/servidor/instalar_ubuntu2004_apache.sh
DOMINIO=capacitacion.hospital.gob.ar \
ADMIN_PASSWORD='la-contraseña-del-panel' \
CERT=/etc/ssl/certs/capacitacion.crt KEY=/etc/ssl/private/capacitacion.key \
sh instalar_ubuntu2004_apache.sh
```

Opcionales: `BASE=/var/www/timbo-capacitaciones` (carpeta), `PUERTO=8003`, `RAMA=main`. Sin `CERT`/`KEY` usa un
certificado provisorio (ver «Certificado»).

El script se puede volver a correr: no pisa la base ni las variables que ya existen. **Solo agrega este sitio:
no toca los otros sitios de Apache ni la configuración general.** Si la configuración de Apache diera error,
desactiva este sitio y deja Apache como estaba.

Al final muestra los controles; tiene que quedar así:

```
200 /
200 /recursos
200 /temas/mihospital/
200 /admin/login
estáticos: 200
http → https: 301
encabezados de seguridad: 2
```

---

## Instalación paso a paso (lo mismo que hace el script)

### 1. Paquetes

```bash
sudo apt-get update
sudo apt-get install -y git python3.9 python3.9-venv apache2 ssl-cert sqlite3 curl
```

### 2. Usuario del servicio y código

```bash
sudo useradd --system --home-dir /var/www/timbo-capacitaciones --no-create-home \
     --shell /usr/sbin/nologin timbo-capacitaciones
sudo mkdir -p /var/www/timbo-capacitaciones
sudo chown timbo-capacitaciones: /var/www/timbo-capacitaciones
sudo -u timbo-capacitaciones -H git clone --branch main \
     https://github.com/bereail/GIT-HEEP.git /var/www/timbo-capacitaciones
```

El sitio corre con ese usuario, nunca como root.

### 3. Python 3.9 y librerías

```bash
cd /var/www/timbo-capacitaciones/centroAprendizaje
sudo -u timbo-capacitaciones -H python3.9 -m venv .venv
sudo -u timbo-capacitaciones -H .venv/bin/pip install --upgrade pip setuptools
sudo -u timbo-capacitaciones -H .venv/bin/pip install -r requirements.txt
```

### 4. Variables (contraseña del panel y clave secreta)

```bash
sudo cp deploy/apache/timbo-capacitaciones.env.example /etc/timbo-capacitaciones.env
sudo chmod 600 /etc/timbo-capacitaciones.env
.venv/bin/python -c "import secrets; print(secrets.token_hex(32))"   # pegarlo como SECRET_KEY
sudo nano /etc/timbo-capacitaciones.env                              # SECRET_KEY y ADMIN_PASSWORD
```

Los avisos por mail de consultas nuevas son opcionales (`EMAIL_*` en el mismo archivo).

### 5. Base de datos y contenido

Base nueva (la migración inicial no crea tablas a propósito — ver README):

```bash
sudo -u timbo-capacitaciones -H mkdir -p instance
sudo -u timbo-capacitaciones -H env FLASK_APP=run.py .venv/bin/python -c "
from app import create_app
from app.extensions import db
app = create_app()
with app.app_context():
    db.create_all()
"
sudo -u timbo-capacitaciones -H env FLASK_APP=run.py .venv/bin/flask db stamp head
for s in importar_mihospital importar_timbo_expedientes importar_timbo_compras importar_faq_chats importar_equivalencias sembrar_procesos; do
  sudo -u timbo-capacitaciones -H .venv/bin/python scripts/$s.py | tail -1
done
sudo -u timbo-capacitaciones -H .venv/bin/python scripts/revisar_datos_personales.py   # «ninguno»
sudo -u timbo-capacitaciones -H .venv/bin/python scripts/bateria_chatbot.py | tail -1  # «147/147 bien»
```

**Para pasar la base del servidor actual** (consultas, revisiones del nomenclador, estadísticas), en vez de
crearla vacía: copiar la última copia diaria (`/var/www/timbo-capacitaciones/copias/centro_aprendizaje-AAAAMMDD.sqlite3`
del servidor actual) a `instance/centro_aprendizaje.sqlite3` del nuevo, con el servicio detenido, y correr
`flask db upgrade` en lugar de `create_all` + `stamp head`.

### 6. Permisos

```bash
sudo mkdir -p /var/www/timbo-capacitaciones/copias
sudo chown -R timbo-capacitaciones: instance /var/www/timbo-capacitaciones/copias
sudo chmod 700 instance /var/www/timbo-capacitaciones/copias
sudo find instance /var/www/timbo-capacitaciones/copias -type f -exec chmod 600 {} +
```

### 7. Servicio

```bash
sudo cp deploy/apache/timbo-capacitaciones.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now timbo-capacitaciones
systemctl is-active timbo-capacitaciones          # active
```

### 8. Apache

```bash
sudo a2enmod ssl proxy proxy_http headers expires rewrite
sudo cp deploy/apache/timbo-capacitaciones.conf /etc/apache2/sites-available/
sudo nano /etc/apache2/sites-available/timbo-capacitaciones.conf   # nombre del sitio y certificado
sudo a2ensite timbo-capacitaciones
sudo apache2ctl configtest                         # Syntax OK
sudo systemctl reload apache2
```

Qué hace el sitio de Apache:

- `http://` → `https://` (la sesión del panel solo viaja cifrada).
- `/static/` se sirve directo del disco con 7 días de caché. Los archivos llevan `?v=<fecha>`, así que cuando
  cambian el navegador baja el nuevo.
- El resto va a gunicorn con `X-Forwarded-Proto: https` y la IP real del usuario (`X-Forwarded-For`).
- Subidas de hasta 10 MB.
- **Los encabezados de seguridad los pone la aplicación** (Content-Security-Policy, X-Frame-Options, HSTS, etc.):
  no repetirlos en Apache.
- **Intentos de login**: la aplicación bloquea 15 minutos después de 5 intentos fallidos por IP (en el servidor
  actual nginx además limitaba por minuto; Apache 2.4.41 no trae un límite así sin módulos extra, y no hace falta).

Opcional, **solo si el administrador del servidor está de acuerdo** (afecta a todos los sitios de ese Apache):
ocultar la versión de Apache en `/etc/apache2/conf-available/security.conf` con `ServerTokens Prod` y
`ServerSignature Off`.

### 9. Tareas diarias

```bash
APP=/var/www/timbo-capacitaciones/centroAprendizaje
sudo tee /etc/cron.d/timbo-capacitaciones >/dev/null <<EOF
15 3 * * * timbo-capacitaciones APP=$APP sh $APP/scripts/servidor/copia_diaria.sh
30 4 1 * * timbo-capacitaciones APP=$APP sh $APP/scripts/servidor/auditar_dependencias.sh
EOF
sudo tee /etc/cron.d/timbo-catalogo >/dev/null <<EOF
5 * * * * timbo-capacitaciones cd $APP && .venv/bin/python scripts/actualizar_catalogo.py --diario >> /var/www/timbo-capacitaciones/copias/catalogo.log 2>&1
EOF
```

- Copia de la base todos los días a las 3:15 (guarda 14 días, en `copias/`).
- Revisión mensual de dependencias (el resultado se ve en `/admin`).
- Comparación diaria con el Catálogo WEB de TIMBÓ (a las 6 de Argentina).

### 10. Controles

```bash
curl -sI https://capacitacion.hospital.gob.ar/ | head -1                    # HTTP/1.1 200 OK
curl -s -o /dev/null -w '%{http_code}\n' http://capacitacion.hospital.gob.ar/  # 301
curl -sI https://capacitacion.hospital.gob.ar/recursos | grep -ciE "content-security-policy|strict-transport"  # 2
```

Y en el navegador: el inicio, miHospital (fondo oscuro), una lección con capturas, y `/admin` con la contraseña.

---

## Certificado

- **Certificado del hospital/ministerio**: copiar `.crt` y `.key` a `/etc/ssl/certs/` y `/etc/ssl/private/`
  (la clave con `chmod 600`), poner las rutas en el sitio de Apache y `systemctl reload apache2`.
- **Let's Encrypt** (si el servidor es accesible desde internet por el puerto 80):

  ```bash
  sudo apt-get install -y certbot python3-certbot-apache
  sudo certbot --apache -d capacitacion.hospital.gob.ar
  ```

  certbot completa las dos líneas del certificado y deja la renovación automática.
- Sin ninguno de los dos, el script usa un **certificado provisorio** (`ssl-cert-snakeoil`): el sitio anda pero el
  navegador avisa «no es seguro». Sirve solo para probar.

---

## Actualizar el sitio (cada vez que hay cambios)

Desde la PC, después de subir a `main`:

```bash
tr -d '\r' < scripts/deploy_servidor.sh | ssh usuario@servidor \
  'sudo env APP=/var/www/timbo-capacitaciones/centroAprendizaje SERVICIO=timbo-capacitaciones URL=https://capacitacion.hospital.gob.ar sh -s'
```

El deploy: copia la base, baja el código, **frena y vuelve atrás si encuentra datos de personas**, instala
librerías, aplica migraciones, carga el contenido, prueba el chatbot, reinicia y controla las páginas.

## Volver atrás

- **Código**: `cd /var/www/timbo-capacitaciones && sudo -u timbo-capacitaciones git reset --hard <commit anterior>`
  y `sudo systemctl restart timbo-capacitaciones`.
- **Base**: cada deploy deja `copias/predeploy-AAAAMMDD-HHMM.sqlite3`; con el servicio detenido, copiarla sobre
  `instance/centro_aprendizaje.sqlite3`.
- **Sacar el sitio de Apache**: `sudo a2dissite timbo-capacitaciones && sudo systemctl reload apache2` (los otros
  sitios siguen igual).

## Reglas para que siga siendo compatible

- Nada de sintaxis de Python 3.10 o más nueva (`match`, `X | None` en anotaciones que se evalúan,
  `zip(strict=…)`). Para revisarlo: `pip install vermin && vermin --eval-annotations --target=3.9- --violations app scripts`.
- Antes de sumar una librería, confirmar que tenga versión para Python 3.9.
- SQLite de Ubuntu 20.04 es la 3.31: en migraciones, borrar o cambiar columnas siempre con
  `op.batch_alter_table` (no `op.drop_column` directo).
- Lo de `scripts/servidor/aplicar_seguridad.sh` es para nginx (servidor de prueba): en Apache ya está cubierto
  por este sitio y por la aplicación.

## Si algo falla

| Síntoma | Dónde mirar |
|---|---|
| 502/503 «Service Unavailable» | `systemctl status timbo-capacitaciones` y `journalctl -u timbo-capacitaciones -n 50` |
| La página carga sin estilos | `Alias /static/` y la ruta del `<Directory>` en el sitio de Apache |
| No se puede entrar a `/admin` (la sesión se pierde) | Que el sitio se abra por **https** (la cookie es segura) |
| `apache2ctl configtest` da error | `sudo a2enmod ssl proxy proxy_http headers expires rewrite`; rutas del certificado |
| Errores de Apache | `/var/log/apache2/timbo-capacitaciones-error.log` |
