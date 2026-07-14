import streamlit as st
import time # <--- Importamos time para la pausa de celebración

# 1. Definimos la estructura del Producto
class Producto:
    def __init__(self, nombre, precio, stock, descripcion, url_imagen):
        self.nombre = nombre
        self.precio = precio
        self.stock = stock
        self.url_imagen = url_imagen
        self.descripcion = descripcion


# 2. Inicializamos el inventario vacío (Sin ejemplos)
if "inventario" not in st.session_state:
    st.session_state.inventario = {}

# 3. Inicializamos un contador para resetear el selector dinámicamente
if "selector_version" not in st.session_state:
    st.session_state.selector_version = 0


# --- DISEÑO DE LA PÁGINA WEB ---
st.set_page_config(page_title="Mi Tiendita", page_icon="🛍️", layout="centered")
st.title("🛍️ Mi Tiendita Web en Python")
st.write("¡Bienvenido! Administra tus productos y realiza compras en tiempo real.")

tab1, tab2, tab3 = st.tabs(["📋 Ver Inventario", "➕ Agregar Producto (Admin)", "🛒 Comprar"])

# --- PESTAÑA 1: MOSTRAR INVENTARIO ---
with tab1:
    st.header("Inventario Disponible")
    if not st.session_state.inventario:
        st.info("El inventario está vacío. Ve a la pestaña 'Agregar Producto' para registrar tu primer artículo. ➕")
    else:
        for prod in st.session_state.inventario.values():
            col_img, col_info = st.columns([1, 2])
            
            with col_img:
                if prod.url_imagen:
                    st.image(prod.url_imagen, use_container_width=True)
                else:
                    st.image("https://placehold.co/150x150?text=Sin+Imagen", use_container_width=True)
                    
            with col_info:
                st.subheader(prod.nombre)
                st.write(f"**💰 Precio:** ${prod.precio:.2f}")
                st.write(f"**📦 Stock disponible:** {prod.stock} unidades")
                st.write(f"**📝 Descripción:** {prod.descripcion}")
            st.divider()

# --- PESTAÑA 2: AGREGAR PRODUCTOS ---
with tab2:
    st.header("Crear Nuevo Producto")
    
    with st.form("formulario_registro", clear_on_submit=True):
        nombre_nuevo = st.text_input("Nombre del Producto:").strip()
        precio_nuevo = st.number_input("Precio ($):", min_value=0.1, step=0.5)
        stock_nuevo = st.number_input("Cantidad en Stock:", min_value=1, step=1)
        descripcion_nueva = st.text_area("Descripción del Producto:", placeholder="Escribe aquí los detalles...")
        imagen_nueva = st.text_input("Enlace (URL) de la Imagen del Producto:", placeholder="https://ejemplo.com/imagen.jpg")
        
        boton_guardar = st.form_submit_button("Guardar en Inventario")
        
        if boton_guardar:
            if nombre_nuevo:
                link_img = imagen_nueva.strip() if imagen_nueva else ""
                
                if nombre_nuevo in st.session_state.inventario:
                    st.session_state.inventario[nombre_nuevo].stock += stock_nuevo
                    st.session_state.inventario[nombre_nuevo].descripcion = descripcion_nueva
                    st.session_state.inventario[nombre_nuevo].url_imagen = link_img
                    st.success(f"¡Se actualizó '{nombre_nuevo}' en el catálogo! 🔄")
                else:
                    st.session_state.inventario[nombre_nuevo] = Producto(
                        nombre_nuevo, precio_nuevo, stock_nuevo, descripcion_nueva, link_img
                    )
                    st.success(f"¡Producto '{nombre_nuevo}' registrado con éxito! 🎉")
                
                st.rerun()
            else:
                st.error("El nombre del producto no puede estar vacío.")

# --- PESTAÑA 3: PROCESO DE COMPRA ---
with tab3:
    st.header("Realizar Compra")
    
    # Creamos las opciones agregando la opción vacía al inicio
    opciones = ["-- Selecciona un producto --"] + list(st.session_state.inventario.keys())
    
    if len(opciones) == 1:
        st.info("No hay productos registrados en el inventario para poder comprar.")
    else:
        # TRUCO: El key cambia cada vez que se hace una compra exitosa (ej. "selector_0", "selector_1")
        # Esto obliga a Streamlit a destruir el widget viejo y renderizar uno nuevo completamente vacío
        llave_dinamica = f"compra_selector_{st.session_state.selector_version}"
        
        producto_elegido = st.selectbox(
            "Selecciona lo que quieres comprar:", 
            opciones, 
            key=llave_dinamica
        )
        
        # Si está en blanco, pedimos que seleccione
        if producto_elegido == "-- Selecciona un producto --":
            st.write("Por favor, elige un producto de la lista para continuar.")
        else:
            prod = st.session_state.inventario[producto_elegido]
            
            # Mostramos info del producto seleccionado
            col_compra_img, col_compra_info = st.columns([1, 2])
            with col_compra_img:
                if prod.url_imagen:
                    st.image(prod.url_imagen, use_container_width=True)
                else:
                    st.image("https://placehold.co/150x150?text=Sin+Imagen", use_container_width=True)
                    
            with col_compra_info:
                st.subheader(prod.nombre)
                st.info(f"**Precio Unitario:** ${prod.precio:.2f} | **Disponibles:** {prod.stock} unidades\n\n📝 **Descripción:** {prod.descripcion}")
            
            # Formulario de compra
            with st.form("formulario_compra", clear_on_submit=True):
                cantidad_compra = st.number_input("¿Cuántas unidades deseas?", min_value=1, step=1)
                confirmar_compra = st.form_submit_button("Confirmar Compra 💳")
                
                if confirmar_compra:
                    if prod.stock == 0:
                        st.error("Lo sentimos, este producto ya no tiene stock.")
                    elif cantidad_compra > prod.stock:
                        st.error(f"❌ Error: No hay suficiente stock. Solo quedan {prod.stock} unidades.")
                    else:
                        # Descontamos el stock
                        prod.stock -= cantidad_compra
                        total_pagar = prod.precio * cantidad_compra
                        
                        # 1. Mostramos los alegres globos de festejo inmediatamente
                        st.balloons()
                        
                        # 2. Mostramos un mensaje temporal de éxito en pantalla para que el usuario festeje la compra
                        st.success(f"🎉 ¡Compra realizada con éxito! Compraste {cantidad_compra}x '{prod.nombre}' por un total de ${total_pagar:.2f}")
                        
                        # 3. Esperamos 4 segundos con la pantalla congelada para que el usuario disfrute la interacción y los globos
                        time.sleep(4.0)
                        
                        # 4. Guardamos el mensaje final para mostrarlo después del refresco
                        st.session_state.mensaje_exito = f"🎉 ¡Compra realizada con éxito! Compraste {cantidad_compra}x '{prod.nombre}' por un total de ${total_pagar:.2f}"
                        
                        # 5. Incrementamos la versión para forzar al menú desplegable a volver a estar vacío
                        st.session_state.selector_version += 1
                        st.rerun()

    # Si hay un mensaje de éxito tras reiniciar la vista, lo mostramos debajo
    if "mensaje_exito" in st.session_state:
        st.success(st.session_state.mensaje_exito)
        del st.session_state.mensaje_exito