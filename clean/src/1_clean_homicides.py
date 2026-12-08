#
# Author: SW
# Maintainer(s): SW
# License: MIT License, Sierra Wells 2026
# ---------------------------------------------
#
# Limpieza de los homicidios de las Estadísticas de Defunciones Registradas
# (EDR) del INEGI. Se seleccionan los homicidios ocurridos de 2021 a 2025 y se
# cuentan por municipio de ocurrencia, año de ocurrencia y sexo de la víctima.
#
# Entrada:
#   clean/input/defun21.dbf a DEFUN25.dbf: microdatos de las EDR, una base por
#       año de registro.
#   clean/hand/new_municipalities.yaml: municipios creados después del Censo
#       2020 -> municipio "padre" de 2020.
#
# Salida:
#   clean/output/1_clean_homicides.csv: homicidios (homicides) por municipio
#       (cve_mun), año de ocurrencia (year) y sexo (sex: men, women o
#       unknown). Solo están las combinaciones con al menos un homicidio.
#
# Uso (desde cualquier carpeta): python3 clean/src/1_clean_homicides.py

# TODO

# Librerías
from pathlib import Path

import pandas as pd
import pyogrio
import yaml

# Rutas, construidas a partir de la ubicación de este archivo
# (final_project/clean/src/1_clean_homicides.py), para que el script se pueda
# correr desde cualquier carpeta
TASK_DIR = Path(__file__).resolve().parents[1]
INPUT_DIR = TASK_DIR / 'input'
HAND_DIR = TASK_DIR / 'hand'
OUTPUT_FILE = TASK_DIR / 'output' / '1_clean_homicides.csv'

# Municipios creados después del Censo 2020 -> municipio padre
with open(HAND_DIR / 'new_municipalities.yaml', encoding='utf-8') as file:
    PARENT_OF = yaml.safe_load(file)

# Años de ocurrencia que se conservan
YEARS = list(range(2021, 2026))

# Años de registro de las bases que se leen (archivos DEFUNAA.dbf). Las bases
# son por año de registro: un homicidio ocurrido en un año solo puede
# registrarse ese año o después. Algunos homicidios ocurridos en 2025 se
# registrarán en 2026; cuando el INEGI publique las EDR 2026 (alrededor de
# noviembre de 2027), se puede agregar 2026 aquí.
REGISTRATION_YEARS = list(range(2021, 2026))

# Variables que se leen. Según las descripciones de las bases, el tipo de
# defunción se llama PRESUNTO en la base de 2021 y TIPO_DEFUN desde 2022, con
# los mismos códigos
COLUMNS = ['ENT_OCURR', 'MUN_OCURR', 'ANIO_OCUR', 'SEXO']
DEATH_TYPE_NAMES = ['TIPO_DEFUN', 'PRESUNTO']

# TIPO_DEFUN (PRESUNTO) == 2 es "Homicidio"
HOMICIDE_CODE = 2

# Códigos de ENT_OCURR para defunciones ocurridas fuera de México
# (01 a 32 son las entidades federativas):
# 33 Estados Unidos, 34 otros países de Latinoamérica, 35 otros países
ABROAD_CODES = ['33', '34', '35']

# Códigos de "no especificado"
NA_CODES = {
    'ent_ocurr': '99',
    'mun_ocurr': '999',
    'anio_ocur': 9999,
}

# Códigos de SEXO: 1 hombre, 2 mujer, 9 no especificado
SEX_NAMES = {1: 'men', 2: 'women', 9: 'unknown'}


def read_homicides():
    """Lee las bases de los años de registro y junta solo los homicidios."""
    homicides_by_year = []
    for registration_year in REGISTRATION_YEARS:
        # El nombre del archivo cambia entre años (defun21.dbf, DEFUN22.dbf),
        # así que se busca sin importar mayúsculas
        file_name = f'DEFUN{str(registration_year)[2:]}.DBF'
        dbf_path = [path for path in INPUT_DIR.iterdir()
                    if path.name.upper() == file_name][0]

        # Nombre del tipo de defunción en este año
        fields = pyogrio.read_info(dbf_path)['fields']
        death_type = [name for name in DEATH_TYPE_NAMES if name in fields][0]

        deaths_year = pyogrio.read_dataframe(
            dbf_path, columns=COLUMNS + [death_type], read_geometry=False
        )

        # pyogrio no avisa si falta una columna (y las regresa en el orden
        # del archivo), así que se revisa
        assert set(deaths_year.columns) == set(COLUMNS + [death_type]), \
            f'Faltan columnas en {registration_year}'

        # Para no guardar cada base completa, se seleccionan solo los
        # homicidios
        is_homicide = deaths_year[death_type] == HOMICIDE_CODE
        homicides_year = deaths_year.loc[is_homicide, COLUMNS].copy()
        homicides_year['ANIO_REGIS'] = registration_year
        homicides_by_year.append(homicides_year)
        print(f'{registration_year}: {len(deaths_year):,} defunciones, '
              f'{len(homicides_year):,} homicidios ({death_type})')

    homicides = pd.concat(homicides_by_year, ignore_index=True)

    # Nombres de columnas en minúsculas
    homicides.columns = homicides.columns.str.lower()
    return homicides


def filter_occurrence(homicides):
    """Conserva los homicidios ocurridos en México en YEARS, con entidad y
    municipio especificados, y agrega la clave de municipio (cve_mun)."""
    # Los valores "no especificado" se codifican como NA
    homicides['anio_ocur'] = (homicides['anio_ocur'].astype('Int64')
                              .replace(NA_CODES['anio_ocur'], pd.NA))
    homicides['ent_ocurr'] = (homicides['ent_ocurr']
                              .replace(NA_CODES['ent_ocurr'], pd.NA))
    homicides['mun_ocurr'] = (homicides['mun_ocurr']
                              .replace(NA_CODES['mun_ocurr'], pd.NA))

    # Condiciones que deben cumplirse todas
    abroad = homicides['ent_ocurr'].isin(ABROAD_CODES)
    in_years = homicides['anio_ocur'].isin(YEARS)
    has_ent = homicides['ent_ocurr'].notna()
    has_mun = homicides['mun_ocurr'].notna()

    # Cuántos homicidios se pierden por cada condición
    print('Ocurridos fuera de México:', abroad.sum())
    print(f'Año de ocurrencia fuera de {YEARS[0]}-{YEARS[-1]}:',
          (~in_years).sum())
    print('Sin entidad:', (~has_ent).sum())
    print('Sin municipio:', (~has_mun).sum())

    homicides_clean = homicides.loc[~abroad & in_years & has_ent & has_mun].copy()

    # Clave de municipio (5 dígitos: 2 de la entidad y 3 del municipio)
    homicides_clean['cve_mun'] = (homicides_clean['ent_ocurr']
                                  + homicides_clean['mun_ocurr'])

    # Revisión: todas las claves de municipio tienen 5 dígitos
    assert homicides_clean['cve_mun'].str.fullmatch(r'\d{5}').all()

    print(f'Homicidios ocurridos de {YEARS[0]} a {YEARS[-1]} con entidad y '
          f'municipio especificados: {len(homicides_clean):,}')

    # Homicidios por año de ocurrencia y año de registro. La mayoría se
    # registra el mismo año en que ocurre; los de 2025 registrados en 2026
    # todavía no están
    print(pd.crosstab(homicides_clean['anio_ocur'],
                      homicides_clean['anio_regis'], margins=True))
    return homicides_clean


def count_by_municipality(homicides_clean):
    """Cuenta los homicidios por municipio de 2020, año y sexo."""
    # Se reemplaza la clave de cada municipio nuevo por la de su municipio
    # padre de 2020
    in_new = homicides_clean['cve_mun'].isin(PARENT_OF.keys())
    print('Homicidios en municipios creados después de 2020:', in_new.sum())
    homicides_clean['cve_mun'] = homicides_clean['cve_mun'].replace(PARENT_OF)

    # Sexo con nombre (men, women, unknown) y año como entero
    assert homicides_clean['sexo'].isin(SEX_NAMES.keys()).all()
    homicides_clean['sex'] = homicides_clean['sexo'].map(SEX_NAMES)
    homicides_clean['year'] = homicides_clean['anio_ocur'].astype(int)

    # Homicidios por año y sexo
    print(pd.crosstab(homicides_clean['year'], homicides_clean['sex'],
                      margins=True))

    # Homicidios por municipio, año y sexo. Solo las combinaciones con al
    # menos un homicidio; los ceros se agregan en write
    homicides_mun = (
        homicides_clean.groupby(['cve_mun', 'year', 'sex']).size()
        .rename('homicides')
        .reset_index()
    )

    # Revisión: el total coincide con los homicidios que se conservan
    assert homicides_mun['homicides'].sum() == len(homicides_clean)
    return homicides_mun


def main():
    # 1. Leer las bases y seleccionar los homicidios
    homicides = read_homicides()

    # 2. Filtrar por lugar y año de ocurrencia
    homicides_clean = filter_occurrence(homicides)

    # 3. Contar homicidios por municipio, año y sexo
    homicides_mun = count_by_municipality(homicides_clean)

    # 4. Guardar resultados
    homicides_mun.to_csv(OUTPUT_FILE, index=False)


if __name__ == '__main__':
    main()

# done.
