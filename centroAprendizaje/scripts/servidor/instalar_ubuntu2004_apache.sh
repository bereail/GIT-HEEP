#!/bin/sh
# Instala el Centro de Aprendizaje en un servidor Ubuntu 20.04.2 LTS con
# Apache 2.4.41. Se corre UNA vez, como root. Se puede volver a correr: no
# pisa la base ni las variables si ya existen.
#
#   DOMINIO=centro.ejemplo.gob.ar ADMIN_PASSWORD='...' sh instalar_ubuntu2004_apache.sh
#
# Opcionales (con su valor por defecto):
#   BASE=/var/www/timbo-capacitaciones     carpeta del repo
#   PUERTO=8003                            puerto interno de gunicorn
#   REPO=https://github.com/bereail/GIT-HEEP.git   RAMA=main
#   CERT=/ruta/certificado.crt KEY=/ruta/clave.key  (si no, uno provisorio: ver la guía)
#
# Solo agrega este sitio: no toca los otros sitios de Apache ni su
# configuración general. Guía: timboDocumentacion/INSTALACION_UBUNTU2004_APACHE.md
set -eu

: "${DOMINIO:?Falta DOMINIO (ej. DOMINIO=centro.ejemplo.gob.ar)}"
BASE=${BASE:-/var/www/timbo-capacitaciones}
PUERTO=${PUERTO:-8003}
REPO=${REPO:-https://github.com/bereail/GIT-HEEP.git}
RAMA=${RAMA:-main}
USUARIO=timbo-capacitaciones
APP="$BASE/centroAprendizaje"
COMO="sudo -u $USUARIO -H"
ENV_FILE=/etc/timbo-capacitaciones.env

[ "$(id -u)" = 0 ] || { echo "Correrlo como root (sudo)."; exit 1; }
echo "== 0. Sistema: $(lsb_release -ds 2>/dev/null || echo '?') / $(apache2 -v 2>/dev/null | head -1 || echo 'Apache no instalado todavía')"
if ! systemctl is-active -q timbo-capacitaciones 2>/dev/null && ss -ltn "sport = :$PUERTO" | grep -q LISTEN; then
  echo "El puerto $PUERTO ya está en uso. Elegí otro: PUERTO=8013 sh $0"; exit 1
fi

echo "== 1. Paquetes (Python 3.9 de los repositorios de Ubuntu 20.04, Apache, git)"
apt-get update -q
apt-get install -y -q git python3.9 python3.9-venv apache2 ssl-cert sqlite3 curl

echo "== 2. Usuario del servicio (sin login) y código"
id "$USUARIO" >/dev/null 2>&1 || useradd --system --home-dir "$BASE" --no-create-home --shell /usr/sbin/nologin "$USUARIO"
if [ ! -d "$BASE/.git" ]; then
  mkdir -p "$BASE" && chown "$USUARIO:$USUARIO" "$BASE"
  $COMO git clone --branch "$RAMA" "$REPO" "$BASE"
else
  $COMO git -C "$BASE" pull --ff-only
fi
git -C "$BASE" log --oneline -1

echo "== 3. Entorno de Python 3.9 y dependencias"
[ -x "$APP/.venv/bin/python" ] || $COMO python3.9 -m venv "$APP/.venv"
$COMO "$APP/.venv/bin/pip" install -q --upgrade pip setuptools
$COMO "$APP/.venv/bin/pip" install -q -r "$APP/requirements.txt"
$COMO "$APP/.venv/bin/python" -V

echo "== 4. Variables del servicio ($ENV_FILE, solo root)"
if [ ! -f "$ENV_FILE" ]; then
  : "${ADMIN_PASSWORD:?Falta ADMIN_PASSWORD (la contraseña del panel /admin)}"
  umask 077
  {
    echo "SECRET_KEY=$("$APP/.venv/bin/python" -c 'import secrets; print(secrets.token_hex(32))')"
    echo "ADMIN_PASSWORD=$ADMIN_PASSWORD"
  } > "$ENV_FILE"
  umask 022
  echo "creado (los avisos por mail se agregan después: ver deploy/apache/timbo-capacitaciones.env.example)"
else
  echo "ya existía: no se tocó"
fi
chmod 600 "$ENV_FILE"

echo "== 5. Base de datos y contenido"
cd "$APP"
if [ ! -f instance/centro_aprendizaje.sqlite3 ]; then
  # Base nueva: la migración inicial no crea tablas (ver README), así que se
  # crean desde los modelos y se marca la base como al día.
  $COMO mkdir -p instance
  $COMO env FLASK_APP=run.py .venv/bin/python -c "
from app import create_app
from app.extensions import db
app = create_app()
with app.app_context():
    db.create_all()
"
  $COMO env FLASK_APP=run.py .venv/bin/flask db stamp head
else
  $COMO env FLASK_APP=run.py .venv/bin/flask db upgrade
fi
for s in importar_mihospital importar_timbo_expedientes importar_timbo_compras importar_faq_chats importar_equivalencias cargar_videos_capacitacion; do
  $COMO .venv/bin/python "scripts/$s.py" | tail -1
done
$COMO .venv/bin/python scripts/sembrar_procesos.py | tail -1
$COMO .venv/bin/python scripts/revisar_datos_personales.py
$COMO .venv/bin/python scripts/bateria_chatbot.py | tail -1

echo "== 6. Permisos: la base y las copias solo las lee el servicio"
mkdir -p "$BASE/copias"
chown -R "$USUARIO:$USUARIO" "$APP/instance" "$BASE/copias"
chmod 700 "$APP/instance" "$BASE/copias"
find "$APP/instance" "$BASE/copias" -type f -exec chmod 600 {} +

echo "== 7. Servicio (gunicorn en 127.0.0.1:$PUERTO)"
sed -e "s#/var/www/timbo-capacitaciones#$BASE#g" -e "s#127.0.0.1:8003#127.0.0.1:$PUERTO#" \
  "$APP/deploy/apache/timbo-capacitaciones.service" > /etc/systemd/system/timbo-capacitaciones.service
systemctl daemon-reload
systemctl enable --now timbo-capacitaciones
systemctl restart timbo-capacitaciones
sleep 3
systemctl is-active timbo-capacitaciones
echo "la aplicación responde por dentro: $(curl -s -o /dev/null -w '%{http_code}' -H "Host: $DOMINIO" -H 'X-Forwarded-Proto: https' http://127.0.0.1:$PUERTO/)  (200)"

echo "== 8. Apache (solo este sitio)"
a2enmod -q ssl proxy proxy_http headers expires rewrite
if [ -n "${CERT:-}" ] && [ -n "${KEY:-}" ]; then
  CERTIFICADO=$CERT; CLAVE=$KEY
else
  # Provisorio (el navegador avisa que no es de confianza) hasta poner el
  # certificado del dominio: ver la guía, paso «Certificado».
  CERTIFICADO=/etc/ssl/certs/ssl-cert-snakeoil.pem; CLAVE=/etc/ssl/private/ssl-cert-snakeoil.key
  echo "AVISO: sin CERT/KEY se usa un certificado provisorio."
fi
SITIO=/etc/apache2/sites-available/timbo-capacitaciones.conf
[ -f "$SITIO" ] && cp "$SITIO" "/root/timbo-capacitaciones.apache.bak-$(date +%Y%m%d-%H%M)"
sed -e "s#centro.ejemplo.gob.ar#$DOMINIO#g" \
    -e "s#/var/www/timbo-capacitaciones#$BASE#g" \
    -e "s#127.0.0.1:8003#127.0.0.1:$PUERTO#g" \
    -e "s#^\(\s*SSLCertificateFile\s\+\).*#\1$CERTIFICADO#" \
    -e "s#^\(\s*SSLCertificateKeyFile\s\+\).*#\1$CLAVE#" \
    "$APP/deploy/apache/timbo-capacitaciones.conf" > "$SITIO"
a2ensite -q timbo-capacitaciones
if apache2ctl configtest; then
  systemctl reload apache2
else
  echo "apache2ctl configtest falló: se desactiva este sitio y Apache queda como estaba."
  a2dissite -q timbo-capacitaciones; systemctl reload apache2; exit 1
fi

echo "== 9. Tareas diarias: copia de la base, dependencias y catálogo de TIMBÓ"
cat > /etc/cron.d/timbo-capacitaciones <<EOF
# Centro de Aprendizaje: copia diaria de la base y revisión mensual de dependencias.
15 3 * * * $USUARIO APP=$APP sh $APP/scripts/servidor/copia_diaria.sh
30 4 1 * * $USUARIO APP=$APP sh $APP/scripts/servidor/auditar_dependencias.sh
EOF
cat > /etc/cron.d/timbo-catalogo <<EOF
# Centro de Aprendizaje: comparación diaria con el Catálogo WEB de TIMBÓ.
5 * * * * $USUARIO cd $APP && .venv/bin/python scripts/actualizar_catalogo.py --diario >> $BASE/copias/catalogo.log 2>&1
EOF
chmod 644 /etc/cron.d/timbo-capacitaciones /etc/cron.d/timbo-catalogo
$COMO env APP="$APP" sh "$APP/scripts/servidor/copia_diaria.sh" && ls "$BASE/copias" | tail -1

echo "== 10. Controles"
B="https://$DOMINIO"
for u in / /recursos /temas/mihospital/ /admin/login; do
  echo "$(curl -sk -o /dev/null -w '%{http_code}' --resolve "$DOMINIO:443:127.0.0.1" "$B$u") $u  (200)"
done
echo "estáticos: $(curl -sk -o /dev/null -w '%{http_code}' --resolve "$DOMINIO:443:127.0.0.1" "$B/static/css/styles.css")  (200)"
echo "http → https: $(curl -s -o /dev/null -w '%{http_code}' --resolve "$DOMINIO:80:127.0.0.1" "http://$DOMINIO/")  (301)"
curl -skI --resolve "$DOMINIO:443:127.0.0.1" "$B/recursos" | grep -ciE "content-security-policy|strict-transport" | sed 's/^/encabezados de seguridad: /; s/$/  (2)/'
echo "Listo. Contraseña del panel: la que pasaste en ADMIN_PASSWORD (guardada en $ENV_FILE)."
