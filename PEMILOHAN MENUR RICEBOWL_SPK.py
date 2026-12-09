import streamlit as st
import pandas as pd
import numpy as np
from io import BytesIO
from datetime import datetime

st.set_page_config(page_title="SPK Pemilihan Menu Rice Bowl", page_icon="🍚", layout="wide")

# -------------------- DATA AWAL --------------------
DEFAULT_MENU = [
    {"Kode": "A1", "Nama Menu": "Chicken Original", "Harga (Rp)": 28000, "Rasa": 4, "Popularitas": 4, "Nutrisi": 3, "Waktu (menit)": 10},
    {"Kode": "A2", "Nama Menu": "Beef Teriyaki", "Harga (Rp)": 40000, "Rasa": 4, "Popularitas": 3, "Nutrisi": 3, "Waktu (menit)": 15},
    {"Kode": "A3", "Nama Menu": "Chicken Black Pepper", "Harga (Rp)": 38000, "Rasa": 5, "Popularitas": 4, "Nutrisi": 3, "Waktu (menit)": 12},
    {"Kode": "A4", "Nama Menu": "Chicken Mentai", "Harga (Rp)": 38000, "Rasa": 5, "Popularitas": 5, "Nutrisi": 3, "Waktu (menit)": 15},
    {"Kode": "A5", "Nama Menu": "Chicken Geprek Komplit", "Harga (Rp)": 35000, "Rasa": 4, "Popularitas": 3, "Nutrisi": 4, "Waktu (menit)": 15},
    {"Kode": "A6", "Nama Menu": "Chicken Geprek", "Harga (Rp)": 30000, "Rasa": 4, "Popularitas": 4, "Nutrisi": 3, "Waktu (menit)": 12},
    {"Kode": "A7", "Nama Menu": "Chicken Mushroom", "Harga (Rp)": 38000, "Rasa": 4, "Popularitas": 3, "Nutrisi": 4, "Waktu (menit)": 15},
    {"Kode": "A8", "Nama Menu": "Chicken Salted Egg", "Harga (Rp)": 38000, "Rasa": 4, "Popularitas": 4, "Nutrisi": 3, "Waktu (menit)": 15},
]
DEFAULT_CRITERIA = pd.DataFrame([
    {"Kode": "C1", "Kriteria": "Harga", "Bobot": 0.25, "Atribut": "Cost", "Kolom": "Harga (Rp)"},
    {"Kode": "C2", "Kriteria": "Rasa", "Bobot": 0.30, "Atribut": "Benefit", "Kolom": "Rasa"},
    {"Kode": "C3", "Kriteria": "Popularitas", "Bobot": 0.20, "Atribut": "Benefit", "Kolom": "Popularitas"},
    {"Kode": "C4", "Kriteria": "Nutrisi", "Bobot": 0.15, "Atribut": "Benefit", "Kolom": "Nutrisi"},
    {"Kode": "C5", "Kriteria": "Waktu penyajian", "Bobot": 0.10, "Atribut": "Cost", "Kolom": "Waktu (menit)"},
])

if "menu" not in st.session_state:
    st.session_state.menu = pd.DataFrame(DEFAULT_MENU)
if "criteria" not in st.session_state:
    st.session_state.criteria = DEFAULT_CRITERIA.copy()

def rupiah(x):
    return "Rp" + f"{int(x):,}".replace(",", ".")

def calculate():
    menu = st.session_state.menu.copy()
    criteria = st.session_state.criteria.copy()
    if menu.empty or criteria.empty:
        return pd.DataFrame(), pd.DataFrame(), pd.DataFrame()
    weights = pd.to_numeric(criteria["Bobot"], errors="coerce").fillna(0)
    if weights.sum() <= 0:
        return pd.DataFrame(), pd.DataFrame(), pd.DataFrame()
    weights = weights / weights.sum()
    norm = pd.DataFrame(index=menu.index)
    for _, c in criteria.iterrows():
        col = c["Kolom"]
        vals = pd.to_numeric(menu[col], errors="coerce").fillna(0)
        if c["Atribut"] == "Cost":
            denom = vals.min()
            norm[c["Kode"]] = (denom / vals.replace(0, np.nan)).fillna(0) if denom > 0 else 0
        else:
            denom = vals.max()
            norm[c["Kode"]] = (vals / denom) if denom > 0 else 0
    scores = norm.mul(weights.to_numpy(), axis=1).sum(axis=1)
    result = menu[["Kode", "Nama Menu"]].copy()
    result["Nilai Preferensi"] = scores
    result = result.sort_values("Nilai Preferensi", ascending=False).reset_index(drop=True)
    result.insert(0, "Peringkat", range(1, len(result) + 1))
    norm_out = pd.concat([menu[["Kode", "Nama Menu"]].reset_index(drop=True), norm.reset_index(drop=True)], axis=1)
    return norm_out, result, menu

st.title("Sistem Pendukung Keputusan Pemilihan Menu Rice Bowl")
st.caption("Metode Simple Additive Weighting (SAW) • C'BOWL")

with st.sidebar:
    st.markdown("### Menu Aplikasi")
    page = st.radio(
        "Pilih halaman",
        ["Dashboard", "Data Menu", "Data Kriteria", "Data Penilaian", "Perhitungan SAW", "Hasil Perankingan", "Laporan"],
        label_visibility="collapsed"
    )
    st.divider()
    st.caption("Data dapat diubah melalui tabel pada setiap halaman. Perhitungan akan diperbarui otomatis.")

norm, ranking, menu_data = calculate()
criteria = st.session_state.criteria.copy()
weight_total = pd.to_numeric(criteria["Bobot"], errors="coerce").fillna(0).sum()

if page == "Dashboard":
    st.subheader("Dashboard")
    st.write("Ringkasan data penilaian menu rice bowl.")
    c1, c2, c3 = st.columns(3)
    c1.metric("Jumlah Menu", len(st.session_state.menu))
    c2.metric("Jumlah Kriteria", len(criteria))
    c3.metric("Total Bobot", f"{weight_total:.2f}")
    if not ranking.empty:
        best = ranking.iloc[0]
        st.success(f"Menu dengan nilai tertinggi saat ini: **{best['Nama Menu']}** ({best['Nilai Preferensi']:.4f}).")
        st.markdown("#### Lima peringkat teratas")
        st.dataframe(ranking.head(5).style.format({"Nilai Preferensi": "{:.4f}"}), use_container_width=True, hide_index=True)
    st.markdown("#### Kriteria yang digunakan")
    st.dataframe(criteria[["Kode", "Kriteria", "Bobot", "Atribut"]], use_container_width=True, hide_index=True)

elif page == "Data Menu":
    st.subheader("Data Menu")
    st.write("Ubah nama menu atau kode alternatif. Perubahan akan digunakan pada perhitungan SAW.")
    edited = st.data_editor(
        st.session_state.menu,
        use_container_width=True,
        hide_index=True,
        num_rows="dynamic",
        column_config={
            "Kode": st.column_config.TextColumn("Kode", required=True),
            "Nama Menu": st.column_config.TextColumn("Nama Menu", required=True),
            "Harga (Rp)": st.column_config.NumberColumn("Harga (Rp)", min_value=1, step=1000, format="%d"),
            "Rasa": st.column_config.NumberColumn("Rasa", min_value=1, max_value=5, step=1),
            "Popularitas": st.column_config.NumberColumn("Popularitas", min_value=1, max_value=5, step=1),
            "Nutrisi": st.column_config.NumberColumn("Nutrisi", min_value=1, max_value=5, step=1),
            "Waktu (menit)": st.column_config.NumberColumn("Waktu (menit)", min_value=1, step=1),
        },
        key="menu_editor"
    )
    st.session_state.menu = edited
    st.caption("Untuk menambah menu, isi baris kosong di bagian bawah tabel. Hapus baris untuk menghapus alternatif.")

elif page == "Data Kriteria":
    st.subheader("Data Kriteria")
    st.write("Bobot awal mengikuti rancangan pada makalah. Bobot dapat disesuaikan; sistem akan menormalkan bobot berdasarkan jumlahnya.")
    edited = st.data_editor(
        st.session_state.criteria,
        use_container_width=True,
        hide_index=True,
        num_rows="fixed",
        column_config={
            "Kode": st.column_config.TextColumn("Kode", disabled=True),
            "Kriteria": st.column_config.TextColumn("Kriteria", required=True),
            "Bobot": st.column_config.NumberColumn("Bobot", min_value=0.0, max_value=1.0, step=0.05, format="%.2f"),
            "Atribut": st.column_config.SelectboxColumn("Atribut", options=["Benefit", "Cost"], required=True),
            "Kolom": st.column_config.SelectboxColumn("Kolom data", options=["Harga (Rp)", "Rasa", "Popularitas", "Nutrisi", "Waktu (menit)"], required=True),
        },
        key="criteria_editor"
    )
    st.session_state.criteria = edited
    total = pd.to_numeric(edited["Bobot"], errors="coerce").fillna(0).sum()
    st.metric("Jumlah bobot", f"{total:.2f}")
    if not np.isclose(total, 1.0):
        st.info("Jumlah bobot tidak sama dengan 1,00. Sistem akan menormalkan bobot secara otomatis saat perhitungan.")

elif page == "Data Penilaian":
    st.subheader("Data Penilaian")
    st.write("Nilai harga dan waktu menggunakan angka asli. Rasa, popularitas, dan nutrisi menggunakan skala 1–5.")
    cols = ["Kode", "Nama Menu", "Harga (Rp)", "Rasa", "Popularitas", "Nutrisi", "Waktu (menit)"]
    st.dataframe(st.session_state.menu[cols], use_container_width=True, hide_index=True)
    st.caption("Untuk mengubah angka penilaian, buka halaman Data Menu. Nilai 1 berarti paling rendah dan 5 paling tinggi untuk skala penilaian.")

elif page == "Perhitungan SAW":
    st.subheader("Perhitungan SAW")
    st.markdown("**Bobot kriteria**")
    st.dataframe(criteria[["Kode", "Kriteria", "Bobot", "Atribut"]], use_container_width=True, hide_index=True)
    if norm.empty:
        st.warning("Masukkan data menu dan kriteria terlebih dahulu.")
    else:
        st.markdown("**Matriks keputusan (X)**")
        st.dataframe(st.session_state.menu, use_container_width=True, hide_index=True)
        st.markdown("**Matriks normalisasi (R)**")
        st.dataframe(norm.style.format({c: "{:.4f}" for c in norm.columns if c.startswith("C")}), use_container_width=True, hide_index=True)
        st.markdown("**Rumus nilai preferensi:** Vᵢ = Σ (wⱼ × rᵢⱼ)")
        st.write("Setiap nilai normalisasi dikalikan dengan bobot kriteria, kemudian seluruh hasilnya dijumlahkan.")

elif page == "Hasil Perankingan":
    st.subheader("Hasil Perankingan")
    if ranking.empty:
        st.warning("Belum ada hasil perhitungan.")
    else:
        first = ranking.iloc[0]
        st.success(f"Rekomendasi saat ini: **{first['Nama Menu']}** dengan nilai {first['Nilai Preferensi']:.4f}.")
        st.dataframe(ranking.style.format({"Nilai Preferensi": "{:.4f}"}), use_container_width=True, hide_index=True)
        chart_data = ranking.set_index("Nama Menu")[["Nilai Preferensi"]]
        st.bar_chart(chart_data)

elif page == "Laporan":
    st.subheader("Laporan Hasil Perhitungan")
    st.write("Laporan disusun dari data menu, kriteria, matriks normalisasi, dan hasil perankingan yang sedang tersimpan.")
    if ranking.empty:
        st.warning("Data belum cukup untuk membuat laporan.")
    else:
        st.markdown("#### 1. Data kriteria dan bobot")
        st.dataframe(criteria[["Kode", "Kriteria", "Bobot", "Atribut"]], use_container_width=True, hide_index=True)
        st.markdown("#### 2. Data alternatif dan penilaian")
        st.dataframe(st.session_state.menu, use_container_width=True, hide_index=True)
        st.markdown("#### 3. Matriks normalisasi")
        st.dataframe(norm.style.format({c: "{:.4f}" for c in norm.columns if c.startswith("C")}), use_container_width=True, hide_index=True)
        st.markdown("#### 4. Hasil perankingan")
        st.dataframe(ranking.style.format({"Nilai Preferensi": "{:.4f}"}), use_container_width=True, hide_index=True)
        best = ranking.iloc[0]
        st.markdown(f"**Kesimpulan:** Berdasarkan perhitungan metode Simple Additive Weighting (SAW), alternatif dengan nilai preferensi tertinggi adalah **{best['Nama Menu']}** dengan nilai **{best['Nilai Preferensi']:.4f}**.")
        report_csv = ranking.to_csv(index=False).encode("utf-8-sig")
        all_data = st.session_state.menu.merge(ranking[["Kode", "Peringkat", "Nilai Preferensi"]], on="Kode", how="left")
        csv_all = all_data.to_csv(index=False).encode("utf-8-sig")
        st.download_button("Unduh hasil perankingan (CSV)", report_csv, "hasil_perankingan_saw.csv", "text/csv")
        st.download_button("Unduh data lengkap dan peringkat (CSV)", csv_all, "laporan_saw_cbowl.csv", "text/csv")
        st.caption("Tanggal laporan: " + datetime.now().strftime("%d-%m-%Y %H:%M"))

st.divider()
st.caption("Catatan: data penilaian awal merupakan data simulasi sesuai contoh pada makalah. Ganti angka berdasarkan hasil observasi atau wawancara untuk memperoleh rekomendasi yang sesuai kondisi sebenarnya.")
