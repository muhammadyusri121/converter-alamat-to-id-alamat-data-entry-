# import pandas as pd
# import re
# import os
# from rapidfuzz import process, fuzz

# # === [1] Path file dan folder output ===
# rekap_path = "Dataset/Dataset.xlsx"
# referensi_path = "Template/Desa_Kecamatan_KEPULAUAN BANGKA BELITUNG.xlsx"
# output_folder = "output_konversi"

# os.makedirs(output_folder, exist_ok=True)

# # === [2] Baca semua sheet dari file rekap (biasanya 1) ===
# rekap_sheets = pd.read_excel(rekap_path, sheet_name=None)
# rekap = pd.concat(rekap_sheets.values(), ignore_index=True)

# # === [3] Baca semua sheet dari referensi wilayah ===
# ref_sheets = pd.read_excel(referensi_path, sheet_name=None)
# referensi_list = []
# for name, df in ref_sheets.items():
#     df.columns = df.columns.str.strip()
#     if {"Kabupaten", "Kecamatan"}.issubset(df.columns):
#         df["sheet_asal"] = name
#         referensi_list.append(df)
#         print(f"✅ Sheet referensi '{name}' dimuat ({len(df)} baris).")
#     else:
#         print(f"⚠️ Sheet '{name}' dilewati (tidak sesuai format).")

# referensi = pd.concat(referensi_list, ignore_index=True)
# print(f"\n📊 Total referensi gabungan: {len(referensi)} baris dari {len(referensi_list)} sheet.\n")

# # === [4] Fungsi normalisasi teks ===
# def normal(s):
#     if pd.isna(s):
#         return ""
#     s = str(s).lower().strip()
#     s = re.sub(r"[^a-z0-9]", "", s)  # hapus semua spasi dan simbol
#     return s

# rekap.columns = rekap.columns.str.strip()
# rekap["kabupaten_nama"] = rekap.get("id_kabupaten", "").apply(normal)
# rekap["kecamatan_nama"] = rekap.get("id_kecamatan", "").apply(normal)
# rekap["desa_nama"] = rekap.get("id_desa", "").apply(normal)

# referensi["kabupaten_nama"] = referensi["Kabupaten"].apply(normal)
# referensi["kecamatan_nama"] = referensi["Kecamatan"].apply(normal)
# referensi["desa_nama"] = referensi["Desa"].apply(normal)

# # === [5] Tambahkan kolom hasil ===
# rekap["id_kabupaten_ref"] = None
# rekap["id_kecamatan_ref"] = None
# rekap["id_desa_ref"] = None
# rekap["nama_ref_asal"] = None

# # === [6] Fungsi fuzzy finder ===
# def fuzzy_find(val, kolom, threshold=85):
#     if not val:
#         return None, 0
#     res = process.extractOne(val, kolom, scorer=fuzz.partial_ratio)
#     if res and res[1] >= threshold:
#         return res[0], res[1]
#     return None, res[1] if res else 0

# # === [7] Proses konversi bertingkat ===
# for i, row in rekap.iterrows():
#     desa, kec, kab = row["desa_nama"], row["kecamatan_nama"], row["kabupaten_nama"]

#     # --- CARI DESA ---
#     match = referensi[referensi["desa_nama"] == desa]
#     if not match.empty:
#         rekap.at[i, "id_desa_ref"] = match.iloc[0]["ID Desa"]
#         rekap.at[i, "id_kecamatan_ref"] = match.iloc[0]["ID Kecamatan"]
#         rekap.at[i, "id_kabupaten_ref"] = match.iloc[0]["ID Kabupaten"]
#         rekap.at[i, "nama_ref_asal"] = match.iloc[0]["sheet_asal"]
#         continue
#     fuzzy_val, score = fuzzy_find(desa, referensi["desa_nama"])
#     if fuzzy_val:
#         m = referensi[referensi["desa_nama"] == fuzzy_val]
#         if not m.empty:
#             rekap.at[i, "id_desa_ref"] = m.iloc[0]["ID Desa"]
#             rekap.at[i, "id_kecamatan_ref"] = m.iloc[0]["ID Kecamatan"]
#             rekap.at[i, "id_kabupaten_ref"] = m.iloc[0]["ID Kabupaten"]
#             rekap.at[i, "nama_ref_asal"] = m.iloc[0]["sheet_asal"]
#             continue

#     # --- CARI KECAMATAN ---
#     match = referensi[referensi["kecamatan_nama"] == kec]
#     if not match.empty:
#         rekap.at[i, "id_kecamatan_ref"] = match.iloc[0]["ID Kecamatan"]
#         rekap.at[i, "id_kabupaten_ref"] = match.iloc[0]["ID Kabupaten"]
#         rekap.at[i, "nama_ref_asal"] = match.iloc[0]["sheet_asal"]
#         continue
#     fuzzy_val, score = fuzzy_find(kec, referensi["kecamatan_nama"])
#     if fuzzy_val:
#         m = referensi[referensi["kecamatan_nama"] == fuzzy_val]
#         if not m.empty:
#             rekap.at[i, "id_kecamatan_ref"] = m.iloc[0]["ID Kecamatan"]
#             rekap.at[i, "id_kabupaten_ref"] = m.iloc[0]["ID Kabupaten"]
#             rekap.at[i, "nama_ref_asal"] = m.iloc[0]["sheet_asal"]
#             continue

#     # --- CARI KABUPATEN ---
#     match = referensi[referensi["kabupaten_nama"] == kab]
#     if not match.empty:
#         rekap.at[i, "id_kabupaten_ref"] = match.iloc[0]["ID Kabupaten"]
#         rekap.at[i, "nama_ref_asal"] = match.iloc[0]["sheet_asal"]
#         continue
#     fuzzy_val, score = fuzzy_find(kab, referensi["kabupaten_nama"])
#     if fuzzy_val:
#         m = referensi[referensi["kabupaten_nama"] == fuzzy_val]
#         if not m.empty:
#             rekap.at[i, "id_kabupaten_ref"] = m.iloc[0]["ID Kabupaten"]
#             rekap.at[i, "nama_ref_asal"] = m.iloc[0]["sheet_asal"]

# # === [8] Format hasil akhir seperti template ===
# rekap["id_kabupaten"] = rekap["id_kabupaten_ref"]
# rekap["id_kecamatan"] = rekap["id_kecamatan_ref"]
# rekap["id_desa"] = rekap["id_desa_ref"]

# # Hapus kolom bantu
# hapus_kolom = [
#     "kabupaten_nama", "kecamatan_nama", "desa_nama",
#     "id_kabupaten_ref", "id_kecamatan_ref", "id_desa_ref",
#     "nama_ref_asal"
# ]
# rekap = rekap.drop(columns=[c for c in hapus_kolom if c in rekap.columns])

# # === [9] Simpan hasil ===
# output_path = os.path.join(output_folder, "data_konversi_final.csv")
# rekap.to_csv(output_path, index=False, encoding="utf-8-sig")

# # === [10] Cek apakah ada data yang tidak ditemukan ===
# tidak_ditemukan = rekap[
#     rekap["id_kabupaten"].isna() & rekap["id_kecamatan"].isna()
# ]
# if len(tidak_ditemukan) > 0:
#     log_path = os.path.join(output_folder, "data_tidak_ditemukan.csv")
#     tidak_ditemukan.to_csv(log_path, index=False, encoding="utf-8-sig")
#     print(f"⚠️ {len(tidak_ditemukan)} baris tidak ditemukan → lihat: {log_path}")
# else:
#     print("✅ Semua data berhasil dikonversi (tidak ada yang gagal).")

# print(f"📁 Hasil akhir disimpan di: {output_path}")


import pandas as pd
import re
import os
from rapidfuzz import process, fuzz

# === [1] PATH FILE DAN FOLDER OUTPUT ===
rekap_path = "Dataset/Dataset.xlsx"
referensi_path = "Template/Desa_Kecamatan_KEPULAUAN BANGKA BELITUNG.xlsx"
output_folder = "output_konversi"

os.makedirs(output_folder, exist_ok=True)

# === [2] BACA SEMUA SHEET DARI FILE REKAP ===
rekap_sheets = pd.read_excel(rekap_path, sheet_name=None)
rekap = pd.concat(rekap_sheets.values(), ignore_index=True)

# === [3] BACA SEMUA SHEET DARI REFERENSI ===
ref_sheets = pd.read_excel(referensi_path, sheet_name=None)
referensi_list = []
for name, df in ref_sheets.items():
    df.columns = df.columns.str.strip()
    if {"Kabupaten", "Kecamatan"}.issubset(df.columns):
        df["sheet_asal"] = name
        referensi_list.append(df)
        print(f"✅ Sheet referensi '{name}' dimuat ({len(df)} baris).")
    else:
        print(f"⚠️ Sheet '{name}' dilewati (tidak sesuai format).")

referensi = pd.concat(referensi_list, ignore_index=True)
print(f"\n📊 Total referensi gabungan: {len(referensi)} baris dari {len(referensi_list)} sheet.\n")

# === [4] NORMALISASI TEKS ===
def normal(s):
    if pd.isna(s):
        return ""
    s = str(s).lower().strip()
    s = re.sub(r"[^a-z0-9]", "", s)  # hapus semua spasi dan simbol
    return s

rekap.columns = rekap.columns.str.strip()
rekap["kabupaten_nama"] = rekap.get("id_kabupaten", "").apply(normal)
rekap["kecamatan_nama"] = rekap.get("id_kecamatan", "").apply(normal)
rekap["desa_nama"] = rekap.get("id_desa", "").apply(normal)

referensi["kabupaten_nama"] = referensi["Kabupaten"].apply(normal)
referensi["kecamatan_nama"] = referensi["Kecamatan"].apply(normal)
referensi["desa_nama"] = referensi["Desa"].apply(normal)

# === [5] TAMBAHKAN KOLOM HASIL ===
rekap["id_kabupaten_ref"] = None
rekap["id_kecamatan_ref"] = None
rekap["id_desa_ref"] = None
rekap["nama_ref_asal"] = None
rekap["match_note"] = None  # kolom catatan hasil fuzzy match

# === [6] FUNGSI FUZZY FINDER ===
def fuzzy_find(val, kolom, threshold=85):
    if not val:
        return None, 0
    res = process.extractOne(val, kolom, scorer=fuzz.partial_ratio)
    if res and res[1] >= threshold:
        return res[0], res[1]
    return None, res[1] if res else 0

# === [7] PROSES KONVERSI BERTINGKAT ===
for i, row in rekap.iterrows():
    desa, kec, kab = row["desa_nama"], row["kecamatan_nama"], row["kabupaten_nama"]

    # --- CARI DESA ---
    match = referensi[referensi["desa_nama"] == desa]
    if not match.empty:
        rekap.at[i, "id_desa_ref"] = match.iloc[0]["ID Desa"]
        rekap.at[i, "id_kecamatan_ref"] = match.iloc[0]["ID Kecamatan"]
        rekap.at[i, "id_kabupaten_ref"] = match.iloc[0]["ID Kabupaten"]
        rekap.at[i, "nama_ref_asal"] = match.iloc[0]["sheet_asal"]
        continue

    fuzzy_val, score = fuzzy_find(desa, referensi["desa_nama"])
    if fuzzy_val:
        m = referensi[referensi["desa_nama"] == fuzzy_val]
        if not m.empty:
            rekap.at[i, "id_desa_ref"] = m.iloc[0]["ID Desa"]
            rekap.at[i, "id_kecamatan_ref"] = m.iloc[0]["ID Kecamatan"]
            rekap.at[i, "id_kabupaten_ref"] = m.iloc[0]["ID Kabupaten"]
            rekap.at[i, "nama_ref_asal"] = m.iloc[0]["sheet_asal"]
            rekap.at[i, "match_note"] = f"Desa: {desa} ≈ {fuzzy_val} ({score}%)"
            continue

    # --- CARI KECAMATAN ---
    match = referensi[referensi["kecamatan_nama"] == kec]
    if not match.empty:
        rekap.at[i, "id_kecamatan_ref"] = match.iloc[0]["ID Kecamatan"]
        rekap.at[i, "id_kabupaten_ref"] = match.iloc[0]["ID Kabupaten"]
        rekap.at[i, "nama_ref_asal"] = match.iloc[0]["sheet_asal"]
        continue

    fuzzy_val, score = fuzzy_find(kec, referensi["kecamatan_nama"])
    if fuzzy_val:
        m = referensi[referensi["kecamatan_nama"] == fuzzy_val]
        if not m.empty:
            rekap.at[i, "id_kecamatan_ref"] = m.iloc[0]["ID Kecamatan"]
            rekap.at[i, "id_kabupaten_ref"] = m.iloc[0]["ID Kabupaten"]
            rekap.at[i, "nama_ref_asal"] = m.iloc[0]["sheet_asal"]
            rekap.at[i, "match_note"] = f"Kecamatan: {kec} ≈ {fuzzy_val} ({score}%)"
            continue

    # --- CARI KABUPATEN ---
    match = referensi[referensi["kabupaten_nama"] == kab]
    if not match.empty:
        rekap.at[i, "id_kabupaten_ref"] = match.iloc[0]["ID Kabupaten"]
        rekap.at[i, "nama_ref_asal"] = match.iloc[0]["sheet_asal"]
        continue

    fuzzy_val, score = fuzzy_find(kab, referensi["kabupaten_nama"])
    if fuzzy_val:
        m = referensi[referensi["kabupaten_nama"] == fuzzy_val]
        if not m.empty:
            rekap.at[i, "id_kabupaten_ref"] = m.iloc[0]["ID Kabupaten"]
            rekap.at[i, "nama_ref_asal"] = m.iloc[0]["sheet_asal"]
            rekap.at[i, "match_note"] = f"Kabupaten: {kab} ≈ {fuzzy_val} ({score}%)"

# === [8] FORMAT HASIL AKHIR ===
rekap["id_kabupaten"] = rekap["id_kabupaten_ref"]
rekap["id_kecamatan"] = rekap["id_kecamatan_ref"]
rekap["id_desa"] = rekap["id_desa_ref"]

# Hapus kolom bantu, kecuali match_note
hapus_kolom = [
    "kabupaten_nama", "kecamatan_nama", "desa_nama",
    "id_kabupaten_ref", "id_kecamatan_ref", "id_desa_ref",
    "nama_ref_asal"
]
rekap = rekap.drop(columns=[c for c in hapus_kolom if c in rekap.columns])

# Urutkan agar match_note di akhir
kolom_utama = [c for c in rekap.columns if c != "match_note"]
rekap = rekap[kolom_utama + ["match_note"]]

# === [9] SIMPAN HASIL ===
output_path = os.path.join(output_folder, "data_konversi_final.csv")
rekap.to_csv(output_path, index=False, encoding="utf-8-sig")

# === [10] CEK DATA TIDAK DITEMUKAN ===
tidak_ditemukan = rekap[
    rekap["id_kabupaten"].isna() & rekap["id_kecamatan"].isna()
]
if len(tidak_ditemukan) > 0:
    log_path = os.path.join(output_folder, "data_tidak_ditemukan.csv")
    tidak_ditemukan.to_csv(log_path, index=False, encoding="utf-8-sig")
    print(f"⚠️ {len(tidak_ditemukan)} baris tidak ditemukan → lihat: {log_path}")
else:
    print("✅ Semua data berhasil dikonversi (tidak ada yang gagal).")

print(f"📁 Hasil akhir disimpan di: {output_path}")
