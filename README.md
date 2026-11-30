# Fit Track

App para registrar tus entrenamientos: series, peso y tiempo, mapa muscular, técnica de cada ejercicio, alternativas y rutinas según tu objetivo.

- `fitmap.html`: la app (una sola página).
- `build-pwa.py`: genera la versión instalable (PWA) en `pwa/` con manifiesto, service worker e íconos.
- `pwa/`: lo que se publica en GitHub Pages.

Para actualizar la PWA después de cambiar la app:

```
python build-pwa.py
git add -A && git commit -m "Actualiza la app"
git push
git subtree push --prefix pwa origin gh-pages
```

Los datos de entrenamiento se guardan solo en el dispositivo (localStorage). Usa **Perfil → Copiar todos mis datos** para hacer copias.
