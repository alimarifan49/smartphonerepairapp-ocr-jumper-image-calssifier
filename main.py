import os
import shutil
import re
import pytesseract
from PIL import Image, ImageEnhance, ImageFilter
import tkinter as tk
from tkinter import filedialog, ttk, messagebox
import threading

# -------------------------------------------------------
# KONFIGURASI PATH TESSERACT (GUNAKAN YANG BENAR)
# -------------------------------------------------------
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Autopsy-4.21.0\autopsy\Tesseract-OCR\tesseract.exe"

# -------------------------------------------------------
# DETEKSI HP DARI TEKS HASIL OCR
# -------------------------------------------------------
def deteksi_hp_dari_teks(teks):
    pola = r"(Samsung|Oppo|Vivo|Realme|Infinix|Redmi|Xiaomi|Tecno|Asus|Itel|Lenovo|Huawei)\s?[A-Za-z0-9\- ]+"
    match = re.search(pola, teks, re.IGNORECASE)
    if match:
        return match.group(0).strip().title()
    return "Tidak Terdeteksi"

# -------------------------------------------------------
# PREPROCESSING GAMBAR UNTUK MENINGKATKAN AKURASI
# -------------------------------------------------------
def preprocess_image(image_path):
    try:
        img = Image.open(image_path)
        img = img.convert("L")  # grayscale
        img = img.filter(ImageFilter.MedianFilter())
        enhancer = ImageEnhance.Contrast(img)
        img = enhancer.enhance(2.5)

        # resize 2x agar teks kecil lebih jelas
        new_size = (img.width * 2, img.height * 2)
        img = img.resize(new_size)

        # threshold sederhana
        img = img.point(lambda x: 0 if x < 150 else 255, '1')

        return img
    except Exception as e:
        print("Gagal preprocess:", e)
        return None

# -------------------------------------------------------
# PROSES UTAMA: DETEKSI DAN PENGELOMPOKAN GAMBAR
# -------------------------------------------------------
def proses_gambar(folder_input, folder_output, progress, log_box, tombol_mulai):
    semua_file = [f for f in os.listdir(folder_input)
                  if f.lower().endswith((".jpg", ".jpeg", ".png"))]
    total = len(semua_file)
    selesai = 0

    if total == 0:
        messagebox.showwarning("Tidak Ada Gambar", "Folder input tidak berisi file JPG/PNG.")
        tombol_mulai.config(state=tk.NORMAL)
        return

    os.makedirs(folder_output, exist_ok=True)

    for file in semua_file:
        path_gambar = os.path.join(folder_input, file)
        try:
            img = preprocess_image(path_gambar)
            if img is None:
                raise Exception("Gagal buka gambar")

            # OCR dengan konfigurasi yang lebih agresif
            teks = pytesseract.image_to_string(
                img, lang="eng+ind", config="--psm 6"
            )

            nama_hp = deteksi_hp_dari_teks(teks)

        except Exception as e:
            print("Error OCR:", e)
            nama_hp = "Tidak Terdeteksi"

        # Buat folder tujuan
        folder_tujuan = os.path.join(folder_output, nama_hp)
        os.makedirs(folder_tujuan, exist_ok=True)

        # Salin file
        try:
            shutil.copy2(path_gambar, folder_tujuan)
        except Exception:
            pass

        selesai += 1
        persen = int((selesai / total) * 100)
        progress["value"] = persen
        progress.update()
        log_box.insert(tk.END, f"{file} → {nama_hp}\n")
        log_box.see(tk.END)

    tombol_mulai.config(state=tk.NORMAL)
    messagebox.showinfo("Selesai", f"Proses selesai!\nTotal gambar: {total}")

# -------------------------------------------------------
# EVENT TOMBOL MULAI
# -------------------------------------------------------
def mulai_proses(entry_input, entry_output, progress, log_box, tombol_mulai):
    folder_input = entry_input.get().strip()
    folder_output = entry_output.get().strip()

    if not folder_input or not os.path.exists(folder_input):
        messagebox.showerror("Error", "Pilih folder input yang valid.")
        return
    if not folder_output:
        messagebox.showerror("Error", "Pilih folder output terlebih dahulu.")
        return

    tombol_mulai.config(state=tk.DISABLED)
    progress["value"] = 0
    log_box.delete(1.0, tk.END)

    threading.Thread(
        target=proses_gambar,
        args=(folder_input, folder_output, progress, log_box, tombol_mulai),
        daemon=True
    ).start()

# -------------------------------------------------------
# GUI APLIKASI
# -------------------------------------------------------
def buat_gui():
    root = tk.Tk()
    root.title("📱 JumperSorter - OCR Gambar HP (v1.3)")
    root.geometry("720x520")
    root.resizable(False, False)

    frame = ttk.Frame(root, padding=12)
    frame.pack(fill=tk.BOTH, expand=True)

    ttk.Label(frame, text="📱 JumperSorter - OCR Gambar HP", font=("Segoe UI", 14, "bold")).pack(pady=10)

    frame_input = ttk.Frame(frame)
    frame_input.pack(fill=tk.X, pady=6)
    ttk.Label(frame_input, text="Folder Input:").pack(side=tk.LEFT)
    entry_input = ttk.Entry(frame_input)
    entry_input.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
    ttk.Button(frame_input, text="Browse", command=lambda: entry_input.insert(0, filedialog.askdirectory())).pack(side=tk.LEFT)

    frame_output = ttk.Frame(frame)
    frame_output.pack(fill=tk.X, pady=6)
    ttk.Label(frame_output, text="Folder Output:").pack(side=tk.LEFT)
    entry_output = ttk.Entry(frame_output)
    entry_output.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
    ttk.Button(frame_output, text="Browse", command=lambda: entry_output.insert(0, filedialog.askdirectory())).pack(side=tk.LEFT)

    tombol_mulai = ttk.Button(
        frame, text="Mulai Proses",
        command=lambda: mulai_proses(entry_input, entry_output, progress, log_box, tombol_mulai)
    )
    tombol_mulai.pack(pady=12)

    progress = ttk.Progressbar(frame, length=650, mode="determinate")
    progress.pack(pady=5)

    ttk.Label(frame, text="Log Proses:").pack(anchor="w")
    log_box = tk.Text(frame, height=14, wrap="word", font=("Consolas", 9))
    log_box.pack(fill=tk.BOTH, expand=True, pady=5)

    ttk.Label(frame, text="© 2025 JumperSorter AI | Versi 1.3").pack(pady=5)

    root.mainloop()

# -------------------------------------------------------
# MAIN
# -------------------------------------------------------
if __name__ == "__main__":
    buat_gui()
