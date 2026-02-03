# 📝 Sistema de Registro de Reuniones con Reconocimiento de Voz

**Autor:** Andrés Quirós
**Descripción:** Sistema para registrar minutas de reuniones mediante **reconocimiento de voz**, organizar agendas y participantes, generar reportes estadísticos y guardar/cargar datos de la reunión.

---

## 🔹 Funcionalidades principales

* **Registro de agenda y subtemas:** Define los apartados y subtemas de la reunión.
* **Registro de participantes:** Agrega y gestiona participantes de la reunión.
* **Grabación de intervenciones:** Captura la voz de los participantes y la transcribe automáticamente a texto.
* **Reportes completos:**

  * Detalle completo de todas las intervenciones.
  * Conteo de palabras por participante y promedio por intervención.
  * Participación por subtema de agenda.
* **Persistencia de datos:** Guarda y carga reuniones en archivos JSON.
* **Resumen rápido:** Muestra información general de la reunión y últimos registros.

---

## 🛠 Requisitos

* Python 3.8 o superior
* Librerías necesarias:

```bash
pip install SpeechRecognition
```

* Micrófono conectado para grabación de audio.

> Nota: Si `speech_recognition` no está instalado, el sistema seguirá funcionando pero sin la función de grabación de voz.

---

## 🚀 Instalación y ejecución

1. Clonar el repositorio:

```bash
git clone https://github.com/AnQuiro20/Meeting-Recording-System-with-Voice-Recognition
cd Meeting Recording System with Voice Recognition
```

2. Instalar dependencias:

```bash
pip install SpeechRecognition
```

3. Ejecutar el programa:

```bash
python main.py
```

---

## 📋 Uso del sistema

Al iniciar, se muestra un **menú principal**:

1. **Registrar agenda:** Crear apartados y subtemas de la reunión.
2. **Registrar participantes:** Agregar los participantes de la reunión.
3. **Iniciar grabación de sesión:**

   * Selecciona un punto de la agenda y participante.
   * Graba la intervención y la transcribe automáticamente.
4. **Generar reportes:**

   * Reporte completo de intervenciones.
   * Conteo de palabras por participante.
   * Participación por subtema de agenda.
5. **Guardar datos:** Exporta los datos a un archivo JSON.
6. **Cargar datos:** Recupera reuniones guardadas desde un archivo JSON.
7. **Ver resumen:** Muestra agenda, participantes y últimas intervenciones con estadísticas.
8. **Salir:** Cierra el programa y permite guardar datos antes de salir.

---

## 📊 Ejemplo de reporte

**Conteo de palabras por participante:**

| Participante   | Palabras | Intervenciones | Promedio |
| -------------- | -------- | -------------- | -------- |
| Juan Pérez     | 120      | 3              | 40.0     |
| María González | 80       | 2              | 40.0     |

**Participación por subtema:**

```
📁 APARTADO: Planificación
  📋 Subtema: Objetivos Q1
    👤 Juan Pérez: 2 participaciones
    👤 María González: 1 participación
```

---

## ⚙️ Estructura de archivos

```
/ (raíz)
│
├─ main.py                  # Archivo principal del programa
└─ README.md            # Documentación del proyecto
```

> El sistema no depende de otros archivos externos, todo está incluido en `main.py`.

---

## 💡 Mejoras futuras

* Ajustar duración de grabación por intervención o permitir grabación dinámica.
* Exportar reportes a CSV o PDF.
* Interfaz gráfica (Tkinter, PySimpleGUI, Streamlit).
* Soporte para múltiples reuniones.
* Diferentes motores de reconocimiento de voz (Whisper, local, etc.).

---

## 📚 Referencias

* [SpeechRecognition](https://pypi.org/project/SpeechRecognition/) – Librería para reconocimiento de voz en Python.
* Documentación oficial de `dataclasses`, `collections` y `enum` de Python.

---

## 🏷 Licencia

Este proyecto es de uso **personal y educativo**. No tiene licencia comercial.

---
#
