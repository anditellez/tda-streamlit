import streamlit as st

# Inicializamos las variables en sesión si no existen
if "productos" not in st.session_state:
    st.session_state.productos = []

if "ventas" not in st.session_state:
    st.session_state.ventas = []

# Título principal
st.title("🛍️ Tiendita Web con Streamlit")

# Menú lateral
menu = st.sidebar.radio("📋 Selecciona una opción:", [
    "Registrar Producto",
    "Mostrar Productos",
    "Vender Producto",
    "Historial de Ventas"
])

# -----------------------------------------------------
# REGISTRAR PRODUCTO
# -----------------------------------------------------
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
                st.success(f"✅ Producto '{nombre}' registrado exitosamente.")

# -----------------------------------------------------
# MOSTRAR PRODUCTOS
# -----------------------------------------------------
elif menu == "Mostrar Productos":
    st.subheader("📦 Productos disponibles")

    if not st.session_state.productos:
        st.warning("❌ No hay productos registrados.")
    else:
        for i, producto in enumerate(st.session_state.productos, start=1):
            st.markdown(f"""
            **{i}. {producto['nombre'].capitalize()}**
            - 💰 Precio: ${producto['precio']}
            - 🏷️ Categoría: {producto['categoria']}
            - 📦 Stock: {producto['stock']}
            """)

# -----------------------------------------------------
# VENDER PRODUCTO
# -----------------------------------------------------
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

                st.success(f"✅ Compra realizada. Total a pagar: ${total:.2f}")

# -----------------------------------------------------
# HISTORIAL DE VENTAS
# -----------------------------------------------------
elif menu == "Historial de Ventas":
    st.subheader("📜 Historial de ventas")

    if not st.session_state.ventas:
        st.info("❌ No hay ventas registradas.")
    else:
        total_ventas = 0
        for i, venta in enumerate(st.session_state.ventas, start=1):
            nombre = venta["nombre"]
            cantidad = venta["cantidad"]
            total = venta["total"]
            precio_unitario = venta["precio_unitario"]

            st.markdown(f"""
            **{i}. {nombre.capitalize()}**
            - 🛒 Cantidad: {cantidad}
            - 💵 Precio unitario: ${precio_unitario:.2f}
            - 💰 Total: ${total:.2f}
            """)
            total_ventas += total

        st.markdown("---")
