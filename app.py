import streamlit as st
from functools import lru_cache

# --- OPTIMIZACIÓN MATEMÁTICA ---

@lru_cache(maxsize=1024)  # <-- Corregido: era maxsize
def count_partitions(n):
    """Calcula el número total de particiones usando Programación Dinámica."""
    dp = [0] * (n + 1)
    dp[0] = 1
    for i in range(1, n + 1):
        for j in range(i, n + 1):
            dp[j] += dp[j - i]
    return dp[n]

def generate_partitions_iter(n, limit=None):
    """Algoritmo de Kelleher optimizado con límite de seguridad."""
    a = [0 for i in range(n + 1)]
    k = 1
    y = n - 1
    count = 0
    while k != 0:
        x = a[k - 1] + 1
        k -= 1
        while 2 * x <= y:
            a[k] = x
            y -= x
            k += 1
        l = k + 1
        while x <= y:
            a[k] = x
            a[l] = y
            yield a[:k + 2]
            count += 1
            if limit and count >= limit: return
            x += 1
            y -= 1
        a[k] = x + y
        y = x + y - 1
        yield a[:k + 1]
        count += 1
        if limit and count >= limit: return

# --- INTERFAZ STREAMLIT ---

st.set_page_config(page_title="Particiones Pro", layout="wide")

st.title("🚀 Generador de Particiones de Alto Rendimiento")

# Input del usuario
n = st.number_input("Introduce un número (N):", min_value=1, max_value=1000, value=50)

# Cálculo instantáneo del total
total = count_partitions(n)

# Mostrar resultados principales
col1, col2 = st.columns(2)

with col1:
    # Si el número es gigante, usamos notación científica
    if total > 1e15:
        st.metric(f"Total para {n}", f"{total:.4e}")
    else:
        st.metric(f"Total para {n}", f"{total:,}")

with col2:
    if n > 60:
        st.error(f"⚠️ N={n} es astronómico. Solo se muestra el total.")
    elif n > 45:
        st.warning(f"⚠️ N={n} es muy grande. Se recomienda usar muestreo.")
    else:
        st.success(f"✅ N={n} es manejable para listar.")

st.divider()

# Lógica para mostrar las particiones
if n <= 1000:
    # Si es un número pequeño, permitimos ver todo
    if total < 5000:
        if st.button(f"Ver las {total:,} particiones"):
            with st.spinner("Generando..."):
                parts = [str(p) for p in generate_partitions_iter(n)]
                st.text_area("Resultado Completo:", "\n".join(parts), height=400)
    
    # Si es un número grande, ofrecemos una muestra
    else:
        st.info(f"El número {n} tiene demasiadas particiones para mostrarlas todas. Elige una muestra para visualizar:")
        preview_size = st.select_slider(
            "Cantidad de particiones a mostrar:",
            options=[100, 500, 1000, 2000, 5000],
            value=1000
        )
        
        if st.button(f"Generar muestra de {preview_size:,} particiones"):
            with st.spinner("Procesando muestra..."):
                parts = [str(p) for p in generate_partitions_iter(n, limit=preview_size)]
                st.text_area(f"Primeras {preview_size:,} particiones:", "\n".join(parts), height=400)
                st.caption(f"Nota: Faltan {total - preview_size:,} particiones por mostrar (demasiado peso para el navegador).")

# Sección explicativa
with st.expander("ℹ️ Información sobre la escala de este cálculo"):
    st.markdown(f"""
    Para **$n=500$**, el total es:  
    `{count_partitions(500)}`  
    
    Este es un número de **24 dígitos**. Si intentaras guardar todas esas combinaciones en archivos de texto, 
    necesitarías billones de discos duros. Por eso, este script:
    1. Calcula el **total** usando matemáticas (Programación Dinámica).
    2. Genera solo la **muestra** que tú le pidas para no colgar tu PC.
    """)