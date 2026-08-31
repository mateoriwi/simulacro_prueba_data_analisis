import os
from dotenv import load_dotenv
import pandas as pd
import psycopg2
import sqlalchemy
from sqlalchemy import create_engine


# ============================================================
# EXTRACT
# ============================================================

clean_df = pd.read_csv("data/ventas_novamarket_2000.csv")


# ============================================================
# TRANSFORMACIÓN Y LIMPIEZA
# ============================================================

# Fecha
clean_df["fecha"] = pd.to_datetime(
    clean_df["fecha"],
    format="%d/%m/%Y",
    errors="coerce"
)


# Cantidad
clean_df = clean_df[clean_df["cantidad"] >= 0]
clean_df["cantidad"] = clean_df["cantidad"].astype(int)


# Precio unitario
clean_df["precio_unitario"] = (
    clean_df["precio_unitario"]
    .str.replace(",", "")
)

clean_df["precio_unitario"] = pd.to_numeric(
    clean_df["precio_unitario"]
)


# Eliminar duplicados
clean_df = clean_df.drop_duplicates()


# ============================================================
# LIMPIEZA DE VALORES NULOS
# ============================================================

clean_df["ciudad"] = clean_df["ciudad"].fillna("Desconocido")
clean_df["cliente"] = clean_df["cliente"].fillna("Desconocido")
clean_df["vendedor"] = clean_df["vendedor"].fillna("Desconocido")


# ============================================================
# NORMALIZACIÓN DE CIUDADES
# ============================================================

clean_df["ciudad"] = (
    clean_df["ciudad"]
    .str.lower()
    .str.strip()
    .str.normalize("NFKD")
    .str.encode("ascii", errors="ignore")
    .str.decode("utf-8")
)

clean_df["ciudad"] = clean_df["ciudad"].replace({
    "bogota": "Bogotá",
    "medellin": "Medellín",
    "cali": "Cali",
    "barranquilla": "Barranquilla",
    "cartagena": "Cartagena",
    "bucaramanga": "Bucaramanga",
    "desconocido": "Desconocido"
})


# ============================================================
# NORMALIZACIÓN DE MÉTODOS DE PAGO
# ============================================================

clean_df["metodo_pago"] = (
    clean_df["metodo_pago"]
    .str.lower()
    .str.strip()
    .str.normalize("NFKD")
    .str.encode("ascii", errors="ignore")
    .str.decode("utf-8")
)

clean_df["metodo_pago"] = clean_df["metodo_pago"].replace({
    "efectivo": "Efectivo",
    "tarjeta": "Tarjeta",
    "transferencia": "Transferencia",
    "pse": "PSE",
    "desconocido": "Desconocido"
})


# ============================================================
# NORMALIZACIÓN DE CATEGORÍAS
# ============================================================

clean_df["categoria"] = (
    clean_df["categoria"]
    .str.lower()
    .str.strip()
    .str.normalize("NFKD")
    .str.encode("ascii", errors="ignore")
    .str.decode("utf-8")
)

clean_df["categoria"] = clean_df["categoria"].replace({
    "electronica": "Electrónica",
    "oficina": "Oficina",
    "accesorios": "Accesorios"
})


# ============================================================
# NORMALIZACIÓN DE CLIENTES, PRODUCTOS Y VENDEDORES
# ============================================================

clean_df["cliente"] = (
    clean_df["cliente"]
    .str.title()
    .str.strip()
    .str.normalize("NFKD")
    .str.encode("ascii", errors="ignore")
    .str.decode("utf-8")
)

clean_df["producto"] = (
    clean_df["producto"]
    .str.title()
    .str.strip()
    .str.normalize("NFKD")
    .str.encode("ascii", errors="ignore")
    .str.decode("utf-8")
)

clean_df["vendedor"] = (
    clean_df["vendedor"]
    .str.title()
    .str.strip()
    .str.normalize("NFKD")
    .str.encode("ascii", errors="ignore")
    .str.decode("utf-8")
)


# ============================================================
# COLUMNAS DERIVADAS
# ============================================================

clean_df["ingreso"] = (
    clean_df["precio_unitario"] *
    clean_df["cantidad"]
)

clean_df["anio"] = clean_df["fecha"].dt.year


# ============================================================
# TABLA CIUDADES
# ============================================================

ciudades_df = clean_df[["ciudad"]].drop_duplicates()

ciudades_df = ciudades_df.reset_index(drop=True)

ciudades_df["id_ciudad"] = ciudades_df.index + 1

ciudades_df = ciudades_df[
    ["id_ciudad", "ciudad"]
]


# ============================================================
# TABLA CLIENTES
# ============================================================

clientes_df = clean_df[["cliente"]].drop_duplicates()

clientes_df = clientes_df.reset_index(drop=True)

clientes_df["id_cliente"] = clientes_df.index + 1

clientes_df = clientes_df[
    ["id_cliente", "cliente"]
]


# ============================================================
# TABLA CATEGORÍAS
# ============================================================

categorias_df = clean_df[["categoria"]].drop_duplicates()

categorias_df = categorias_df.reset_index(drop=True)

categorias_df["id_categoria"] = categorias_df.index + 1

categorias_df = categorias_df[
    ["id_categoria", "categoria"]
]


# ============================================================
# TABLA PRODUCTOS
# ============================================================

productos_df = clean_df[
    ["producto", "categoria"]
].drop_duplicates()

productos_df = productos_df.merge(
    categorias_df,
    on="categoria",
    how="left"
)

productos_df = productos_df.drop(
    "categoria",
    axis=1
)

productos_df = productos_df.reset_index(drop=True)

productos_df["id_producto"] = productos_df.index + 1

productos_df = productos_df[
    [
        "id_producto",
        "producto",
        "id_categoria"
    ]
]


# ============================================================
# TABLA VENDEDORES
# ============================================================

vendedores_df = clean_df[["vendedor"]].drop_duplicates()

vendedores_df = vendedores_df.reset_index(drop=True)

vendedores_df["id_vendedor"] = vendedores_df.index + 1

vendedores_df = vendedores_df[
    ["id_vendedor", "vendedor"]
]


# ============================================================
# TABLA MÉTODOS DE PAGO
# ============================================================

metodos_pago_df = clean_df[
    ["metodo_pago"]
].drop_duplicates()

metodos_pago_df = metodos_pago_df.reset_index(drop=True)

metodos_pago_df["id_metodo_pago"] = metodos_pago_df.index + 1

metodos_pago_df = metodos_pago_df[
    ["id_metodo_pago", "metodo_pago"]
]


# ============================================================
# TABLA TRANSACCIONES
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
        "ingreso",
        "anio"
    ]
].copy()


# Agregar ID del cliente
transacciones_df = transacciones_df.merge(
    clientes_df,
    on="cliente",
    how="left"
)


# Agregar ID de ciudad
transacciones_df = transacciones_df.merge(
    ciudades_df,
    on="ciudad",
    how="left"
)


# Agregar ID de producto
transacciones_df = transacciones_df.merge(
    productos_df,
    on="producto",
    how="left"
)


# Agregar ID de vendedor
transacciones_df = transacciones_df.merge(
    vendedores_df,
    on="vendedor",
    how="left"
)


# Agregar ID de método de pago
transacciones_df = transacciones_df.merge(
    metodos_pago_df,
    on="metodo_pago",
    how="left"
)


# Eliminar columnas descriptivas reemplazadas por IDs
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


# Renombrar identificador de venta
transacciones_df = transacciones_df.rename(
    columns={
        "id_venta": "id_transaccion"
    }
)


# Orden final de columnas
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
        "ingreso",
        "anio"
    ]
]

load_dotenv()

password = os.getenv("DB_PASSWORD")

engine = create_engine(
    f"postgresql+psycopg2://postgres:{password}@localhost:5432/novamarket"
)

with engine.connect() as conexion:
    print("¡Conexión exitosa con PostgreSQL!")


transacciones_df = transacciones_df.drop_duplicates(
    subset=["id_transaccion"]
)

transacciones_df.to_sql(
    "transacciones",
    con=engine,
    if_exists="append",
    index=False
)

print("Datos insertados en la tabla 'transacciones'.")