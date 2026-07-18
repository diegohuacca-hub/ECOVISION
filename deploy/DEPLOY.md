# Despliegue de EcoVision al VPS (161.132.41.11)

> Requisito clave: la cámara del navegador SOLO funciona con HTTPS fuera de
> localhost, así que el paso de certbot es obligatorio para la demo con celular.

## 1. Instalar Docker en el VPS (una sola vez)
```bash
ssh diego@161.132.41.11
curl -fsSL https://get.docker.com | sudo sh
sudo usermod -aG docker diego && exit   # reconectar
```

## 2. Subir el proyecto
Desde PowerShell en Windows:
```powershell
scp -r C:\Users\LENOVO\Downloads\ecovision\ecovision diego@161.132.41.11:~/ecovision
```

## 3. Configurar y levantar
```bash
ssh diego@161.132.41.11
cd ~/ecovision
cp .env.example .env
nano .env   # SECRET_KEY largo, DEBUG=False, ALLOWED_HOSTS y CORS con el dominio
docker compose up --build -d
docker compose logs -f backend   # verificar migraciones y seed
```

## 4. DNS + Nginx + SSL
1. Crear el registro A: `ecovision.tecsup.sbs -> 161.132.41.11` (donde gestionas tecsup.sbs).
2. En el VPS:
```bash
sudo cp deploy/nginx-ecovision.conf /etc/nginx/sites-available/ecovision
sudo ln -s /etc/nginx/sites-available/ecovision /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx
sudo certbot --nginx -d ecovision.tecsup.sbs
```

## 5. Firewall (UFW ya endurecido tras el incidente del otro VPS)
```bash
sudo ufw allow 80,443/tcp
# NO abrir 5173/8000/9000/5432 al exterior: solo Nginx los alcanza por localhost
```

## 6. Verificación
- https://ecovision.tecsup.sbs           -> app (cámara funciona por HTTPS)
- https://ecovision.tecsup.sbs/api/docs/ -> Swagger
- Registrarse desde el celular y reciclar algo real con AI_MODE=coco

## Actualizar versión
```bash
cd ~/ecovision && git pull   # o scp de los archivos nuevos
docker compose up --build -d
```
