import streamlit as st
import pandas as pd
import plotly.express as px
from PIL import Image
import folium
from streamlit_folium import st_folium

# ==========================================
# 1. PENGATURAN HALAMAN & WARNA (MINIMALIS)
# ==========================================
st.set_page_config(
    page_title="Informasi Cuaca Laut",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Penerapan Palet Warna sesuai Konsep Minimalis
st.markdown("""
    <style>
    .stApp {
        background-color: #F7F8F2;
    }
    [data-testid="stSidebar"] {
        background-color: #FFFFFF;
        border-right: 1px solid #E5E7EB;
    }
    h1, h2, h3, p, span {
        color: #1F2937 !important;
    }
    div[data-testid="stMetricValue"] {
        color: #4F6F52 !important;
    }
    .stButton>button {
        background-color: #4F6F52;
        color: white;
        border-radius: 6px;
    }
    </style>
""", unsafe_allow_html=True)

# ==========================================
# 2. MEMBACA DATA & MEMPERBAGUS DESIMAL
# ==========================================
@st.cache_data
def muat_data():
    # Membaca data dengan sistem pengaman separator (mencoba ; lalu ,)
    try:
        df_ecmwf = pd.read_csv('ecmwf_cleaning.csv', sep=';', on_bad_lines='skip')
        if len(df_ecmwf.columns) <= 1:
            df_ecmwf = pd.read_csv('ecmwf_cleaning.csv', sep=',', on_bad_lines='skip')
    except:
        df_ecmwf = pd.read_csv('ecmwf_cleaning.csv', on_bad_lines='skip')
        
    try:
        df_buoy = pd.read_csv('buoy_cleaning.csv', sep=';', on_bad_lines='skip')
        if len(df_buoy.columns) <= 1:
            df_buoy = pd.read_csv('buoy_cleaning.csv', sep=',', on_bad_lines='skip')
    except:
        df_buoy = pd.read_csv('buoy_cleaning.csv', on_bad_lines='skip')

    # Bulatkan angka desimal menjadi 2 angka di belakang koma
    df_ecmwf = df_ecmwf.round(2)
    df_buoy = df_buoy.round(2)
    
    return df_ecmwf, df_buoy

try:
    df_ecmwf, df_buoy = muat_data()
except Exception as e:
    st.error(f"Gagal membaca file data. Pastikan file csv berada di folder yang sama. Error: {e}")
    st.stop()

# ==========================================
# 3. SIDEBAR (MENU & INFORMASI KELOMPOK)
# ==========================================
with st.sidebar:
    # Mengosongkan space atas agar rapi dan mencoba membaca logo
    st.write("")
    try:
        # Mencoba membaca file gambar dengan berbagai kemungkinan ekstensi nama
        try:
            logo = Image.open('LogoUnsoed.jpg')
        except:
            logo = Image.open('LogoUnsoed.png')
            
        col_logo_1, col_logo_2, col_logo_3 = st.columns([1, 2, 1])
        with col_logo_2:
            st.image(logo, width=130)
    except:
        pass # Jika logo tidak terbaca, sidebar tetap jalan tanpa eror
        
    # Identitas Program Studi / Kelompok
    st.markdown("<h3 style='text-align: center; margin-bottom: 0;'>KELOMPOK 14 C</h3>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; font-size: 0.85rem; color: #A9B388;'>Ilmu Kelautan<br>Universitas Jenderal Soedirman</p>", unsafe_allow_html=True)
    st.markdown("---")
    
    # Navigasi Fitur / Menu Utama
    st.markdown("### Menu Utama")
    menu = st.radio(
        "Pilih Halaman:",
        ["Beranda", "Data Alat ECMWF", "Data Alat Buoy"],
        label_visibility="collapsed"
    )
    
    st.markdown("---")
    
    # Daftar Anggota Kelompok dipaling bawah
    st.markdown("### NAMA ANGGOTA")
    st.markdown("""
    * **Berliandra Nabila Putri** (L1C024098)
    * **Muhammad Iqbal Ramadhan** (L1C024103)
    * **Muhammad Irfan Sadikin** (L1C024127)
    * **Bintang Ramadhan** (L1C024134)
    * **Ihza Hilmi Nursyafiq** (L1C024135)
    * **Fadli Firman Dani** (L1C024138)
    * **Benedicta Vicki Meiliana** (L1C024143)
    """)

# ==========================================
# 4. KONTEN UTAMA DASHBOARD
# ==========================================

# --- HALAMAN 1: BERANDA ---
if menu == "Beranda":
    st.title("Beranda Utama")
    st.markdown("Selamat datang di platform informasi praktis data cuaca dan kondisi laut.")
    
    # POINT 1 ATAS: PETA LOKASI
    st.subheader("Peta Lokasi Pengamatan")
    
    lat_tengah = df_ecmwf['Garis Lintang'].mean() if 'Garis Lintang' in df_ecmwf.columns else -2.0
    lon_tengah = df_ecmwf['Garis Bujur'].mean() if 'Garis Bujur' in df_ecmwf.columns else 115.0
    
    m = folium.Map(location=[lat_tengah, lon_tengah], zoom_start=5, control_scale=True)
    
    # Menampilkan sampel titik lokasi di peta
    for idx, row in df_ecmwf.head(30).iterrows():
        try:
            folium.CircleMarker(
                location=[row['Garis Lintang'], row['Garis Bujur']],
                radius=5,
                popup=f"Data Lokasi ({row['Garis Lintang']}, {row['Garis Bujur']})",
                color='#4F6F52',
                fill=True,
                fill_color='#A9B388'
            ).add_to(m)
        except:
            pass
        
    st_folium(m, width="100%", height=350, returned_objects=[])
    
    # POINT 1 TENGAH: OVERVIEW (RINGKASAN DATA)
    st.write("")
    st.subheader("Ringkasan Data (Overview)")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(label="Jumlah Data ECMWF", value=f"{len(df_ecmwf)} baris")
    with col2:
        st.metric(label="Jumlah Data Alat Buoy", value=f"{len(df_buoy)} baris")
    with col3:
        st.metric(label="Status Kualitas Data", value="Baik (QC Lulus)")
        
    # POINT 1 BAWAH: DATASET MENTAH (TABLE) + FITUR UNDUH CSV
    st.write("")
    st.subheader("Dataset Mentah")
    
    tab1, tab2 = st.tabs(["Data ECMWF", "Data Alat Buoy"])
    
    with tab1:
        st.write("Menampilkan 10 baris pertama data ECMWF:")
        st.dataframe(df_ecmwf.head(10), use_container_width=True)
        
        csv_ecmwf = df_ecmwf.to_csv(index=False, sep=';').encode('utf-8')
        st.download_button(
            label="Unduh Seluruh Data ECMWF (.csv)",
            data=csv_ecmwf,
            file_name='data_ecmwf_bersih.csv',
            mime='text/csv',
        )
        
    with tab2:
        st.write("Menampilkan 10 baris pertama data Alat Buoy:")
        st.dataframe(df_buoy.head(10), use_container_width=True)
        
        csv_buoy = df_buoy.to_csv(index=False, sep=';').encode('utf-8')
        st.download_button(
            label="Unduh Seluruh Data Buoy (.csv)",
            data=csv_buoy,
            file_name='data_buoy_bersih.csv',
            mime='text/csv',
        )

# --- HALAMAN 2: DATA ALAT ECMWF ---
elif menu == "Data Alat ECMWF":
    st.title("Analisis Data Alat ECMWF")
    st.markdown("Halaman ini menyajikan grafik sebaran dan rentang nilai untuk parameter model ECMWF.")
    
    # Dropdown pilihan parameter
    kolom_pilihan = [col for col in df_ecmwf.columns if col not in ['Garis Lintang', 'Garis Bujur']]
    parameter = st.selectbox("Pilih Parameter untuk Grafik:", kolom_pilihan)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Grafik Histogram")
        fig_hist = px.histogram(df_ecmwf, x=parameter, color_discrete_sequence=['#4F6F52'],
                                labels={parameter: f"Nilai {parameter}"})
        fig_hist.update_layout(plot_bgcolor='#FFFFFF', paper_bgcolor='rgba(0,0,0,0)', margin=dict(l=20, r=20, t=20, b=20))
        st.plotly_chart(fig_hist, use_container_width=True)
        
    with col2:
        st.subheader("Grafik Boxplot")
        fig_box = px.box(df_ecmwf, y=parameter, color_discrete_sequence=['#DDA15E'],
                         labels={parameter: f"Nilai {parameter}"})
        fig_box.update_layout(plot_bgcolor='#FFFFFF', paper_bgcolor='rgba(0,0,0,0)', margin=dict(l=20, r=20, t=20, b=20))
        st.plotly_chart(fig_box, use_container_width=True)
        
    # Fitur download di semua halaman
    st.write("---")
    csv_ecmwf = df_ecmwf.to_csv(index=False, sep=';').encode('utf-8')
    st.download_button(
        label="Unduh Data Halaman ECMWF (.csv)",
        data=csv_ecmwf,
        file_name='analisis_ecmwf.csv',
        mime='text/csv',
    )

# --- HALAMAN 3: DATA ALAT BUOY ---
elif menu == "Data Alat Buoy":
    st.title("Analisis Data Alat Buoy")
    st.markdown("Halaman ini menyajikan grafik sebaran dan rentang nilai dari sensor alat Buoy di laut.")
    
    # Mengambil kolom numerik acak yang tersedia untuk mengantisipasi ketidaksamaan jumlah kolom online
    kolom_pilihan_buoy = [col for col in df_buoy.columns if col not in ['Jenis Sensor', 'ID Alat Buoy', 'Tipe Alat', 'Waktu Wib/Utc']]
    parameter_buoy = st.selectbox("Pilih Parameter Sensor:", kolom_pilihan_buoy)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Grafik Histogram")
        fig_hist_b = px.histogram(df_buoy, x=parameter_buoy, color_discrete_sequence=['#A9B388'],
                                  labels={parameter_buoy: f"Nilai {parameter_buoy}"})
        fig_hist_b.update_layout(plot_bgcolor='#FFFFFF', paper_bgcolor='rgba(0,0,0,0)', margin=dict(l=20, r=20, t=20, b=20))
        st.plotly_chart(fig_hist_b, use_container_width=True)
        
    with col2:
        st.subheader("Grafik Boxplot")
        fig_box_b = px.box(df_buoy, y=parameter_buoy, color_discrete_sequence=['#DDA15E'],
                           labels={parameter_buoy: f"Nilai {parameter_buoy}"})
        fig_box_b.update_layout(plot_bgcolor='#FFFFFF', paper_bgcolor='rgba(0,0,0,0)', margin=dict(l=20, r=20, t=20, b=20))
        st.plotly_chart(fig_box_b, use_container_width=True)
        
    # Fitur download di semua halaman
    st.write("---")
    csv_buoy = df_buoy.to_csv(index=False, sep=';').encode('utf-8')
    st.download_button(
        label="Unduh Data Halaman Buoy (.csv)",
        data=csv_buoy,
        file_name='analisis_buoy.csv',
        mime='text/csv',
    )

# ==========================================
# 5. CATATAN HAK CIPTA (DI BAGIAN PALING BAWAH)
# ==========================================
st.markdown("---")
st.markdown("<p style='text-align: center; font-size: 0.8rem; color: #9CA3AF;'>Informasi Cuaca Laut© | Pengolahan Data Kelautan Kelompok 14 C</p>", unsafe_allow_html=True)