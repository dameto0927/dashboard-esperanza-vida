# 🌎 ¿Por qué en unos países se vive más que en otros?

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://esperanza-vida-davi.streamlit.app)

Dashboard interactivo sobre la **esperanza de vida en 193 países entre 2000 y 2015**, construido con Python y Streamlit a partir del análisis exploratorio de datos (EDA) de la Tarea 3 del curso *Programación para el análisis de datos* (UNAD).

## Descripción del proyecto

La esperanza de vida al nacer resume en un solo número el efecto de muchos factores: acceso a salud, vacunación, enfermedades como el VIH/SIDA, educación y economía. Este proyecto compara la esperanza de vida de los **países desarrollados** y los **países en desarrollo**, y muestra qué condiciones de salud, educación y economía acompañan a los países donde las personas viven más años.

Se usó el dataset **Life Expectancy (WHO)**, publicado en Kaggle con datos del Observatorio Mundial de la Salud de la OMS y de las Naciones Unidas: 2.938 registros (un país por año) y 22 variables. Se eligió porque combina variables numéricas y categóricas, cubre un periodo de 16 años y trata un tema con impacto directo en las políticas públicas de países como Colombia.

El dashboard **no es un análisis nuevo**: presenta los mismos datos, la misma prueba estadística y los mismos gráficos de la Tarea 3, pero para una audiencia no técnica (tomadores de decisiones). Incluye filtros por tipo de país, periodo y rango de esperanza de vida, una tabla explorable, cinco visualizaciones, la validación estadística explicada en lenguaje claro y una sección de hallazgos.

## Dashboard publicado

👉 **[Ver el dashboard en Streamlit Community Cloud](https://esperanza-vida-davi.streamlit.app)**

![Captura del dashboard](img/dashboard.png)

## Hallazgos principales

1. **Brecha de 12 años:** en los países desarrollados se vive en promedio 79,2 años, frente a 67,1 en los países en desarrollo. La diferencia es estadísticamente significativa (prueba t de Welch, p ≈ 2,3 × 10⁻²⁶).
2. **La brecha se cierra despacio:** pasó de 12,2 años en 2000 a 11,0 años en 2015, porque los países en desarrollo ganaron más años de vida (+5,1) que los desarrollados (+3,9).
3. **Educación e ingresos van de la mano con vivir más:** los años de estudio (r = 0,75) y el índice de composición de ingresos (r = 0,72) son las variables más asociadas con la esperanza de vida; la mortalidad adulta va en sentido contrario (r = −0,70). Son asociaciones, no relaciones de causa y efecto.
4. **El VIH/SIDA rompe la regla:** los países con más VIH (Suazilandia, Lesoto, Zimbabue, Malawi) viven muchos menos años de lo que correspondería a su nivel de ingreso.
5. **Calidad de datos:** la clasificación `Status` tiene errores (Canadá, Francia o Finlandia aparecen como *Developing*) y hay valores imposibles en algunas columnas, por lo que la brecha real probablemente es mayor.

## Estructura del repositorio

```
├── app.py                 # Código principal del dashboard
├── life_expectancy.csv    # Dataset Life Expectancy (WHO)
├── requirements.txt       # Librerías necesarias
├── img/dashboard.png      # Captura de pantalla
└── README.md
```

## Instalación y ejecución local

1. Clonar el repositorio:
   ```bash
   git clone https://github.com/dameto0927/dashboard-esperanza-vida.git
   cd dashboard-esperanza-vida
   ```
2. (Opcional) Crear y activar un entorno virtual:
   ```bash
   python -m venv venv
   venv\Scripts\activate        # Windows
   source venv/bin/activate     # macOS / Linux
   ```
3. Instalar las dependencias:
   ```bash
   pip install -r requirements.txt
   ```
4. Ejecutar el dashboard:
   ```bash
   streamlit run app.py
   ```
5. Abrir en el navegador: http://localhost:8501

## Fuente de los datos

Rajarshi, K. (2018). *Life expectancy (WHO)* [Conjunto de datos]. Kaggle. https://www.kaggle.com/datasets/kumarajarshi/life-expectancy-who

## Autor

- **Estudiante:** David Eduardo Mercado Torregroza
- **Curso:** Programación para el análisis de datos (203008069) — Grupo 203008069_4
- **Programa:** Especialización en Ciencia de Datos y Analítica — ECBTI
- **Universidad:** Universidad Nacional Abierta y a Distancia (UNAD)
- **Fecha:** diciembre de 2026
