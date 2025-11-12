import pytesseract
from PIL import Image, ImageEnhance, ImageFilter
from tkinter import filedialog, Tk, messagebox

# ===============================
# KONFIGURASI PATH TESSERACT
# ===============================
# Gunakan path yang sudah kamu temukan:
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Autopsy-4.21.0\autopsy\Tesseract-OCR\tesseract.exe"

# ===============================
# GUI SEDERHANA UNTUK PILIH GAMBAR
# ===============================
root = Tk()
root.withdraw()  # sembunyikan jendela utama

# Pilih file gambar
file_path = filedialog.askopenfilename(
    title="Pilih Gambar",
    filetypes=[("Gambar", "*.png *.jpg *.jpeg *.bmp *.tiff")]
)

if not file_path:
    messagebox.showinfo("Info", "Tidak ada gambar yang dipilih.")
else:
    try:
        # ===============================
        # PREPROCESSING GAMBAR (MENINGKATKAN AKURASI OCR)
        # ===============================
        image = Image.open(file_path)

        # Ubah ke grayscale
        image = image.convert("L")

        # Naikkan kontras agar teks lebih jelas
        enhancer = ImageEnhance.Contrast(image)
        image = enhancer.enhance(2)

        # Gunakan filter untuk mengurangi noise
        image = image.filter(ImageFilter.MedianFilter())

        # ===============================
        # JALANKAN OCR
        # ===============================
        text = pytesseract.image_to_string(image, lang="eng+ind")  # gunakan eng+ind untuk teks campuran

        # ===============================
        # TAMPILKAN HASIL
        # ===============================
        print("\n=== HASIL OCR ===\n")
        print(text.strip())

        messagebox.showinfo(
            "Hasil OCR",
            text.strip() if text.strip() else "Teks tidak terdeteksi."
        )

    except Exception as e:
        messagebox.showerror("Error", f"Terjadi kesalahan: {e}")
