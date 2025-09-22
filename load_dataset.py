import os
import pandas as pd
import glob # Untuk mencari file dengan pola tertentu

# 1. Tentukan Path Dasar Dataset Anda
# Gunakan raw string (r"...") untuk menghindari masalah dengan backslash di Windows
dataset_base_path = r"C:\Users\naufa\OneDrive\Dokumen\Skripsi (TA)!!!\CAUCAFall\Dataset CAUCAFall\CAUCAFall"

# 2. Siapkan List untuk Menyimpan Data
all_data = []

# 3. Iterasi Melalui Folder Subjek
# Asumsi nama folder subjek adalah "Subject.1" hingga "Subject.10"
subject_folders = [f"Subject.{i}" for i in range(1, 11)]

for subject_folder_name in subject_folders:
    subject_path = os.path.join(dataset_base_path, subject_folder_name)

    # Pastikan itu adalah direktori
    if not os.path.isdir(subject_path):
        print(f"Warning: Folder subjek tidak ditemukan atau bukan direktori: {subject_path}")
        continue # Lanjut ke subjek berikutnya

    # Ekstrak ID subjek (misal: dari "Subject.1" menjadi 1)
    try:
        subject_id = int(subject_folder_name.split('.')[-1])
    except ValueError:
        print(f"Warning: Tidak bisa mendapatkan ID subjek dari nama folder: {subject_folder_name}")
        continue # Lanjut ke subjek berikutnya

    # 4. Iterasi Melalui Folder Aktivitas di dalam Folder Subjek
    activity_folders = os.listdir(subject_path)

    for activity_name in activity_folders:
        activity_path = os.path.join(subject_path, activity_name)

        # Pastikan itu adalah direktori
        if not os.path.isdir(activity_path):
            continue # Abaikan file atau item non-direktori

        # 5. Cari Semua File Gambar (.png) dalam Folder Aktivitas
        # Gunakan glob untuk mencari semua file .png dan urutkan agar frame berurutan
        image_files = sorted(glob.glob(os.path.join(activity_path, "*.png")))

        # (Opsional) Baca classes.txt jika perlu pemetaan nama kelas
        classes_path = os.path.join(activity_path, "classes.txt")
        class_names = ['nofall', 'fall'] # Default berdasarkan deskripsi Anda
        if os.path.exists(classes_path):
             try:
                 with open(classes_path, 'r') as f:
                     class_names = [line.strip() for line in f.readlines() if line.strip()]
             except Exception as e:
                 print(f"Error membaca {classes_path}: {e}. Menggunakan default: {class_names}")

        # (Opsional) Temukan file video .avi jika perlu
        video_files = glob.glob(os.path.join(activity_path, "*.avi"))
        video_path = video_files[0] if video_files else None # Ambil video pertama jika ada


        # 6. Iterasi Melalui Setiap File Gambar
        for img_path in image_files:
            # Dapatkan nama file dasar tanpa ekstensi (misal: "cas100001")
            base_filename = os.path.splitext(os.path.basename(img_path))[0]

            # Bentuk path file label (.txt) yang sesuai
            txt_path = os.path.join(activity_path, base_filename + ".txt")

            # 7. Baca File Label (.txt) jika ada
            if os.path.exists(txt_path):
                try:
                    with open(txt_path, 'r') as f_label:
                        line = f_label.readline().strip() # Baca baris pertama dan hapus whitespace
                        parts = line.split() # Pisahkan berdasarkan spasi

                        if len(parts) == 5:
                            class_index = int(parts[0])
                            x_center = float(parts[1])
                            y_center = float(parts[2])
                            width = float(parts[3])
                            height = float(parts[4])

                            # Dapatkan nama kelas dari index
                            class_name = class_names[class_index] if class_index < len(class_names) else f"unknown_index_{class_index}"

                            # Simpan informasi yang terkumpul
                            all_data.append({
                                'subject_id': subject_id,
                                'activity_name': activity_name,
                                'image_path': img_path,
                                'label_path': txt_path,
                                'class_index': class_index,
                                'class_name': class_name, # Tambahkan nama kelas
                                'bbox_x_center': x_center,
                                'bbox_y_center': y_center,
                                'bbox_width': width,
                                'bbox_height': height,
                                'video_path': video_path # Simpan path video terkait
                            })
                        else:
                            print(f"Warning: Format tidak sesuai di {txt_path}: {line}")

                except Exception as e:
                    print(f"Error saat memproses file {txt_path}: {e}")
            else:
                # Jika label .txt tidak ditemukan untuk .png ini
                 all_data.append({
                    'subject_id': subject_id,
                    'activity_name': activity_name,
                    'image_path': img_path,
                    'label_path': None, # Tandai label tidak ada
                    'class_index': -1, # Atau nilai penanda lain
                    'class_name': 'unknown',
                    'bbox_x_center': None,
                    'bbox_y_center': None,
                    'bbox_width': None,
                    'bbox_height': None,
                    'video_path': video_path
                })
                # print(f"Warning: File label tidak ditemukan untuk {img_path}")


# 8. Konversi List of Dictionaries menjadi Pandas DataFrame
df_caucafall = pd.DataFrame(all_data)

# 9. Tampilkan Beberapa Baris Pertama dan Informasi DataFrame
print("DataFrame berhasil dibuat!")
print(f"Jumlah total frame/baris data: {len(df_caucafall)}")
print("\nContoh 5 baris pertama:")
print(df_caucafall.head())
print("\nInformasi DataFrame:")
df_caucafall.info()

# (Opsional) Simpan DataFrame ke file CSV untuk penggunaan nanti
# csv_output_path = r"C:\Users\naufa\OneDrive\Dokumen\Skripsi (TA)!!!\Python Env\caucafall_metadata.csv"
# df_caucafall.to_csv(csv_output_path, index=False)
# print(f"\nDataFrame disimpan ke: {csv_output_path}")

# --- Tambahan untuk Menyimpan ke CSV dan Excel ---

# (Pastikan kode sebelumnya yang membuat df_caucafall sudah ada di atas bagian ini)

# Tentukan folder dan nama file output
# File akan disimpan di folder yang sama dengan script Python Anda ('Python Env')
output_folder = r"C:\Users\naufa\OneDrive\Dokumen\Skripsi (TA)!!!\Python Env"
csv_filename = "caucafall_metadata.csv"
excel_filename = "caucafall_metadata.xlsx"

# Buat path lengkap untuk file output
csv_output_path = os.path.join(output_folder, csv_filename)
excel_output_path = os.path.join(output_folder, excel_filename)

print("\nMencoba menyimpan DataFrame...")

# 1. Simpan ke File CSV
try:
    # index=False agar index DataFrame (0, 1, 2, ...) tidak ikut ditulis ke file CSV
    df_caucafall.to_csv(csv_output_path, index=False, encoding='utf-8')
    print(f"-> DataFrame berhasil disimpan ke CSV: {csv_output_path}")
except Exception as e:
    print(f"Error saat menyimpan ke CSV: {e}")

# 2. Simpan ke File Excel
try:
    # index=False agar index DataFrame tidak ikut ditulis ke file Excel
    # sheet_name untuk memberi nama sheet di dalam file Excel
    df_caucafall.to_excel(excel_output_path, index=False, sheet_name='CAUCAFall Data')
    print(f"-> DataFrame berhasil disimpan ke Excel: {excel_output_path}")
except ImportError:
    # Pesan ini akan muncul jika 'openpyxl' belum terinstall
    print("Error: Library 'openpyxl' tidak ditemukan.")
    print("       Silakan install dengan menjalankan 'pip install openpyxl' di terminal Anda untuk menyimpan ke format Excel (.xlsx).")
except Exception as e:
    print(f"Error saat menyimpan ke Excel: {e}")

# --- Akhir Tambahan ---