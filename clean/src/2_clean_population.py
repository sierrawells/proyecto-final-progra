#
# Author: SW
# Maintainer(s): SW
# License: MIT License, Sierra Wells 2026
# ---------------------------------------------
#
# Limpieza de la población del Censo de Población y Vivienda 2020 del INEGI.
# A partir de los principales resultados por localidad (ITER), se obtiene la
# población de hombres, de mujeres y total de cada municipio, con los nombres
# de la entidad y del municipio.
#
# Entrada:
#   clean/input/ITER_NALCSV20.csv: ITER nacional del Censo 2020.
#
# Salida:
#   clean/output/2_clean_population.csv: población de hombres (pop_men), de
#       mujeres (pop_women) y total (pop_total) por municipio (cve_mun), con
#       los nombres de la entidad (nom_ent) y del municipio (nom_mun).
#
# Uso (desde cualquier carpeta): python3 clean/src/2_clean_population.py

# TODO

# Librerías
from pathlib import Path

import pandas as pd

# Rutas, construidas a partir de la ubicación de este archivo
# (final_project/clean/src/2_clean_population.py), para que el script se pueda
# correr desde cualquier carpeta
TASK_DIR = Path(__file__).resolve().parents[1]
INPUT_FILE = TASK_DIR / 'input' / 'ITER_NALCSV20.csv'
OUTPUT_FILE = TASK_DIR / 'output' / '2_clean_population.csv'

# Municipios de México en el Censo 2020
N_MUNICIPALITIES = 2469

# Columnas de población (total, mujeres, hombres)
POP_COLUMNS = ['POBTOT', 'POBFEM', 'POBMAS']


def read_municipal_totals():
    """Lee el ITER y se queda con los renglones de totales por municipio."""
    # Todas las columnas se leen como texto para no perder los ceros a la
    # izquierda de las claves
    census = pd.read_csv(
        INPUT_FILE,
        usecols=['ENTIDAD', 'NOM_ENT', 'MUN', 'NOM_MUN', 'LOC'] + POP_COLUMNS,
        dtype=str,
        encoding='utf-8-sig',
    )

    # El ITER tiene una fila por localidad y, además, filas con totales:
    # MUN == '000' es el total de cada entidad (y, con ENTIDAD == '00', el
    # total nacional); LOC == '0000' es el total de cada municipio
    is_mun_total = (census['MUN'] != '000') & (census['LOC'] == '0000')
    census_mun = census.loc[is_mun_total].copy()

    # Clave de municipio (5 dígitos: 2 de la entidad y 3 del municipio)
    census_mun['cve_mun'] = census_mun['ENTIDAD'] + census_mun['MUN']
    census_mun[POP_COLUMNS] = census_mun[POP_COLUMNS].apply(pd.to_numeric)
    census_mun = census_mun.set_index('cve_mun')

    # Revisiones: un renglón por municipio, sin faltantes,
    # mujeres + hombres = total, y la suma de los municipios es el total
    # nacional
    national = (census.loc[census['ENTIDAD'] == '00', POP_COLUMNS]
                .iloc[0].astype(int))
    assert len(census_mun) == N_MUNICIPALITIES and census_mun.index.is_unique
    assert census_mun[POP_COLUMNS].notna().all().all()
    assert (census_mun['POBFEM'] + census_mun['POBMAS']
            == census_mun['POBTOT']).all()
    assert (census_mun[POP_COLUMNS].sum() == national).all()
    return census_mun


def main():
    # 1. Leer los totales por municipio del Censo 2020
    census_mun = read_municipal_totals()

    # 2. Población por municipio y sexo, con nombres de columnas del proyecto
    population = (
        census_mun[['NOM_ENT', 'NOM_MUN', 'POBMAS', 'POBFEM', 'POBTOT']]
        .rename(columns={'NOM_ENT': 'nom_ent', 'NOM_MUN': 'nom_mun',
                         'POBMAS': 'pop_men', 'POBFEM': 'pop_women',
                         'POBTOT': 'pop_total'})
        .rename_axis('cve_mun')
        .reset_index()
    )
    print(f'{len(population):,} municipios, '
          f'{population["pop_total"].sum():,} habitantes')

    # 3. Guardar resultados
    population.to_csv(OUTPUT_FILE, index=False)


if __name__ == '__main__':
    main()

# done.
