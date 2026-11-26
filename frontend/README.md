# Dashboard de feedback

Interfaz local en React y TypeScript para comparar dos periodos de una
organización. Requiere FastAPI en `127.0.0.1:8000` y un token válido
para la organización consultada.

Desde la raíz del repositorio, ejecuta:

```powershell
npm.cmd --prefix frontend ci
npm.cmd --prefix frontend run dev
```

Abre la URL que imprime Vite. Introduce el ID de organización, el token
temporal y los dos rangos de fechas. La pantalla muestra totales,
promedios y distribución por tema.

Para verificar el frontend:

```powershell
npm.cmd --prefix frontend run build
npm.cmd --prefix frontend run lint
```
