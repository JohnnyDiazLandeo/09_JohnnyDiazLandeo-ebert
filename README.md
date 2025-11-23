1-
Crear requirements.txt en Visual Studio Code

En mi proyecto cree un archivo llamado: requirements.txt

flask
gunicorn
mysql-connector-python
python-dotenv


Luego se instalará en EC2 con:

pip install -r requirements.txt

2-
 Clonar el repositorio en EC2
sudo apt update
sudo apt install git -y
git clone https://github.com/TUUSUARIO/TUREPO.git
cd TUREPO


Instalar dependencias del proyecto:

pip install -r requirements.txt

3-
 Instalar MySQL Server en EC2
sudo apt update
sudo apt install mysql-server -y


Iniciar MySQL:

sudo systemctl start mysql

4-
 Crear usuario y base de datos MySQL

Entrar al cliente MySQL:

sudo mysql


Crear base de datos:

CREATE DATABASE cloudcontacts;


Crear usuario MySQL:

CREATE USER 'admin'@'%' IDENTIFIED BY 'johnny_21f3432g3g';


Dar permisos:

GRANT ALL PRIVILEGES ON miapp.* TO 'admin'@'%';
FLUSH PRIVILEGES;
EXIT;

5-
 Configurar conexión en app.py
DB_HOST = os.getenv('DB_HOST', 'ebert-bd.clqb1rq4qjnk.us-east-1.rds.amazonaws.com')
DB_USER = os.getenv('DB_USER', 'admin')
DB_PASSWORD = os.getenv('DB_PASSWORD', 'johnny_21f3432g3g')
DB_NAME = os.getenv('DB_NAME', 'cloudcontacts')

6-
 Ejecutar la aplicación con Gunicorn
gunicorn -b 0.0.0.0:5000 app:app

7-
 Abrir el puerto 5000 en el Security Group

En EC2 > Security Groups > Inbound rules:

Tipo    Puerto    Fuente
Custom TCP    5000    0.0.0.0/0
