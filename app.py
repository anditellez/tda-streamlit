import streamlit as st
import sqlite3
from datetime import datetime

# Conectar a SQLite (se crea si no existe)
conn = sqlite3.connect('tienda.db', check_same_thread=False)
cursor = conn.cursor()

# Crear tablas si no existen
cursor.execute('''
CREATE TABLE IF NOT EXISTS productos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT UNIQUE,
    precio REAL,
    categoria TEXT,
    stock INTEGER
)
''')

cursor.execute('''
CREATE TABLE IF NOT EXISTS ventas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre_producto TEXT,
    cantidad INTEGER,
    total REAL,
    precio_unitario REAL,
    fecha TEXT DEFAULT (datetime('now','localtime'))
)
''')

conn.commit()

st.title("🛍️ Tiendita con SQLite y Streamlit")

menu = st.sidebar.radio("📋 Menú:", [
    "Registrar Producto",
    "Mostrar Productos",
    "Vender Producto",
    "Historial de Ventas",
    "Editar Producto",
    "Eliminar Producto",
])

# -------------------------
# Funciones
# -------------------------

def agregar_producto(nombre, precio, categoria, stock):
    try:
        cursor.execute('INSERT INTO productos (nombre, precio, categoria, stock) VALUES (?, ?, ?, ?)',
                       (nombre, precio, categoria, stock))
        conn.commit()
        st.success(f"Producto '{nombre}' registrado.")
    except sqlite3.IntegrityError:
        st.error("⚠️ El producto ya existe.")

def obtener_productos():
    cursor.execute('SELECT * FROM productos')
    return cursor.fetchall()

def actualizar_producto(id, nombre, precio, categoria, stock):
    cursor.execute('''
    UPDATE productos SET nombre = ?, precio = ?, categoria = ?, stock = ? WHERE id = ?
    ''', (nombre, precio, categoria, stock, id))
    conn.commit()
    st.success(f"Producto '{nombre}' actualizado.")

def eliminar_producto(id):
    cursor.execute('DELETE FROM productos WHERE id = ?', (id,))
    conn.commit()
    st.success("Producto eliminado.")

def registrar_venta(nombre_producto, cantidad, total, precio_unitario):
    cursor.execute('''
    INSERT INTO ventas (nombre_producto, cantidad, total, precio_unitario) VALUES (?, ?, ?, ?)
    ''', (nombre_producto, cantidad, total, precio_unitario))
    conn.commit()

def obtener_ventas():
    cursor.execute('SELECT * FROM ventas ORDER BY fecha DESC')
    return cursor.fetchall()

# -------------------------
# Opciones del menú
# -------------------------

if menu == "Registrar Producto":
    st.subheader("Registrar nuevo producto")
    with st.form("form_registrar"):
        nombre = st.text_input("Nombre").lower()
        precio = st.number_input("Precio", min_value=0.0, step=0.5)
        categoria = st.text_input("Categoría")
        stock = st.number_input("Stock", min_value=0, step=1)
        enviar = st.form_submit_button("Registrar")

        if enviar:
            if not nombre:
                st.error("El nombre no puede estar vacío.")
            else:
                agregar_producto(nombre, precio, categoria, stock)

elif menu == "Mostrar Productos":
    st.subheader("Lista de productos")
    productos = obtener_productos()
    if not productos:
        st.info("No hay productos registrados.")
    else:
        for prod in productos:
            st.markdown(f"**{prod[1].capitalize()}** — Precio: ${prod[2]} — Categoría: {prod[3]} — Stock: {prod[4]}")

elif menu == "Vender Producto":
    st.subheader("Vender producto")
    productos = obtener_productos()
    productos_con_stock = [p for p in productos if p[4] > 0]

    if not productos_con_stock:
        st.info("No hay productos disponibles para la venta.")
    else:
        nombres = [p[1] for p in productos_con_stock]
        seleccionado = st.selectbox("Selecciona un producto", nombres)

        producto = next(p for p in productos_con_stock if p[1] == seleccionado)

        st.write(f"Precio: ${producto[2]}")
        st.write(f"Stock disponible: {producto[4]}")

        cantidad = st.number_input("Cantidad a vender", min_value=1, max_value=producto[4], step=1)

        if st.button("Realizar venta"):
            total = producto[2] * cantidad
            # Actualizar stock
            nuevo_stock = producto[4] - cantidad
            actualizar_producto(producto[0], producto[1], producto[2], producto[3], nuevo_stock)
            # Registrar venta
            registrar_venta(producto[1], cantidad, total, producto[2])
            st.success(f"Venta realizada. Total: ${total:.2f}")

elif menu == "Historial de Ventas":
    st.subheader("Historial de ventas")
    ventas = obtener_ventas()
    if not ventas:
        st.info("No hay ventas registradas.")
    else:
        total_ventas = 0
        for v in ventas:
            st.markdown(f"**{v[1].capitalize()}** - Cantidad: {v[2]} - Total: ${v[3]:.2f} - Precio unitario: ${v[4]:.2f} - Fecha: {v[5]}")
            total_ventas += v[3]
        st.markdown("---")
        st.markdown(f"### Total acumulado de ventas: ${total_ventas:.2f}")

elif menu == "Editar Producto":
    st.subheader("Editar producto")
    productos = obtener_productos()
    if not productos:
        st.info("No hay productos para editar.")
    else:
        nombres = [p[1] for p in productos]
        seleccionado = st.selectbox("Selecciona un producto para editar", nombres)
        producto = next(p for p in productos if p[1] == seleccionado)

        with st.form("form_editar"):
            nuevo_nombre = st.text_input("Nombre", value=producto[1]).lower()
            nuevo_precio = st.number_input("Precio", min_value=0.0, value=producto[2], step=0.5)
            nueva_categoria = st.text_input("Categoría", value=producto[3])
            nuevo_stock = st.number_input("Stock", min_value=0, value=producto[4], step=1)
            enviar = st.form_submit_button("Guardar cambios")

            if enviar:
                actualizar_producto(producto[0], nuevo_nombre, nuevo_precio, nueva_categoria, nuevo_stock)

elif menu == "Eliminar Producto":
    st.subheader("Eliminar producto")
    productos = obtener_productos()
    if not productos:
        st.info("No hay productos para eliminar.")
    else:
        nombres = [p[1] for p in productos]
        seleccionado = st.selectbox("Selecciona un producto para eliminar", nombres)
        if st.button("Eliminar producto"):
            producto = next(p for p in productos if p[1] == seleccionado)
            eliminar_producto(producto[0])

# Cerrar conexión al salir (opcional, Streamlit mantiene proceso vivo)
#conn.close()
