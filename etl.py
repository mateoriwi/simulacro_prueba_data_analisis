import pandas as pd
import numpy as np
import psycopg2
import sqlalchemy
from sqlalchemy import create_engine

# Importar datos
clean_df = pd.read_csv("data/ventas_novamarket_2000.csv")
raw_df = pd.read_csv("data/ventas_novamarket_2000.csv")

#Intentando buscar que se puede cambiar
print("\nDimensiones:")
print(clean_df.shape)   

print("\nColumnas:")
print(clean_df.columns.tolist())

print("\nTipos de datos:")
print(clean_df.dtypes)

print("\nValores nulos:")
print(clean_df.isnull().sum())

print("\nDuplicados:")
print(clean_df.duplicated().sum())

# Transformación de Datos
# Aquí la columna fecha que era "str" se cambia a datetime para cumplir con el estándar
clean_df["fecha"] = pd.to_datetime(
    clean_df["fecha"],
    format="%d/%m/%Y",
    errors="coerce"
)

print("\nNulos después de convertir la fecha:")
print(clean_df["fecha"].isnull().sum())

print("\nfilas con nat")
print(clean_df[clean_df["fecha"].isnull()])

print("\nFechas antes de convertir a datetime")
print(raw_df.loc[raw_df["id_venta"].isin([101211, 100979, 101698, 100422, 101858, 101254, 100036, 101708, 100393, 100460])])

print(clean_df.shape)
print((10 / 2025) * 100)

# Los datos se dejarán en NaT en el clean_df debido a que no se puede recuperar las fechas originales

print(clean_df["cantidad"].unique())

print(clean_df[clean_df["cantidad"] < 0])

clean_df = clean_df[clean_df["cantidad"] >= 0]

print(clean_df.shape)

clean_df["cantidad"] = clean_df["cantidad"].astype(int)

print(clean_df["precio_unitario"].dtype)

print(clean_df["precio_unitario"].head(20))

resultado = pd.to_numeric(
    clean_df["precio_unitario"],
    errors="coerce"
)

print(resultado.isnull().sum())

filtrado = resultado[resultado.isnull()]
print(filtrado)

print(raw_df.loc[filtrado.index, "precio_unitario"])

clean_df["precio_unitario"] = clean_df["precio_unitario"].str.replace(",", "")

print(clean_df.loc[filtrado.index, "precio_unitario"])

temp = pd.to_numeric(clean_df["precio_unitario"])
print(temp.isnull().sum())

clean_df["precio_unitario"] = pd.to_numeric(clean_df["precio_unitario"])
print(clean_df["precio_unitario"])


print(clean_df[clean_df.duplicated()])

print(raw_df.head(500))

clean_df["ciudad"] = clean_df["ciudad"].str.lower().str.strip().str.normalize("NFKD").str.encode("ascii", errors="ignore").str.decode("utf-8")
clean_df["ciudad"] = clean_df["ciudad"].replace({
    "bogota": "Bogotá",
    "medellin": "Medellín",
    "cali" : "Cali",
    "barranquilla" : "Barranquilla",
    "cartagena" : "Cartagena",
    "bucaramanga": "Bucaramanga",
    "desconocido": "Desconocido",
})

clean_df["metodo_pago"] = clean_df["metodo_pago"].str.lower().str.strip().str.normalize("NFKD").str.encode("ascii", errors="ignore").str.decode("utf-8")
clean_df["metodo_pago"] = clean_df["metodo_pago"].replace({
    "efectivo": "Efectivo",
    "tarjeta": "Tarjeta",
    "transferencia": "Transferencia",
    "pse": "PSE",
    "desconocido": "Desconocido"
})

clean_df["categoria"] = clean_df["categoria"].str.lower().str.strip().str.normalize("NFKD").str.encode("ascii", errors="ignore").str.decode("utf-8")
clean_df["categoria"] = clean_df["categoria"].replace({
    "electronica": "Electrónica",
    "oficina": "Oficina",
    "accesorios": "Accesorios",
})


print(clean_df["categoria"].unique())
print(clean_df["ciudad"].unique())
print(clean_df["metodo_pago"].unique())

print("\nNulos después de la limpieza:")
print(clean_df.isnull().sum())

print("\nDuplicados después de la limpieza:")
print(clean_df.duplicated().sum())

print(clean_df[clean_df.duplicated(keep=False)])

clean_df = clean_df.drop_duplicates()

print(clean_df.duplicated().sum())

print(clean_df.shape)

clean_df["ciudad"] = clean_df["ciudad"].fillna("Desconocido")
clean_df["cliente"] = clean_df["cliente"].fillna("Desconocido")
clean_df["vendedor"] = clean_df["vendedor"].fillna("Desconocido")

print(clean_df.duplicated().sum())

print(clean_df["cliente"].unique())
print(clean_df["producto"].unique())
print(clean_df["vendedor"].unique())

clean_df["cliente"] = clean_df["cliente"].str.title().str.strip().str.normalize("NFKD").str.encode("ascii", errors="ignore").str.decode("utf-8")
print(clean_df["cliente"].unique())

clean_df["producto"] = clean_df["producto"].str.title().str.strip().str.normalize("NFKD").str.encode("ascii", errors="ignore").str.decode("utf-8")
print(clean_df["producto"].unique())

clean_df["vendedor"] = clean_df["vendedor"].str.title().str.strip().str.normalize("NFKD").str.encode("ascii", errors="ignore").str.decode("utf-8")
print(clean_df["producto"].unique())

print(clean_df["cliente"].unique())
print(clean_df["producto"].unique())
print(clean_df["vendedor"].unique())


print("\nNulos:")
print(clean_df.isnull().sum())

print("\nDuplicados:")
print(clean_df.duplicated().sum())

print("\nTipos:")
print(clean_df.dtypes)

print("Cantidad negativas:", (clean_df["cantidad"] < 0).sum())

print("Categorías:", clean_df["categoria"].unique())
print("Ciudades:", clean_df["ciudad"].unique())
print("Métodos de pago:", clean_df["metodo_pago"].unique())

clean_df["ingreso"] = (clean_df["precio_unitario"] * clean_df["cantidad"])
print(clean_df["ingreso"])

print(clean_df[["cantidad", "precio_unitario", "ingreso"]].head())

print(clean_df["ingreso"].isnull().sum())

print("Ingresos negativos:", (clean_df["ingreso"] < 0).sum())

print("Precios negativos:", (clean_df["precio_unitario"] < 0).sum())

print("Tamaño final:", clean_df.shape)
print("Duplicados:", clean_df.duplicated().sum())

ciudades_df = clean_df[["ciudad"]].drop_duplicates()

ciudades_df = ciudades_df.reset_index(drop=True)

ciudades_df["id_ciudad"] = ciudades_df.index + 1

ciudades_df = ciudades_df[["id_ciudad", "ciudad"]]

print(ciudades_df)

clientes_df = clean_df[["cliente"]].drop_duplicates()

clientes_df = clientes_df.reset_index(drop=True)

clientes_df["id_cliente"] = clientes_df.index + 1

clientes_df = clientes_df[["id_cliente", "cliente"]]

print(clientes_df)

categorias_df = clean_df[["categoria"]].drop_duplicates()

categorias_df = categorias_df.reset_index(drop=True)

categorias_df["id_categoria"] = categorias_df.index + 1

categorias_df = categorias_df[["id_categoria", "categoria"]]

print(categorias_df)

# ============================================================
# PRODUCTOS
# ============================================================

productos_df = clean_df[["producto", "categoria"]].drop_duplicates()

productos_df = productos_df.merge(
    categorias_df,
    on="categoria",
    how="left"
)

productos_df = productos_df.drop("categoria", axis=1)

productos_df = productos_df.reset_index(drop=True)

productos_df["id_producto"] = productos_df.index + 1

productos_df = productos_df[
    ["id_producto", "producto", "id_categoria"]
]


# ============================================================
# VENDEDORES
# ============================================================

vendedores_df = clean_df[["vendedor"]].drop_duplicates()

vendedores_df = vendedores_df.reset_index(drop=True)

vendedores_df["id_vendedor"] = vendedores_df.index + 1

vendedores_df = vendedores_df[
    ["id_vendedor", "vendedor"]
]


# ============================================================
# MÉTODOS DE PAGO
# ============================================================

metodos_pago_df = clean_df[["metodo_pago"]].drop_duplicates()

metodos_pago_df = metodos_pago_df.reset_index(drop=True)

metodos_pago_df["id_metodo_pago"] = metodos_pago_df.index + 1

metodos_pago_df = metodos_pago_df[
    ["id_metodo_pago", "metodo_pago"]
]


# ============================================================
# TRANSACCIONES
# ============================================================

transacciones_df = clean_df[
    [
        "id_venta",
        "fecha",
        "cliente",
        "ciudad",
        "cantidad",
        "metodo_pago",
        "producto",
        "vendedor",
        "precio_unitario",
        "ingreso"
    ]
].copy()


# Agregar id_cliente
transacciones_df = transacciones_df.merge(
    clientes_df,
    on="cliente",
    how="left"
)


# Agregar id_ciudad
transacciones_df = transacciones_df.merge(
    ciudades_df,
    on="ciudad",
    how="left"
)


# Agregar id_producto
transacciones_df = transacciones_df.merge(
    productos_df,
    on="producto",
    how="left"
)


# Agregar id_vendedor
transacciones_df = transacciones_df.merge(
    vendedores_df,
    on="vendedor",
    how="left"
)


# Agregar id_metodo_pago
transacciones_df = transacciones_df.merge(
    metodos_pago_df,
    on="metodo_pago",
    how="left"
)


# Eliminar columnas de texto que ya fueron reemplazadas por IDs
transacciones_df = transacciones_df.drop(
    [
        "cliente",
        "ciudad",
        "producto",
        "vendedor",
        "metodo_pago"
    ],
    axis=1
)


# Renombrar la PK
transacciones_df = transacciones_df.rename(
    columns={"id_venta": "id_transaccion"}
)


# Orden final
transacciones_df = transacciones_df[
    [
        "id_transaccion",
        "fecha",
        "id_cliente",
        "id_ciudad",
        "cantidad",
        "id_metodo_pago",
        "id_producto",
        "id_vendedor",
        "precio_unitario",
        "ingreso"
    ]
]


# ============================================================
# SEGUNDA COLUMNA DERIVADA
# ============================================================

transacciones_df["año"] = transacciones_df["fecha"].dt.year


# ============================================================
# VALIDACIÓN FINAL
# ============================================================

print("\n========== TABLAS NORMALIZADAS ==========")

print("\nCIUDADES")
print(ciudades_df)

print("\nCLIENTES")
print(clientes_df)

print("\nCATEGORÍAS")
print(categorias_df)

print("\nPRODUCTOS")
print(productos_df)

print("\nVENDEDORES")
print(vendedores_df)

print("\nMÉTODOS DE PAGO")
print(metodos_pago_df)

print("\nTRANSACCIONES")
print(transacciones_df.head())

print("\n========== VALIDACIÓN FINAL ==========")

print("Filas transacciones:", len(transacciones_df))
print("Duplicados:", transacciones_df.duplicated().sum())

print("\nNulos:")
print(transacciones_df.isnull().sum())

print("\nCantidad negativas:",
      (transacciones_df["cantidad"] < 0).sum())

print("Precios negativos:",
      (transacciones_df["precio_unitario"] < 0).sum())

print("Ingresos negativos:",
      (transacciones_df["ingreso"] < 0).sum())