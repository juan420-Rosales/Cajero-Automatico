import sys
import time

print("\n")
print("╔" + "═"*78 + "╗")
print("║" + "🏦 CAJERO AUTOMÁTICO INTELIGENTE".center(78) + "║")
print("╚" + "═"*78 + "╝")
print("\n")
print("┏" + "━"*78 + "┓")
print("┃" + "🌐 ABRE ESTE LINK EN GOOGLE CHROME:".center(78) + "┃")
print("┃" + " "*78 + "┃")
print("┃" + "👉  http://localhost:8501  👈".center(78) + "┃")
print("┃" + " "*78 + "┃")
print("┗" + "━"*78 + "┛")
print("\n✅ La página se abrirá automáticamente en tu navegador...\n")
sys.stdout.flush()
time.sleep(2)

import streamlit as st
import json
import os
from datetime import datetime

# Configurar página
st.set_page_config(
    page_title="Cajero Automático",
    page_icon="🏦",
    layout="centered"
)

# Archivo de datos
DATOS_FILE = "usuarios.json"

# Cargar datos
def cargar_datos():
    if os.path.exists(DATOS_FILE):
        with open(DATOS_FILE, 'r') as f:
            return json.load(f)
    else:
        datos = {
            "user1": {"pin": "1234", "saldo": 5000, "nombre": "Juan Diego", "transacciones": []},
            "user2": {"pin": "5678", "saldo": 3500, "nombre": "María López", "transacciones": []}
        }
        guardar_datos(datos)
        return datos

# Guardar datos
def guardar_datos(datos):
    with open(DATOS_FILE, 'w') as f:
        json.dump(datos, f, indent=2)

# Inicializar sesión
if 'autenticado' not in st.session_state:
    st.session_state.autenticado = False
    st.session_state.usuario = None

datos = cargar_datos()

# PÁGINA DE LOGIN
if not st.session_state.autenticado:
    st.markdown("<h1 style='text-align: center;'>🏦 Cajero Automático</h1>", unsafe_allow_html=True)
    st.markdown("<h3 style='text-align: center;'>Inicia Sesión</h3>", unsafe_allow_html=True)
    
    st.divider()
    
    usuario = st.text_input("👤 Usuario:", placeholder="Ej: user1")
    pin = st.text_input("🔑 PIN:", type="password", placeholder="Ej: 1234")
    
    if st.button("✅ Ingresar", use_container_width=True, type="primary"):
        if usuario in datos and datos[usuario]["pin"] == pin:
            st.session_state.autenticado = True
            st.session_state.usuario = usuario
            st.rerun()
        else:
            st.error("❌ Usuario o PIN incorrecto")
    
    st.divider()
    st.info("📌 **Cuentas de prueba:**\n\n- Usuario: user1 | PIN: 1234\n- Usuario: user2 | PIN: 5678")

# PÁGINA PRINCIPAL
else:
    usuario = st.session_state.usuario
    info_usuario = datos[usuario]
    
    # Encabezado
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown(f"<h2>¡Bienvenido, {info_usuario['nombre']}!</h2>", unsafe_allow_html=True)
    with col2:
        if st.button("🚪 Salir"):
            st.session_state.autenticado = False
            st.session_state.usuario = None
            st.rerun()
    
    st.divider()
    
    # Mostrar saldo
    st.markdown(f"""
    <div style='background-color: #d1ecf1; padding: 20px; border-radius: 10px; text-align: center;'>
        <h3>💰 Saldo Disponible</h3>
        <h1 style='color: #0c5460;'>${info_usuario['saldo']:,.2f}</h1>
    </div>
    """, unsafe_allow_html=True)
    
    st.divider()
    
    # Tabs
    tab1, tab2, tab3 = st.tabs(["💵 Retiro", "💸 Depósito", "📋 Historial"])
    
    # TAB 1: RETIRO
    with tab1:
        st.subheader("Retirar Dinero")
        monto = st.number_input("Monto a retirar ($):", min_value=0.0, step=100.0, key="retiro")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Retirar", type="primary", use_container_width=True, key="btn_retiro"):
                if monto <= 0:
                    st.error("❌ Ingresa un monto válido")
                elif monto > info_usuario['saldo']:
                    st.error(f"❌ Saldo insuficiente. Disponible: ${info_usuario['saldo']:,.2f}")
                else:
                    datos[usuario]['saldo'] -= monto
                    datos[usuario]['transacciones'].append({
                        "tipo": "RETIRO",
                        "monto": monto,
                        "fecha": datetime.now().strftime("%d/%m/%Y %H:%M"),
                        "saldo": datos[usuario]['saldo']
                    })
                    guardar_datos(datos)
                    st.success(f"✅ Retiro exitoso de ${monto:,.2f}\n\nNuevo saldo: ${datos[usuario]['saldo']:,.2f}")
                    st.rerun()
        
        with col2:
            if st.button("Cancelar", use_container_width=True, key="cancel_retiro"):
                st.info("Operación cancelada")
        
        st.divider()
        st.write("**Montos rápidos:**")
        col1, col2, col3, col4 = st.columns(4)
        montos_rapidos = [100, 200, 500, 1000]
        for col, monto_rapido in zip([col1, col2, col3, col4], montos_rapidos):
            with col:
                if st.button(f"${monto_rapido}", use_container_width=True, key=f"rapido_{monto_rapido}"):
                    if monto_rapido <= info_usuario['saldo']:
                        datos[usuario]['saldo'] -= monto_rapido
                        datos[usuario]['transacciones'].append({
                            "tipo": "RETIRO",
                            "monto": monto_rapido,
                            "fecha": datetime.now().strftime("%d/%m/%Y %H:%M"),
                            "saldo": datos[usuario]['saldo']
                        })
                        guardar_datos(datos)
                        st.success(f"✅ Retiro de ${monto_rapido:,.2f} exitoso")
                        st.rerun()
                    else:
                        st.error(f"❌ Saldo insuficiente")
    
    # TAB 2: DEPÓSITO
    with tab2:
        st.subheader("Depositar Dinero")
        monto = st.number_input("Monto a depositar ($):", min_value=0.0, step=50.0, key="deposito")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Depositar", type="primary", use_container_width=True, key="btn_deposito"):
                if monto <= 0:
                    st.error("❌ Ingresa un monto válido")
                else:
                    datos[usuario]['saldo'] += monto
                    datos[usuario]['transacciones'].append({
                        "tipo": "DEPÓSITO",
                        "monto": monto,
                        "fecha": datetime.now().strftime("%d/%m/%Y %H:%M"),
                        "saldo": datos[usuario]['saldo']
                    })
                    guardar_datos(datos)
                    st.success(f"✅ Depósito exitoso de ${monto:,.2f}\n\nNuevo saldo: ${datos[usuario]['saldo']:,.2f}")
                    st.rerun()
        
        with col2:
            if st.button("Cancelar", use_container_width=True, key="cancel_deposito"):
                st.info("Operación cancelada")
    
    # TAB 3: HISTORIAL
    with tab3:
        st.subheader("Historial de Transacciones")
        
        if info_usuario['transacciones']:
            for trans in reversed(info_usuario['transacciones'][-10:]):
                icono = "💵" if trans['tipo'] == "RETIRO" else "💸"
                col1, col2, col3, col4 = st.columns([1, 2, 2, 2])
                with col1:
                    st.write(icono)
                with col2:
                    st.write(f"**{trans['tipo']}**")
                with col3:
                    st.write(f"${trans['monto']:,.2f}")
                with col4:
                    st.caption(trans['fecha'])
                st.divider()
        else:
            st.info("No hay transacciones registradas")