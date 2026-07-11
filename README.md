# Calculadora Inge 🧮

Una calculadora minimalista, elegante y moderna disponible en dos versiones:
1. **Versión de Escritorio (Desktop):** Desarrollada en Python utilizando **PyQt6** con una interfaz fluida, soporte para temas (claro/oscuro), historial persistente y ventana flotante sin bordes.
2. **Versión Web:** Desarrollada con **HTML, CSS (Vanilla) y JavaScript (ES6)**, con un diseño moderno de glassmorphism, efectos de brillo ambiental, y un historial dinámico.

---

## Características Principales 🌟

- **Interfaz de Usuario Premium:** Diseño moderno inspirado en glassmorphism, con bordes redondeados, sombras suaves y transiciones fluidas.
- **Soporte de Temas:** Cambia instantáneamente entre el **Modo Oscuro** (predeterminado) y el **Modo Claro**.
- **Historial Persistente:** Un cajón deslizable de historial que recuerda tus operaciones recientes (se guarda localmente tanto en la versión de escritorio como en la web).
- **Operaciones Avanzadas:** Soporta suma, resta, multiplicación, división, porcentajes, potencias, raíz cuadrada, uso de paréntesis y cambio de signo (±).
- **Ventana de Escritorio Personalizable:** La versión de escritorio es flotante, se mantiene al frente opcionalmente y permite arrastrarla desde la barra superior.

---

## Requisitos y Configuración de la Versión de Escritorio 🖥️

### Requisitos Previos
- Python 3.8 o superior instalado en tu sistema.
- Dependencias de PyQt6.

### Instalación
1. Clonar el repositorio.
2. Instalar las dependencias requeridas (se recomienda usar un entorno virtual):
   ```bash
   pip install PyQt6
   ```
3. Ejecutar la aplicación:
   ```bash
   python calculator.py
   ```

---

## Configuración de la Versión Web 🌐

Simplemente abre el archivo `index.html` en cualquier navegador web moderno, o sírvelo localmente utilizando un servidor de desarrollo como Live Server o similar.

---

## Estructura del Proyecto 📂

```text
├── calculator.py       # Aplicación de escritorio en Python utilizando PyQt6
├── index.html          # Interfaz web en HTML5
├── styles.css          # Estilos de la versión web (Glassmorphism, temas)
├── script.js           # Lógica interactiva de la calculadora web
├── .gitignore          # Exclusiones de Git
└── README.md           # Este archivo de documentación
```

---

## Autor ✍️
- **ChutinRop** (GitHub)
