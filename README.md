# ms-hola-pguanoluisa

Microservicio HTTP en Python (librería estándar) expuesto mediante una Route TLS en OpenShift que consulta a `ms-chao` y devuelve `hola -> chao`.

## Endpoints

- `GET /hola`: consulta `${CHAO_URL}/chao` y responde `200` en texto plano con `hola -> chao` (o `502` si `ms-chao` no responde).
- `GET /live`: responde `200` en texto plano con `ok` (usado por `livenessProbe` en OpenShift).
- Cualquier otra ruta: responde `404` con `no encontrado`.

## URL pública (OpenShift Route)

- `https://ms-hola-psguanoluisa-dev.apps.rm2.thpm.p1.openshiftapps.com/hola`
- `https://ms-hola-psguanoluisa-dev.apps.rm2.thpm.p1.openshiftapps.com/live`

## Variables de entorno

- `PORT`: puerto HTTP de escucha (por defecto `8000`).
- `CHAO_URL`: URL base del servicio `ms-chao` (por defecto `http://localhost:8001` en local; en OpenShift se configura `http://ms-chao:8000` vía `k8s/configmap.yaml`).

## Prueba local

Inicia primero `ms-chao` en el puerto `8001` y luego ejecuta `ms-hola`:

```bash
CHAO_URL=http://localhost:8001 PORT=8000 python3 main.py
curl http://localhost:8000/hola   # hola -> chao
curl http://localhost:8000/live   # ok
```

Con Docker (en red local o `--network host`):

```bash
docker build -t ms-hola:local .
docker run --rm --network host -e CHAO_URL=http://localhost:8001 ms-hola:local
curl http://localhost:8000/hola
```

## CI/CD y despliegue en OpenShift

Cada `push` a `main` ejecuta `.github/workflows/ci-cd.yml`:
1. Construye la imagen y la publica en `docker.io/pabloguanoluisa1/ms-hola-pguanoluisa` con los tags `<sha>` y `latest`.
2. Inicia sesión en OpenShift, aplica `k8s/` (`ConfigMap`, `Deployment`, `Service`, `HorizontalPodAutoscaler`, `Route` con terminación `edge`), actualiza la imagen del Deployment al `<sha>` del commit y valida `oc rollout status`.

### Secrets y Variables en GitHub Actions

- **Secrets**: `DOCKERHUB_PAT`, `OPENSHIFT_SERVER`, `OPENSHIFT_TOKEN`, `OPENSHIFT_NAMESPACE`.
- **Variable**: `DOCKERHUB_USERNAME` (`pabloguanoluisa1`).

### Decisiones técnicas

- `k8s/deployment.yaml` apunta a `:latest` y omite `replicas` para no entrar en conflicto con el `HPA` (`CPU 80%`, `minReplicas: 1`, `maxReplicas: 3`); el pipeline fija el tag exacto `:<sha>` con `oc set image`.
- El `Dockerfile` usa `USER 1001` para compatibilidad con OpenShift.
- `k8s/route.yaml` deja que OpenShift genere el host automáticamente con TLS `edge`.
- `workflow_dispatch` permite relanzar el despliegue manualmente tras el apagado automático de 12 h del Developer Sandbox.
