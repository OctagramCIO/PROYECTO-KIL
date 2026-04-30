# 📜 Changelog - PROYECTO-KIL

Todas las versiones y cambios relevantes del proyecto.

---

## [0.1.0] - 2026-04-30
### 🚀 Primer release oficial
- Creación del proyecto **PROYECTO-KIL**.
- Implementación de menú principal (`seguridad_menu.py`).
- Escaneo de puertos comunes con registro en `log_seguridad.txt`.
- Monitoreo de procesos activos con registro en `log_procesos.txt`.
- Sistema de alertas en consola para puertos abiertos y procesos sospechosos.
- Integración de **ventanas emergentes (popup)** con `tkinter` para alertas gráficas.
- Organización modular del proyecto:
  - `src/` → código principal.
  - `logs/` → registros.
  - `old/` → versiones anteriores.
  - `docs/` → documentación.
- Documentación inicial (`README.md`).
- Archivo de dependencias (`requirements.txt`).
- Licencia libre MIT (`LICENSE`).
- `.gitignore` configurado para Python y exclusión de logs.

---

## Próximos pasos
- [ ] Añadir firewall básico para bloquear conexiones sospechosas.
- [ ] Implementar análisis de archivos para detectar malware.
- [ ] Crear interfaz gráfica completa.
- [ ] Sistema de actualización automática.
