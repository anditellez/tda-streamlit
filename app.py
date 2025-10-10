import streamlit as st
import json
import os

# -------------------------------
# Funciones para manejar archivos JSON
# -------------------------------
def cargar_datos(nombre_archivo):
    if os.path.exists(nombre_archivo):
        with open(nombre_archivo, "r", encoding="utf-8") as archivo:
            return json.load(archivo)
    return []

def guardar_datos(nombre_archivo, datos):
    with open(nombre_archivo, "w", encoding="utf-8") as archivo:
        json.dump(datos, archivo, indent=4)

# -------------------------------
# Inicializamos listas desde archivos JSON
# -------------------------------
if "productos" not in st.session_state:
    st.session_state.productos = cargar_datos("productos.json")

if "ventas" not in st.session_state:
    st.session_state.ventas = cargar_datos("ventas.json")

# -------------------------------
# Título y menú
# -------------------------------
st.title("🛍️ Tiendita Web con Streamlit")

menu = st.sidebar.radio("📋 Selecciona una opción:", [
    "Registrar Producto",
    "Mostrar Productos",
    "Vender Producto",
    "Historial de Ventas",
    "Editar Producto",
    "Eliminar Producto",
    "Buscar por Categoría"
])

# -------------------------------
# REGISTRAR PRODUCTO
# -------------------------------
if menu == "Registrar Producto":
    st.subheader("📝 Registrar nuevo producto")

    with st.form("registro_producto"):
        nombre = st.text_input("Nombre del producto").lower()
        precio = st.number_input("Precio del producto", min_value=0.0, step=0.5)
        categoria = st.text_input("Categoría")
        stock = st.number_input("Cantidad en stock", min_value=0, step=1)

        submitted = st.form_submit_button("Registrar")

        if submitted:
            if not nombre:
                st.error("❌ El nombre del producto no puede estar vacío.")
            else:
                producto = {
                    "nombre": nombre,
                    "precio": precio,
                    "categoria": categoria,
                    "stock": stock
                }
                st.session_state.productos.append(producto)
                guardar_datos("productos.json", st.session_state.productos)
                st.success(f"✅ Producto '{nombre}' registrado exitosamente.")

# -------------------------------
# MOSTRAR PRODUCTOS
# -------------------------------
elif menu == "Mostrar Productos":
    st.subheader("📦 Productos disponibles")

    if not st.session_state.productos:
        st.warning("❌ No hay productos registrados.")
    else:
        for i, producto in enumerate(st.session_state.productos, start=1):
            col1, col2 = st.columns([3, 1])
            with col1:
                st.markdown(f"""
                **{i}. {producto['nombre'].capitalize()}**
                - 🏷️ Categoría: {producto['categoria']}
                - 📦 Stock: {producto['stock']}
                """)
            with col2:
                st.markdown(f"💰 **${producto['precio']}**")
            st.divider()

# -------------------------------
# VENDER PRODUCTO
# -------------------------------
elif menu == "Vender Producto":
    st.subheader("🛒 Vender producto")

    if not st.session_state.productos:
        st.warning("❌ No hay productos registrados.")
    else:
        productos_disponibles = [p for p in st.session_state.productos if p["stock"] > 0]

        if not productos_disponibles:
            st.info("🚫 Todos los productos están agotados.")
        else:
            nombres_productos = [p["nombre"] for p in productos_disponibles]
            producto_seleccionado = st.selectbox("Selecciona un producto:", nombres_productos)

            producto = next((p for p in st.session_state.productos if p["nombre"] == producto_seleccionado), None)

            st.write(f"💰 Precio: ${producto['precio']}")
            st.write(f"📦 Stock disponible: {producto['stock']}")

            cantidad = st.number_input("Cantidad a comprar:", min_value=1, max_value=producto["stock"], step=1)

            if st.button("💸 Realizar compra"):
                total = producto["precio"] * cantidad
                producto["stock"] -= cantidad

                venta = {
                    "nombre": producto["nombre"],
                    "cantidad": cantidad,
                    "total": total,
                    "precio_unitario": producto["precio"]
                }

                st.session_state.ventas.append(venta)
                guardar_datos("productos.json", st.session_state.productos)
                guardar_datos("ventas.json", st.session_state.ventas)

                st.success(f"✅ Compra realizada. Total a pagar: ${total:.2f}")

# -------------------------------
# HISTORIAL DE VENTAS
# -------------------------------
elif menu == "Historial de Ventas":
    st.subheader("📜 Historial de ventas")

    if not st.session_state.ventas:
        st.info("❌ No hay ventas registradas.")
    else:
        total_ventas = 0
        for i, venta in enumerate(st.session_state.ventas, start=1):
            with st.expander(f"{i}. {venta['nombre'].capitalize()} - ${venta['total']:.2f}"):
                st.write(f"🛒 Cantidad: {venta['cantidad']}")
                st.write(f"💵 Precio unitario: ${venta['precio_unitario']:.2f}")
                st.write(f"💰 Total: ${venta['total']:.2f}")
                total_ventas += venta['total']

        st.markdown("---")
        st.markdown(f"### 💰 Total acumulado de ventas: ${total_ventas:.2f}")

# -------------------------------
# EDITAR PRODUCTO
# -------------------------------
elif menu == "Editar Producto":
    st.subheader("✏️ Editar producto")

    if not st.session_state.productos:
        st.warning("❌ No hay productos registrados para editar.")
    else:
        nombres_productos = [p["nombre"] for p in st.session_state.productos]
        producto_seleccionado = st.selectbox("Selecciona un producto para editar:", nombres_productos)

        producto = next((p for p in st.session_state.productos if p["nombre"] == producto_seleccionado), None)

        if producto:
            with st.form("editar_producto_form"):
                nuevo_nombre = st.text_input("Nuevo nombre:", value=producto["nombre"]).lower()
                nuevo_precio = st.number_input("Nuevo precio:", min_value=0.0, value=producto["precio"], step=0.5)
                nueva_categoria = st.text_input("Nueva categoría:", value=producto["categoria"])
                nuevo_stock = st.number_input("Nuevo stock:", min_value=0, value=producto["stock"], step=1)

                enviado = st.form_submit_button("Guardar cambios")

                if enviado:
                    producto["nombre"] = nuevo_nombre
                    producto["precio"] = nuevo_precio
                    producto["categoria"] = nueva_categoria
                    producto["stock"] = nuevo_stock

                    guardar_datos("productos.json", st.session_state.productos)

                    st.success(f"✅ Producto '{nuevo_nombre}' actualizado correctamente.")

# -------------------------------
# ELIMINAR PRODUCTO
# -------------------------------
elif menu == "Eliminar Producto":
    st.subheader("🗑️ Eliminar producto")

    if not st.session_state.productos:
        st.warning("❌ No hay productos registrados para eliminar.")
    else:
        nombres_productos = [p["nombre"] for p in st.session_state.productos]
        producto_seleccionado = st.selectbox("Selecciona un producto para eliminar:", nombres_productos)

        if st.button("Eliminar producto"):
            st.session_state.productos = [p for p in st.session_state.productos if p["nombre"] != producto_seleccionado]
            guardar_datos("productos.json", st.session_state.productos)
            st.success(f"🗑️ Producto '{producto_seleccionado}' eliminado correctamente.")

# -------------------------------
# BUSCAR POR CATEGORÍA
# -------------------------------
elif menu == "Buscar por Categoría":
    st.subheader("🔍 Buscar productos por categoría")

    if not st.session_state.productos:
        st.warning("❌ No hay productos registrados.")
    else:
        categorias = list(set(p["categoria"].lower() for p in st.session_state.productos))
        categoria_seleccionada = st.selectbox("Selecciona una categoría:", categorias)

        productos_filtrados = [p for p in st.session_state.productos if p["categoria"].lower() == categoria_seleccionada]

        if productos_filtrados:
            for i, producto in enumerate(productos_filtrados, start=1):
                st.markdown(f"""
                **{i}. {producto['nombre'].capitalize()}**
                - 💰 Precio: ${producto['precio']}
                - 📦 Stock: {producto['stock']}
                """)
        else:
            st.info("❌ No hay productos en esta categoría.")

# -------------------------------
# Pie de página
# -------------------------------
st.markdown("---")
st.markdown("📌 **App creada con ❤️ usando Streamlit**")
