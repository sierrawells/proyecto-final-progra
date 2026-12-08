# Concentración espacial de los asesinatos de hombres y de mujeres en México

## Descripción

Proyecto final de la clase de Programación (Geointeligencia Computacional) de
la Maestría en Ciencias de Información Geoespacial. Analiza si los homicidios
de hombres y de mujeres se concentran espacialmente de la misma forma en los
2,469 municipios de México de 2021 a 2025, con los índices de Moran global y
local, y compara los *hot spots* de ambos sexos con mapas interactivos de
`folium`. Usa los homicidios de las Estadísticas de Defunciones Registradas
(EDR) del INEGI, la población del Censo de Población y Vivienda 2020 y la capa
municipal del Marco Geoestadístico 2020 del INEGI. El resultado es un notebook
explicativo con la estructura de un artículo.

Presentación: [Google Slides](https://docs.google.com/presentation/d/1-UVy_ItnaFM_UEfD39T6bkmLc5bDedfiE35SxKTVQhw/edit?usp=sharing)

El proyecto está organizado en dos tareas: `clean` y `write`.

## Directorios principales

* `clean`: limpia y resume las fuentes por municipio (clave de 5 dígitos
  `cve_mun`). Los municipios son los 2,469 del Censo 2020 (los mismos del
  Marco Geoestadístico 2020); los homicidios ocurridos en municipios creados
  después se asignan a su municipio "padre" según
  `hand/new_municipalities.yaml`.
  * `1_clean_homicides.ipynb`: homicidios ocurridos de 2021 a 2025 por
    municipio y año de ocurrencia y sexo de la víctima (EDR, bases de registro
    de 2021 a 2025).
  * `2_clean_population.ipynb`: población de hombres, de mujeres y total por
    municipio del Censo 2020 (ITER), con los nombres de la entidad y del
    municipio.
* `write`: `src/1_final_project.ipynb` es el documento final. Calcula las tasas
  anuales promedio de homicidio de cada sexo, construye el grafo de vecindad
  de los municipios (`networkx`) y la matriz $W$, calcula los índices de Moran
  global y local, y genera los mapas de `folium` (que también se guardan como
  HTML en `write/output/`).

## Organización de los directorios

Cada tarea es una carpeta independiente con algunos o todos estos
subdirectorios:

* `input/`: archivos que lee la tarea. Los datos de una tarea anterior son
  enlaces simbólicos ("symlinks") relativos al `output/` de esa tarea; por
  ejemplo, `write/input/1_clean_homicides.csv` apunta a
  `clean/output/1_clean_homicides.csv`. Los datos crudos del INEGI van en
  `clean/input/`, salvo la capa municipal del Marco Geoestadístico, que va en
  `write/input/`. Nada en `input/` se edita a mano ni con código.
* `src/`: notebooks de Jupyter que convierten `input/` en `output/`. Se
  numeran en el orden en que corren (`src/1_...`, luego `src/2_...`), y cada
  archivo de salida empieza con el número del notebook que lo generó.
* `output/`: todo lo que genera el código. Si se borra y se vuelve a correr el
  código, se regenera por completo.
* `hand/`: archivos yaml que se editan a mano (tablas de equivalencias) y que
  lee el código, para que esos valores no estén fijos en el código.

### Almacenamiento de datos

Los datos se guardan localmente. Los datos crudos del INEGI (`clean/input/` y
`write/input/00mun.*`) no se suben a git (ver `.gitignore`). Los CSV limpios
(`clean/output/`) y los mapas (`write/output/`) sí se suben.

## Reproducir / actualizar los datos

Requisitos: Python 3 con Jupyter, `pandas`, `pyogrio`, `pyyaml`, `geopandas`,
`libpysal`, `esda`, `networkx`, `folium` y `matplotlib`.

1. Descargar los datos crudos del INEGI:
   * EDR 2021 a 2025: de los [microdatos de mortalidad](https://www.inegi.org.mx/programas/edr/#microdatos),
     descargar las bases de 2021 a 2025 en formato DBF y guardar
     `defun21.dbf` a `DEFUN25.dbf` en `clean/input/` (y, si se quiere, las
     descripciones de las bases en `clean/doc/`).
   * Censo 2020: del [ITER](https://www.inegi.org.mx/programas/ccpv/2020/#microdatos)
     nacional en CSV, guardar `ITER_NALCSV20.csv` en `clean/input/`.
   * [Marco Geoestadístico. Censo de Población y Vivienda 2020](https://www.inegi.org.mx/app/biblioteca/ficha.html?upc=889463807469):
     copiar la capa municipal (`conjunto_de_datos/00mun.*`) a `write/input/`.
2. Correr en orden los notebooks de `clean/src/` (`1_...`, `2_...`) y luego
   `write/src/1_final_project.ipynb`, desde su carpeta `src/`.

Si cambian los años, cambiar `YEARS` y `REGISTRATION_YEARS` al inicio de
`clean/src/1_clean_homicides.ipynb` (y descargar las bases DEFUN de esos años
de registro) y `YEARS` al inicio de `write/src/1_final_project.ipynb`.

Para agregar los homicidios de 2025 registrados en 2026 (cuando el INEGI
publique las EDR 2026, alrededor de noviembre de 2027): agregar 2026 a
`REGISTRATION_YEARS` al inicio de `clean/src/1_clean_homicides.ipynb`, guardar
`DEFUN26.dbf` en `clean/input/` y volver a correr
`clean/src/1_clean_homicides.ipynb` y `write/src/1_final_project.ipynb`.

## Licencia y contacto

Este proyecto tiene licencia MIT; ver `LICENSE`.

Para dudas sobre este proyecto, contactar a Sierra Wells en
sierrawells@gmail.com.
