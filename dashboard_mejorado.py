import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

# Configuración de la página
st.set_page_config(
    page_title="Dashboard Ejecutivo - Análisis por Artista",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personalizado
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1e88e5;
        text-align: center;
        margin-bottom: 2rem;
        padding: 1rem;
        background: linear-gradient(90deg, #1e88e5 0%, #42a5f5 100%);
        color: white;
        border-radius: 10px;
    }
    .metric-value {
        font-size: 2rem;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

# Título principal
st.markdown('<h1 class="main-header">🎵 Dashboard Ejecutivo - Análisis por Artista</h1>', unsafe_allow_html=True)

# Sidebar con información
st.sidebar.title("📋 Información")
st.sidebar.markdown("""
Este dashboard analiza los datos por artista y suma la columna Profit MGMT.
Selecciona las columnas correctas en el panel lateral.
""")

# Función para cargar datos
@st.cache_data(ttl=3600)
def load_data():
    try:
        # Intentar leer la hoja Balance
        df = pd.read_excel("Balance Euros (1).xlsx", sheet_name="Balance")
        return df, None
    except Exception as e:
        try:
            # Si falla, leer la primera hoja
            df = pd.read_excel("Balance Euros (1).xlsx", sheet_name=0)
            return df, None
        except Exception as e2:
            return None, str(e2)

# Cargar datos
with st.spinner("Cargando datos del archivo Excel..."):
    df, error = load_data()

if error:
    st.error(f"❌ Error al cargar los datos: {error}")
    st.info("💡 Asegúrate de que el archivo 'Balance Euros (1).xlsx' esté en el directorio correcto.")
else:
    if df is not None and len(df) > 0:
        # Mostrar información del dataset
        st.sidebar.markdown("---")
        st.sidebar.success(f"✅ Cargados {len(df)} registros")
        st.sidebar.info(f"📊 Total de columnas: {len(df.columns)}")
        
        # Detectar automáticamente columnas importantes
        col_artista = None
        col_fa = None
        
        # Buscar columna Profit MGMT
        for col in df.columns:
            col_str = str(col).strip()
            if 'profit' in col_str.lower() and 'mgmt' in col_str.lower():
                col_fa = col
                break
            elif col_str.upper() == 'FA':
                col_fa = col
                break
        
        # Buscar columna de artista (columna H)
        for col in df.columns:
            col_str = str(col).strip().upper()
            if col_str == 'H' or col == 'H':
                col_artista = col
                break
        
        # Si no encontró H, buscar por nombre
        if col_artista is None:
            for col in df.columns:
                col_lower = str(col).lower()
                if 'artista' in col_lower or 'artist' in col_lower:
                    col_artista = col
                    break
        
        # Mostrar columnas disponibles
        st.sidebar.markdown("---")
        st.sidebar.markdown("### 📝 Columnas disponibles:")
        with st.sidebar.expander("Ver todas las columnas"):
            for i, col in enumerate(df.columns):
                st.sidebar.write(f"{i+1}. {col}")
        
        # Configuración de columnas
        st.sidebar.markdown("---")
        st.sidebar.markdown("### 🔧 Configuración")
        
        # Selector de columna artista
        if col_artista and col_artista in df.columns:
            idx_artista = list(df.columns).index(col_artista)
        else:
            idx_artista = 0
        
        col_artista = st.sidebar.selectbox(
            "Selecciona columna de Artista:",
            options=df.columns.tolist(),
            index=idx_artista,
            key="col_artista"
        )
        
        # Selector de columna FA
        if col_fa and col_fa in df.columns:
            idx_fa = list(df.columns).index(col_fa)
        else:
            idx_fa = min(1, len(df.columns) - 1) if len(df.columns) > 1 else 0
        
        col_fa = st.sidebar.selectbox(
            "Selecciona columna Profit MGMT:",
            options=df.columns.tolist(),
            index=idx_fa,
            key="col_fa"
        )
        
        # Validar que no sean la misma columna
        if col_artista == col_fa:
            st.warning("⚠️ Por favor selecciona columnas diferentes para Artista y Profit MGMT")
        else:
            # Limpiar y procesar datos
            try:
                # Seleccionar columnas necesarias
                df_clean = df[[col_artista, col_fa]].copy()
                
                # Eliminar filas con valores nulos
                df_clean = df_clean.dropna()
                
                # Convertir FA a numérico
                if df_clean[col_fa].dtype == 'object':
                    df_clean[col_fa] = pd.to_numeric(df_clean[col_fa], errors='coerce')
                
                # Eliminar valores no numéricos
                df_clean = df_clean.dropna()
                
                if len(df_clean) > 0:
                    # Análisis por artista
                    resumen = df_clean.groupby(col_artista)[col_fa].agg([
                        'sum',
                        'count',
                        'mean',
                        'min',
                        'max'
                    ]).reset_index()
                    
                    resumen.columns = [
                        'Artista',
                        'Total Profit MGMT',
                        'Cantidad Transacciones',
                        'Promedio Profit MGMT',
                        'Mínimo Profit MGMT',
                        'Máximo Profit MGMT'
                    ]
                    
                    resumen = resumen.sort_values('Total Profit MGMT', ascending=False)
                    
                    # KPIs principales
                    st.markdown("## 📈 Métricas Principales")
                    col1, col2, col3, col4 = st.columns(4)
                    
                    total_profit = resumen['Total Profit MGMT'].sum()
                    num_artistas = len(resumen)
                    promedio_por_artista = total_profit / num_artistas if num_artistas > 0 else 0
                    top_artista = str(resumen.iloc[0]['Artista']) if len(resumen) > 0 else "N/A"
                    
                    with col1:
                        st.metric(
                            "💰 Total Profit MGMT",
                            f"€{total_profit:,.2f}",
                            delta=f"{num_artistas} artistas"
                        )
                    with col2:
                        st.metric(
                            "👥 Número de Artistas",
                            num_artistas,
                            delta=f"{len(df_clean)} transacciones"
                        )
                    with col3:
                        st.metric(
                            "📊 Promedio por Artista",
                            f"€{promedio_por_artista:,.2f}",
                            delta=f"En base a {num_artistas} artistas"
                        )
                    with col4:
                        st.metric(
                            "🏆 Top Artista",
                            top_artista[:25] + "..." if len(top_artista) > 25 else top_artista,
                            delta=f"€{resumen.iloc[0]['Total Profit MGMT']:,.2f}"
                        )
                    
                    # Tabs para diferentes visualizaciones
                    tab1, tab2, tab3, tab4 = st.tabs([
                        "📊 Gráficos de Barras",
                        "🥧 Gráfico de Pastel",
                        "📋 Tabla Completa",
                        "📈 Estadísticas"
                    ])
                    
                    with tab1:
                        st.markdown("### Top 20 Artistas por Total Profit MGMT")
                        num_display = st.slider("Número de artistas a mostrar:", 5, 50, 20)
                        
                        col1, col2 = st.columns([2, 1])
                        
                        with col1:
                            fig_bar = px.bar(
                                resumen.head(num_display),
                                x='Total Profit MGMT',
                                y='Artista',
                                orientation='h',
                                labels={
                                    'Total Profit MGMT': 'Total Profit MGMT (€)',
                                    'Artista': 'Artista'
                                },
                                color='Total Profit MGMT',
                                color_continuous_scale='Blues',
                                text='Total Profit MGMT'
                            )
                            fig_bar.update_traces(texttemplate='€%{text:,.0f}', textposition='outside')
                            fig_bar.update_layout(
                                height=max(400, num_display * 30),
                                showlegend=False,
                                yaxis={'categoryorder': 'total ascending'}
                            )
                            st.plotly_chart(fig_bar, use_container_width=True)
                        
                        with col2:
                            st.markdown(f"### Top {min(10, num_display)} Artistas")
                            st.dataframe(
                                resumen.head(num_display)[['Artista', 'Total Profit MGMT', 'Cantidad Transacciones']].style.format({
                                    'Total Profit MGMT': '€{:,.2f}',
                                    'Cantidad Transacciones': '{:.0f}'
                                }),
                                height=400,
                                use_container_width=True
                            )
                    
                    with tab2:
                        st.markdown("### Distribución - Top Artistas")
                        num_pie = st.slider("Número de artistas para el pastel:", 5, 30, 10)
                        
                        col1, col2 = st.columns([1, 1])
                        
                        with col1:
                            fig_pie = px.pie(
                                resumen.head(num_pie),
                                values='Total Profit MGMT',
                                names='Artista',
                                title=f'Distribución de Profit MGMT - Top {num_pie}',
                                hole=0.4
                            )
                            st.plotly_chart(fig_pie, use_container_width=True)
                        
                        with col2:
                            fig_bubble = px.scatter(
                                resumen.head(20),
                                x='Cantidad Transacciones',
                                y='Promedio Profit MGMT',
                                size='Total Profit MGMT',
                                color='Total Profit MGMT',
                                hover_name='Artista',
                                title='Relación entre Transacciones y Promedio Profit MGMT',
                                labels={
                                    'Cantidad Transacciones': 'Número de Transacciones',
                                    'Promedio Profit MGMT': 'Promedio Profit MGMT (€)'
                                },
                                color_continuous_scale='Viridis'
                            )
                            st.plotly_chart(fig_bubble, use_container_width=True)
                    
                    with tab3:
                        st.markdown("### Tabla Completa con Filtros")
                        
                        col1, col2, col3 = st.columns(3)
                        
                        with col1:
                            min_fa = st.number_input(
                                "Total Profit MGMT mínimo:",
                                min_value=0.0,
                                max_value=float(resumen['Total Profit MGMT'].max()),
                                value=0.0,
                                step=100.0
                            )
                        
                        with col2:
                            max_fa = st.number_input(
                                "Total Profit MGMT máximo:",
                                min_value=0.0,
                                max_value=float(resumen['Total Profit MGMT'].max()),
                                value=float(resumen['Total Profit MGMT'].max()),
                                step=100.0
                            )
                        
                        with col3:
                            busqueda = st.text_input("🔍 Buscar artista:", "")
                        
                        # Aplicar filtros
                        resumen_filtrado = resumen.copy()
                        
                        if min_fa > 0:
                            resumen_filtrado = resumen_filtrado[resumen_filtrado['Total Profit MGMT'] >= min_fa]
                        
                        if max_fa < float(resumen['Total Profit MGMT'].max()):
                            resumen_filtrado = resumen_filtrado[resumen_filtrado['Total Profit MGMT'] <= max_fa]
                        
                        if busqueda:
                            resumen_filtrado = resumen_filtrado[
                                resumen_filtrado['Artista'].str.contains(busqueda, case=False, na=False)
                            ]
                        
                        st.info(f"📊 Mostrando {len(resumen_filtrado)} de {len(resumen)} artistas")
                        
                        st.dataframe(
                            resumen_filtrado.style.format({
                                'Total Profit MGMT': '€{:,.2f}',
                                'Promedio Profit MGMT': '€{:,.2f}',
                                'Mínimo Profit MGMT': '€{:,.2f}',
                                'Máximo Profit MGMT': '€{:,.2f}',
                                'Cantidad Transacciones': '{:.0f}'
                            }),
                            height=500,
                            use_container_width=True
                        )
                        
                        # Descargar CSV
                        csv = resumen_filtrado.to_csv(index=False)
                        st.download_button(
                            label="📥 Descargar Análisis Filtrado (CSV)",
                            data=csv,
                            file_name=f"analisis_artistas_{len(resumen_filtrado)}.csv",
                            mime="text/csv"
                        )
                    
                    with tab4:
                        st.markdown("### 📊 Estadísticas Descriptivas")
                        
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.markdown("#### Por Artista")
                            st.dataframe(
                                resumen.describe(),
                                use_container_width=True
                            )
                        
                        with col2:
                            st.markdown("#### Distribución de Datos")
                            st.dataframe(
                                resumen[['Total Profit MGMT', 'Cantidad Transacciones', 'Promedio Profit MGMT']].describe(),
                                use_container_width=True
                            )
                        
                        # Histogramas
                        st.markdown("#### Distribuciones")
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            fig_hist = px.histogram(
                                resumen,
                                x='Total Profit MGMT',
                                nbins=50,
                                title='Distribución de Total Profit MGMT por Artista',
                                labels={'Total Profit MGMT': 'Total Profit MGMT (€)', 'count': 'Número de Artistas'}
                            )
                            st.plotly_chart(fig_hist, use_container_width=True)
                        
                        with col2:
                            fig_hist_trans = px.histogram(
                                resumen,
                                x='Cantidad Transacciones',
                                nbins=50,
                                title='Distribución de Cantidad de Transacciones',
                                labels={'Cantidad Transacciones': 'Número de Transacciones', 'count': 'Número de Artistas'}
                            )
                            st.plotly_chart(fig_hist_trans, use_container_width=True)
                else:
                    st.error("❌ No hay datos válidos después de la limpieza. Verifica que la columna FA contenga valores numéricos.")
            except Exception as e:
                st.error(f"❌ Error al procesar los datos: {str(e)}")
                st.info("💡 Intenta seleccionar diferentes columnas en el panel lateral.")
    else:
        st.error("❌ El archivo está vacío o no tiene datos.")

# Footer
st.markdown("---")
st.markdown("### 📌 Instrucciones")
st.markdown("""
1. **Selecciona las columnas**: Usa el panel lateral para elegir la columna de artista y la columna FA
2. **Explora las pestañas**: Navega entre diferentes visualizaciones
3. **Filtra los datos**: Usa los filtros en la tabla completa
4. **Descarga resultados**: Exporta los datos en formato CSV
""")

st.sidebar.markdown("---")
st.sidebar.markdown("**Desarrollado con ❤️ y Streamlit**")

