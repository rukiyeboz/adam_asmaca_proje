import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
from tkinter import PhotoImage
import pyodbc
import pygame

# Müzik durumunu takip etmek için bir global değişken
muzik_durum = False  # Müzik başlatılmadı


# Müzik başlatma fonksiyonu
def muzik_baslat(dosya_adi):
    try:
        pygame.mixer.init()  # Pygame ses sistemini başlat
        pygame.mixer.music.load("music.mp3.mp3")  # Müzik dosyasını yükle
        pygame.mixer.music.play(-1)  # Sonsuz döngüde çal
    except Exception as e:
        print(f"Müzik yüklenemedi: {e}")

muzik_baslat("music.mp3.mp3")  # Müzik dosyanızın ismini buraya yazın

# Müzik durdurma fonksiyonu
def muzik_durdur():
    global muzik_durum
    if muzik_durum:
        pygame.mixer.music.stop()  # Müzikleri durdur
        muzik_durum = False  # Müzik durdu
    else:
        muzik_baslat("arka_plan_muzik.mp3")  # Müzik dosyanızı belirtin
        muzik_durum = True  # Müzik çalıyor





# Veritabanı bağlantısı
def sql_baglanti():
    try:
        conn = pyodbc.connect(
            "Driver={SQL Server};"
            "Server=DESKTOP-LKTN91M;"  # Sunucu adı
            "Database=adam_asmaca;"    # Veritabanı adı
            "Trusted_Connection=yes;"
        )
        return conn
    except Exception as e:
        messagebox.showerror("Veritabanı Hatası", f"Veritabanı bağlantısı kurulamadı: {e}")
        return None

# Kullanıcı adı ve şifre kontrolü
def kullanici_adi_ve_sifre_kontrol(kullanici_adi, sifre):
    conn = sql_baglanti()
    if not conn:
        return False

    cursor = conn.cursor()
    try:
        # Kullanıcı adı ve şifre doğrulama
        cursor.execute("SELECT id FROM kullanicilar WHERE isim = ? AND sifre = ?", (kullanici_adi, sifre))
        sonuc = cursor.fetchone()
        conn.close()
        return bool(sonuc)
    except Exception as e:
        messagebox.showerror("Veritabanı Hatası", f"Kullanıcı adı ve şifre kontrol edilemedi: {e}")
        conn.close()
        return False

# Misafir girişi için kullanıcı adı ve şifre kontrolsüz geçiş
def misafir_girisi():
    oyun_baslat("Misafir")

# Oyuncu adı ve şifre doğrulama
def oyuncu_adi_ve_sifre_dogrula():
    oyuncu_adi = kullanici_entry.get().strip()
    sifre = sifre_entry.get().strip()
    if not oyuncu_adi or not sifre:
        messagebox.showwarning("Uyarı", "Lütfen bir isim ve şifre girin!")
        return

    if not kullanici_adi_ve_sifre_kontrol(oyuncu_adi, sifre):
        messagebox.showerror("Hata", "Kullanıcı adı veya şifre hatalı!")
    else:
        messagebox.showinfo("Başarılı", f"Hoşgeldiniz, {oyuncu_adi}!")
        oyuncu_adi_giris_penceresi.destroy()
        oyun_baslat(oyuncu_adi)

# Veritabanından rastgele kelime ve kategori seçme
def kelime_ve_kategori_getir():
    conn = sql_baglanti()
    if not conn:
        return None, None

    cursor = conn.cursor()
    try:
        cursor.execute("""
            SELECT kelimeler.kelime, kategoriler.kategori_ad
            FROM kelimeler
            JOIN kategoriler ON kelimeler.kategori_id = kategoriler.id
            ORDER BY NEWID()
        """)
        sonuc = cursor.fetchone()
        conn.close()
        return (sonuc[0], sonuc[1]) if sonuc else (None, None)
    except Exception as e:
        messagebox.showerror("Veritabanı Hatası", f"Kelime ve kategori alınamadı: {e}")
        conn.close()
        return None, None

# Alfabe butonlarını yeniden aktif hale getir ve renklerini sıfırla
def alfabe_butonlarini_yeniden_aktif_et():
    global alfabe_butonlari
    for harf, buton in alfabe_butonlari.items():
        buton.config(state="normal", bg="SystemButtonFace", fg="black")  # Varsayılan renkler ve aktif durum

# Tahmin kontrol
def tahmin_kontrol(harf):
    global skor, yanlis_sayisi, tireler, kelime, kategori, oyun_penceresi

    if harf in kelime.lower():
        for index, letter in enumerate(kelime.lower()):
            if letter == harf:
                tireler[index] = kelime[index]
        kelime_label.config(text=" ".join(tireler))

        if "_" not in tireler:  # Eğer kelime tamamlandıysa
            
            skor += 10
            skor_label.config(text=f"Skor: {skor}")
            messagebox.showinfo("Tebrikler!", f"Kelimeyi buldunuz! Skor: {skor}")

            kelime, kategori = kelime_ve_kategori_getir()
            if not kelime:
                messagebox.showinfo("Oyun Bitti!", f"Final skorunuz: {skor}")
                oyun_penceresi.destroy()
                return

            tireler = ["_" if harf != " " else " " for harf in kelime]
            kelime_label.config(text=" ".join(tireler))
            kategori_label.config(text=f"Kategori: {kategori}")
            alfabe_butonlarini_yeniden_aktif_et()
    else:
        yanlis_sayisi += 1
        cizim_guncelle(yanlis_sayisi)
        if yanlis_sayisi >= 6:
            messagebox.showerror("Kaybettiniz!", f"Kelime: {kelime}\nFinal skorunuz: {skor}")
            oyun_penceresi.destroy()
            return

        
        skor_label.config(text=f"Skor: {skor}")

    # Harfi devre dışı bırak ve kırmızıya boya
    alfabe_butonlari[harf].config(state="disabled", bg="red", disabledforeground="white")

# Oyun ekranı
def oyun_baslat(oyuncu_adi):
    global kelime, kategori, tireler, skor, yanlis_sayisi, sure, oyun_penceresi
    global canvas, skor_label, kelime_label, kategori_label, sure_label, alfabe_butonlari

    skor = 0
    yanlis_sayisi = 0
    sure = 180

    kelime, kategori = kelime_ve_kategori_getir()
    if not kelime:
        messagebox.showerror("Hata", "Kelime alınamadı!")
        return

    tireler = ["_" if harf != " " else " " for harf in kelime]

    oyun_penceresi = tk.Toplevel()
    oyun_penceresi.title("Adam Asmaca")
    oyun_penceresi.geometry("1200x1000")


    # Arka plan resmi
    try:
        bg_image = Image.open("tahta.png")
        bg_photo = ImageTk.PhotoImage(bg_image.resize((1200, 850)))
        bg_label = tk.Label(oyun_penceresi, image=bg_photo)
        bg_label.place(relwidth=1, relheight=1)
        bg_label.image = bg_photo
    except Exception as e:
        print(f"Arka plan resmi yüklenemedi: {e}")

    tk.Label(oyun_penceresi, text=f"Hoşgeldiniz, {oyuncu_adi}!", font=("Comic Sans MS", 18, "bold"), fg="white", bg="dark green" ).place(relx=0.5,rely=0.1,anchor="center")

    skor_label = tk.Label(oyun_penceresi, text=f"Skor: {skor}", font=("Comic Sans MS", 16, "bold"), fg="white", bg="dark green")
    skor_label.place(relx=0.84 ,rely=0.08)

    sure_label = tk.Label(oyun_penceresi, text=f"Süre: {sure} saniye", font=("Comic Sans MS", 16, "bold"), fg="white", bg="dark green")
    sure_label.place(relx=0.80,rely=0.12)

     # Müzik amblemi şeklinde buton (Simge kullanarak)
    muzik_icon = PhotoImage(file="muzik_ikonu.png")  # Burada müzik simgesi olan bir PNG dosyasını yükleyin
    
    # Simgeyi boyutlandırma (örneğin 40x40)
    muzik_icon = muzik_icon.subsample(4, 4)  # 4 kat küçültme (x ve y ekseninde)

    # Müzik butonunu oluşturma, arka planı dark green
    muzik_buton = tk.Button(oyun_penceresi, image=muzik_icon, command=muzik_durdur, relief="flat", bg="dark green")
    muzik_buton.image = muzik_icon  # Butonun simgesini kaydediyoruz
    muzik_buton.place(relx=0.90,rely=0.85)  # Sürenin altına yerleştiriliyor

   # İlk müziği başlat
    muzik_baslat("arka_plan_muzik.mp3")  # Müzik dosyanızı belirtin
    global muzik_durum
    muzik_durum = True  # Başlangıçta müzik çalıyor
 
    kelime_label = tk.Label(oyun_penceresi, text=" ".join(tireler), font=("Comic Sans MS", 16, "bold"), fg="white", bg="dark green")
    kelime_label.place(relx=0.07,rely=0.5,anchor="w")
   
    def kategori_bulut_ile_yerleştir():
      kategori_label, kategori  # Burada kategori_label'ı global olarak kullanacağız
    
    # Bulut şeklinde çizim yapmak için bir canvas kullanıyoruz
    canvas_bulut = tk.Canvas(oyun_penceresi, width=350, height=160, bg="#A4D3EE", bd=0, highlightthickness=0)
    canvas_bulut.place(relx=0.05, rely=0.3, anchor="w")

    # Bulut şekli çizeceğiz
    canvas_bulut.create_oval(20, 20, 120,100, fill="#BFEFFF", outline="#BFEFFF")  # Sol üst
    canvas_bulut.create_oval(80, 20, 200, 110, fill="#BFEFFF", outline="#BFEFFF")  # Orta
    canvas_bulut.create_oval(170, 10, 290,100, fill="#BFEFFF", outline="#BFEFFF")  # Sağ üst
    canvas_bulut.create_oval(220, 30, 350, 120, fill="#BFEFFF", outline="#BFEFFF")  # Sağ alt

    # Kategori metnini canvas dışına yerleştiriyoruz
    kategori_label = tk.Label(oyun_penceresi, text=f"Kategori: {kategori}", font=("Comic Sans MS", 16, "bold"), fg="black", bg="#BFEFFF")
    kategori_label.place(relx=0.14, rely=0.28, anchor="w")  # Bulutun biraz sağında, orta kısmında yerleştiriyoruz
# Bu fonksiyonu oyun başladığında çağırarak kategori etiketini bulut içinde yerleştirebilirsiniz
    kategori_bulut_ile_yerleştir()

    canvas = tk.Canvas(oyun_penceresi, width=300, height=300, bg="dark green")
    canvas.place(relx=0.5,rely=0.4,anchor="center")
    canvas.create_line(50, 250, 150, 250, width=2)
    canvas.create_line(100, 50, 100, 250, width=2)
    canvas.create_line(100, 50, 200, 50, width=2)
    canvas.create_line(200, 50, 200, 100, width=2)

    alfabe_frame = tk.Frame(oyun_penceresi, bg="dark green")
    alfabe_frame.place(relx=0.5,rely=0.7,anchor="center")

    alfabe = "abcçdefgğhıijklmnoöpqrsştuüvwxyz"
    alfabe_butonlari = {}

    for i, harf in enumerate(alfabe):
        buton = tk.Button(
            alfabe_frame, text=harf.upper(), font=("Helvetica", 14, "bold"), 
            width=3, height=1, command=lambda h=harf: tahmin_kontrol(h)
        )
        buton.grid(row=i // 9, column=i % 9, padx=2, pady=2)
        alfabe_butonlari[harf] = buton

    sure_guncelle()

# Yazı tiplerini belirlemek için bir sabit
FONT_BOLD = ("Helvetica", 16, "bold")
FONT_TITLE = ("Helvetica", 24, "bold")
FONT_LABEL = ("Helvetica", 18, "bold")
FONT_BUTTON = ("Helvetica", 14, "bold")

def oyun_bitti(final_skor):
    """Oyun bitince yeniden başlatma veya çıkış yapma seçeneği sunar."""
    oyun_bitti_penceresi = tk.Toplevel()
    oyun_bitti_penceresi.title("Oyun Bitti")
    oyun_bitti_penceresi.geometry("400x200")
    oyun_bitti_penceresi.configure(bg="lightblue")

    # Mesaj
    tk.Label(
        oyun_bitti_penceresi,
        text=f"Oyun Bitti! Final Skorunuz: {final_skor}",
        font=("Helvetica", 16, "bold"),
        bg="lightblue",
    ).pack(pady=20)

    # Yeniden Oyna Butonu
    tk.Button(
        oyun_bitti_penceresi,
        text="Yeniden Oyna",
        font=("Helvetica", 14),
        bg="green",
        fg="white",
        command=lambda: [oyun_bitti_penceresi.destroy(), oyun_baslat("Misafir")],
    ).pack(pady=10)

    # Çıkış Butonu
    tk.Button(
        oyun_bitti_penceresi,
        text="Çıkış",
        font=("Helvetica", 14),
        bg="red",
        fg="white",
        command=lambda: oyun_bitti_penceresi.destroy(),
    ).pack(pady=10)





# Adam çizen fonksiyon
def cizim_guncelle(yanlis):
    if yanlis == 1:
        canvas.create_oval(175, 100, 225, 150, width=2)
    elif yanlis == 2:
        canvas.create_line(200, 150, 200, 200, width=2)
    elif yanlis == 3:
        canvas.create_line(200, 160, 170, 190, width=2)
    elif yanlis == 4:
        canvas.create_line(200, 160, 230, 190, width=2)
    elif yanlis == 5:
        canvas.create_line(200, 200, 170, 250, width=2)
    elif yanlis == 6:
        canvas.create_line(200, 200, 230, 250, width=2)
 

# Süreyi güncelleyen fonksiyon
def sure_guncelle():
    global sure, sure_label
    if sure > 0:
        sure -= 1
        sure_label.config(text=f"Süre: {sure} saniye")
        oyun_penceresi.after(1000, sure_guncelle)
    else:
        messagebox.showinfo("Zaman Bitti", "Süreniz doldu!")
        oyun_penceresi.destroy()


# Giriş ekranı
def giris_ekrani():
    global kullanici_entry, sifre_entry, oyuncu_adi_giris_penceresi

    oyuncu_adi_giris_penceresi = tk.Tk()
    oyuncu_adi_giris_penceresi.title("Adam Asmaca - Giriş")
    oyuncu_adi_giris_penceresi.geometry("1150x750")

    # Arka plan resmi ekleniyor
    try:
        background_image = Image.open("background.png")  
        background_photo = ImageTk.PhotoImage(background_image.resize((1150, 750)))
        background_label = tk.Label(oyuncu_adi_giris_penceresi, image=background_photo)
        background_label.place(relwidth=1, relheight=1)
        background_label.image = background_photo
    except Exception as e:
        print(f"Arka plan resmi yüklenemedi: {e}")  

    # Başlık ve butonlar
    tk.Label(
        oyuncu_adi_giris_penceresi, 
        text="Adam Asmaca Oyununa Hoşgeldiniz!", 
        font=("Times 20", 35 , "italic",), bg="#820600",fg="black"
    ).pack(pady=20)

    tk.Button(
        oyuncu_adi_giris_penceresi, text="Kullanıcı Girişi", font=FONT_BUTTON, 
        bg="#684c38", fg="black", command=oyuncu_adi_girisi
    ).place(relx=0.5,rely=0.5,anchor="center")

    tk.Button(
        oyuncu_adi_giris_penceresi, text="Misafir Girişi", font=FONT_BUTTON , 
        bg="#684c38", fg="black", command=lambda: oyun_baslat("Misafir")
    ).place(relx=0.5,rely=0.4,anchor="center")

    tk.Button(
        oyuncu_adi_giris_penceresi, text="Çıkış", font=FONT_BUTTON, 
        bg="#820600", fg="black", command=oyuncu_adi_giris_penceresi.destroy
    ).place(relx=0.05,rely=0.9,anchor="w")

    oyuncu_adi_giris_penceresi.mainloop()


def oyuncu_adi_girisi():
    global oyuncu_adi_giris_penceresi, kullanici_entry, sifre_entry

    # Yeni pencere oluştur
    oyuncu_adi_giris_penceresi = tk.Toplevel()
    oyuncu_adi_giris_penceresi.title("Oyuncu Adı Girişi")
    oyuncu_adi_giris_penceresi.geometry("600x400")  # Pencere boyutu

    # Arka plan resmi ekle
    try:
        bg_image = Image.open("tahta.png")  # Arka plan resim dosyanız
        bg_photo = ImageTk.PhotoImage(bg_image.resize((600, 400)))  # Resmi pencere boyutuna göre ayarla
        bg_label = tk.Label(oyuncu_adi_giris_penceresi, image=bg_photo)
        bg_label.place(relwidth=1, relheight=1)  # Resmi tam ekran olarak yerleştir
        bg_label.image = bg_photo  # Referansı saklayın
    except Exception as e:
        print(f"Arka plan resmi yüklenemedi: {e}")

    # Oyuncu adı ve şifre giriş alanları
    tk.Label(oyuncu_adi_giris_penceresi, text="Oyuncu Adı:", font=("Helvetica", 14), bg="lightblue").place(relx=0.3, rely=0.3, anchor="e")
    kullanici_entry = tk.Entry(oyuncu_adi_giris_penceresi, font=("Helvetica", 12), width=25)
    kullanici_entry.place(relx=0.5, rely=0.3, anchor="center")

    tk.Label(oyuncu_adi_giris_penceresi, text="Şifre:", font=("Helvetica", 14), bg="lightblue").place(relx=0.3, rely=0.4, anchor="e")
    sifre_entry = tk.Entry(oyuncu_adi_giris_penceresi, font=("Helvetica", 12), width=25, show="*")
    sifre_entry.place(relx=0.5, rely=0.4, anchor="center")

    # Giriş ve İptal butonları
    tk.Button(
        oyuncu_adi_giris_penceresi, text="Giriş Yap", font=("Helvetica", 12), bg="lightgreen", 
        command=oyuncu_adi_ve_sifre_dogrula
    ).place(relx=0.5, rely=0.6, anchor="center")

    tk.Button(
        oyuncu_adi_giris_penceresi, text="İptal", font=("Helvetica", 12), bg="red", fg="white", 
        command=oyuncu_adi_giris_penceresi.destroy
    ).place(relx=0.5, rely=0.7, anchor="center")

    oyuncu_adi_giris_penceresi.mainloop()

# Ana program başlatma
if __name__ == "__main__":
    giris_ekrani()