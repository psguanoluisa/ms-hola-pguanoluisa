# Servicio HTTP Hola

El endpoint `GET /hola` llama al servicio HTTP Chao y devuelve su respuesta.
La URL de Chao se configura con `CHAO_URL`; por defecto es
`http://ms-chao-pguanoluisa:8000`.

## Ejecutar con Python

Inicia primero el servicio Chao. Después, desde esta carpeta:

```powershell
$env:CHAO_URL = "http://localhost:8000"
$env:PORT = "8001"
python main.py
```

Prueba Hola en otra terminal:

```powershell
curl http://localhost:8001/hola
```

## Ejecutar con Docker

Desde esta carpeta, construye ambas imágenes. El comando de Chao usa la
ruta relativa a su repositorio vecino:

```powershell
docker build -t ms-chao-pguanoluisa ..\..\Repositorio_Chao\ms-chao-pguanoluisa
docker build -t ms-hola-psguanoluisa .
```

Crea una red Docker y ejecuta los dos contenedores en ella:

```powershell
docker network create servicios
docker run -d --rm --name ms-chao-pguanoluisa --network servicios -p 8001:8000 ms-chao-pguanoluisa
docker run --rm --name ms-hola-psguanoluisa --network servicios -e CHAO_URL=http://ms-chao-pguanoluisa:8000 -p 8000:8000 ms-hola-psguanoluisa
```

Luego prueba el endpoint:

```powershell
curl http://localhost:8000/hola
```
