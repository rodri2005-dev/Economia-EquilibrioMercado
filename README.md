# 📊 Simulador Económico: Oferta, Demanda y Equilibrio

### Una herramienta interactiva para comprender el funcionamiento de los mercados

![Python](https://img.shields.io/badge/Python-3.x-blue?logo=python&logoColor=white)
![Tkinter](https://img.shields.io/badge/GUI-Tkinter-green)
![Estado](https://img.shields.io/badge/Estado-En%20desarrollo-yellow)
![Tipo](https://img.shields.io/badge/Proyecto-Educativo-purple)

---

## 📖 Descripción

**Simulador Económico** es una aplicación educativa desarrollada en **Python**, utilizando la biblioteca **Tkinter** para construir su interfaz gráfica.

Su propósito es facilitar la comprensión de conceptos fundamentales de microeconomía, especialmente la **oferta, la demanda y el equilibrio de mercado**, mediante la experimentación con variables económicas y la resolución de cuestionarios interactivos.

El programa combina dos herramientas principales:

- 📈 **Simulador de mercado:** permite modificar variables económicas y observar sus efectos en un gráfico interactivo.
- 📝 **Cuestionario de aprendizaje:** permite evaluar conocimientos mediante preguntas de selección múltiple, con distintos niveles de dificultad y retroalimentación.

Está orientado a estudiantes y personas interesadas en aprender conceptos básicos e intermedios de economía de una forma práctica y visual.

---

## ✨ Funcionalidades principales

### 📈 1. Simulación interactiva del mercado

El programa representa gráficamente las curvas de oferta y demanda, permitiendo modificar tres variables principales:

| Variable | Funcionalidad |
|---|---|
| 🔵 Demanda | Modifica la posición de la curva de demanda. |
| 🟢 Oferta | Modifica la posición de la curva de oferta. |
| 🔴 Precio | Permite observar las cantidades demandadas y ofertadas a diferentes precios. |

Los cambios realizados se reflejan en tiempo real sobre el gráfico.

### ⚖️ 2. Equilibrio de mercado

El simulador calcula automáticamente:

- **Precio de equilibrio (Pe).**
- **Cantidad de equilibrio (Qe).**
- **Cantidad demandada (Qd).**
- **Cantidad ofertada (Qs).**

También identifica tres posibles situaciones del mercado:

| Estado | Condición | Interpretación |
|---|---|---|
| ✅ Equilibrio | Qd = Qs | La cantidad demandada coincide con la ofertada. |
| ⚠️ Escasez | Qd > Qs | Los consumidores demandan más de lo que se ofrece. |
| 📦 Excedente | Qs > Qd | Los productores ofrecen más de lo que se demanda. |

El programa permite ajustar automáticamente el precio al punto de equilibrio mediante un botón.

### 🏪 3. Escenarios económicos

Se incluyen cuatro escenarios para contextualizar los conceptos:

1. **Mercado general:** representación de un bien estándar.
2. **Café en grano:** variaciones asociadas al consumo y las condiciones agrícolas.
3. **Mascarillas:** cambios de mercado relacionados con situaciones sanitarias.
4. **Viajes en aplicación:** factores asociados al transporte y la disponibilidad de conductores.

Cada escenario incorpora descripciones que ayudan a relacionar las variables con situaciones cotidianas.

### 📝 4. Cuestionario interactivo

La aplicación incluye un banco de **90 preguntas**, distribuidas en tres niveles de dificultad:

- 🟢 **Básica:** fundamentos de oferta, demanda y precios.
- 🟡 **Intermedia:** interpretación de cambios y desplazamientos de curvas.
- 🔴 **Avanzada:** análisis cuantitativo y cálculos de equilibrio de mercado.

Antes de comenzar, el usuario puede configurar su evaluación.

**Opciones disponibles:**

| Configuración | Opciones |
|---|---|
| Cantidad de preguntas | 5, 10, 20 o 30 |
| Dificultad | Todas, Básica, Intermedia o Avanzada |
| Orden | Aleatorio |
| Repeticiones | Sin preguntas repetidas en una misma ronda |

La cantidad de preguntas se puede seleccionar independientemente del nivel de dificultad.

Cada nueva evaluación genera una selección aleatoria del banco de preguntas correspondiente.

### 💡 5. Retroalimentación educativa

El sistema proporciona explicaciones para facilitar el aprendizaje.

**En el simulador:**
- Explica cómo afectan los cambios de oferta y demanda.
- Identifica las condiciones de escasez y excedente.
- Describe la relación entre precio y equilibrio.

**En el cuestionario:**
- Indica si una respuesta es correcta o incorrecta.
- Muestra una explicación del concepto evaluado.
- Registra los aciertos del estudiante.
- Identifica temas que necesitan refuerzo.

### 🎓 6. Evaluación del aprendizaje

Al completar el cuestionario, el sistema genera un diagnóstico según el porcentaje de respuestas correctas.

| Resultado | Diagnóstico |
|---|---|
| 80% – 100% | 🏆 Aprendizaje logrado |
| Menos del 80% | 📚 Requiere refuerzo práctico |

El programa muestra el puntaje obtenido, el porcentaje de dominio y recomendaciones para continuar practicando.

---

## 🧮 Modelo matemático

El simulador utiliza un modelo lineal simplificado de oferta y demanda.

**Función de demanda:**

\[
Q_d = A - bP
\]

**Función de oferta:**

\[
Q_s = C + bP
\]

Donde:

- `Qd`: cantidad demandada.
- `Qs`: cantidad ofertada.
- `A`: parámetro de demanda.
- `C`: parámetro de oferta.
- `b`: pendiente del modelo.
- `P`: precio del producto.

El equilibrio se obtiene cuando:

\[
Q_d = Q_s
\]

Por lo tanto, el precio de equilibrio se calcula mediante:

\[
P_e = \frac{A-C}{2b}
\]

Este modelo permite visualizar de manera sencilla cómo interactúan los consumidores y productores dentro de un mercado.

> **Nota:** se trata de una representación educativa simplificada. No pretende reproducir todas las condiciones de un mercado real.

---

## 🛠️ Tecnologías utilizadas

| Tecnología | Utilización |
|---|---|
| Python 3 | Lenguaje principal del proyecto. |
| Tkinter | Construcción de la interfaz gráfica. |
| ttk | Componentes visuales de la interfaz. |
| random | Selección aleatoria de preguntas. |

El proyecto utiliza bibliotecas de la distribución estándar de Python, por lo que no requiere instalar dependencias externas mediante `pip`.

---

## 🚀 Instalación y ejecución

### Requisitos

- Python 3 instalado.
- Tkinter disponible en la instalación de Python.
- Sistema operativo con entorno gráfico.
- Resolución recomendada de 1366 × 768 o superior.

### Pasos

**1. Clonar el repositorio**

```bash
git clone https://github.com/USUARIO/REPOSITORIO.git
```

**2. Acceder a la carpeta**

```bash
cd REPOSITORIO
```

**3. Ejecutar el simulador**

```bash
python App-EquilibrioMercado-SelectorPrevio.py
```

> Reemplaza `USUARIO` y `REPOSITORIO` por los datos correspondientes de GitHub. Si cambias el nombre del archivo principal, actualiza también el comando de ejecución.

---

## 📚 ¿Cómo utilizar el programa?

**Paso 1 — Explorar el simulador**

Selecciona un escenario económico y modifica los controles de oferta, demanda o precio.

Observa cómo cambian las curvas y los indicadores del mercado.

**Paso 2 — Configurar el cuestionario**

En el panel correspondiente:

1. Selecciona la cantidad de preguntas.
2. Escoge el nivel de dificultad.
3. Presiona **Iniciar cuestionario**.

**Paso 3 — Responder las preguntas**

Lee cada enunciado, selecciona una alternativa y presiona **Verificar**.

El programa mostrará una explicación antes de continuar.

**Paso 4 — Revisar los resultados**

Al finalizar, observa el porcentaje de aciertos, el diagnóstico y las recomendaciones de aprendizaje.

Puedes iniciar una nueva ronda con otra configuración para continuar practicando.

---

## 🎯 Objetivos del proyecto

- Facilitar el aprendizaje de conceptos fundamentales de microeconomía.
- Representar visualmente la interacción entre oferta y demanda.
- Promover el aprendizaje mediante la experimentación.
- Evaluar la comprensión de los contenidos.
- Proporcionar retroalimentación inmediata.
- Integrar programación e instrumentos educativos en una misma aplicación.

---

## 🔮 Posibles mejoras futuras

El proyecto puede ampliarse incorporando nuevas funcionalidades, como:

- [ ] Incorporar más escenarios económicos.
- [ ] Añadir nuevas preguntas y categorías temáticas.
- [ ] Implementar un historial de evaluaciones.
- [ ] Permitir exportar resultados.
- [ ] Añadir gráficos más avanzados.
- [ ] Incorporar modelos económicos adicionales.
- [ ] Generar una versión ejecutable para Windows.

Estas funcionalidades son propuestas para futuras versiones y no forman parte de la implementación actual.

---

### ⭐ Sobre el proyecto

Este repositorio reúne el código fuente de una aplicación orientada al aprendizaje interactivo de economía.

Las sugerencias, observaciones y propuestas de mejora son bienvenidas.

---

## 👨‍💻 Créditos y desarrollo

Este proyecto fue desarrollado de manera colaborativa por estudiantes de la **Universidad de La Serena**, como parte de una actividad académica de la asignatura economía de empresas.

### Contribuciones

- **Desarrollo inicial:** implementación de la estructura principal del simulador, interfaz gráfica, representación de oferta y demanda y lógica de equilibrio de mercado.
- **Ampliación y mejoras:** expansión del banco de preguntas, incorporación de niveles de dificultad, selección de cantidad de preguntas y generación de cuestionarios aleatorios sin repeticiones.

El proyecto se encuentra alojado en un repositorio personal de GitHub para facilitar su documentación, mantenimiento y futuras mejoras.

**Institución:** Universidad de La Serena, Chile.

**Año:** 2026.
