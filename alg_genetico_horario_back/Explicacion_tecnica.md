# Explicación técnica (Algoritmo Genético - Optimización de horario de estudio)

## 1. Función objetivo

La función objetivo del problema consiste en **maximizar la calidad del horario de estudio semanal** a partir de la asignación de bloques de estudio a las materias disponibles, favoreciendo especialmente aquellas materias que el estudiante considera más exigentes o prioritarias. En la implementación, este criterio se formaliza mediante una función de evaluación (fitness) definida como: **fitness = rendimiento_total − penalizaciones**. El rendimiento_total aumenta cuando se asignan bloques a materias con mayor dificultad e importancia, mientras que las penalizaciones disminuyen la puntuación cuando se detectan patrones no deseables, tales como no estudiar materias importantes, concentrar la carga en pocos días o distribuir de forma desigual el estudio entre materias.

## 2. Definición de población

En términos del problema, la **población** es el conjunto de horarios de estudio candidatos que el algoritmo genético mantiene en cada iteración. Cada elemento de la población es un individuo que representa una propuesta completa de organización semanal (es decir, una distribución de estudio en los días y bloques disponibles). En el backend, la población se genera inicialmente de forma aleatoria y, posteriormente, se va refinando generación tras generación mediante selección, cruce y mutación, con el propósito de conservar y combinar las mejores configuraciones observadas.

## 3. Definición del cromosoma

El **cromosoma** es la estructura de datos que codifica un horario semanal completo. Para modelar de forma explícita la distribución por día (requisito necesario para evaluar equilibrio semanal y sobrecarga), el cromosoma se implementó como una lista de longitud **15**, resultado de **5 días × 3 bloques por día**. Cada posición (gen) indica la materia asignada en ese bloque mediante su `subject_id`, y se permite el valor `-1` para representar un bloque **Libre** cuando está habilitada esa opción. Esta codificación permite decodificar el horario directamente en una tabla por día y, además, calcular métricas agregadas como “bloques por materia” (análogas a la representación del enunciado tipo `[2,1,3,0,2,1]`).

## 4. Estrategia de cruce y mutación

La estrategia de **cruce** utilizada es el **cruce de un punto (one-point crossover)**. En este método se seleccionan dos padres y se elige aleatoriamente una posición de corte dentro del cromosoma. A partir de esa posición, los genes del primer padre se combinan con los genes del segundo para producir descendencia. Con ello se busca que los hijos hereden, en un mismo individuo, patrones de asignación que hayan resultado favorables en distintos padres (por ejemplo, un buen balance por días de un padre y una buena asignación por dificultad/importancia del otro). Esta etapa corresponde a la operación principal de recombinación, y se ejecuta con una probabilidad configurada (`crossover_rate`).

La estrategia de **mutación** consiste en recorrer los genes del individuo y, con una probabilidad dada (`mutation_rate`), reemplazar el valor del gen por una nueva asignación aleatoria (una materia o, si aplica, un bloque libre). En el contexto del problema, esto equivale a cambiar aleatoriamente la materia estudiada en un bloque específico del calendario. El objetivo de la mutación es introducir variabilidad y evitar que la población se estanque prematuramente en soluciones locales; de este modo se exploran combinaciones que no necesariamente aparecen por cruce. En conjunto, cruce y mutación permiten explotar soluciones prometedoras (cruce) y, al mismo tiempo, mantener exploración del espacio de búsqueda (mutación).

## 5. Aplicación construida

La solución se implementó como una aplicación cliente-servidor. En el **backend** se utilizó **Python** con **FastAPI** para exponer un endpoint `POST /run` que ejecuta el algoritmo genético y retorna al frontend tanto la mejor solución encontrada como datos auxiliares para visualización (por ejemplo, historial de fitness y estructura del cromosoma). En el **frontend** se utilizó **React** (con Vite) para construir una interfaz que permite ingresar los parámetros del problema, enviar la solicitud al backend y visualizar resultados en tablas y gráficos. Para la representación gráfica se emplea **Chart.js** (mediante `react-chartjs-2`), mostrando tanto la evolución del fitness como la estructura del cromosoma en términos de bloques asignados por materia.
