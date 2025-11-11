
-- Veritabaný oluþturuluyor
IF NOT EXISTS (SELECT * FROM sys.databases WHERE name = 'adam_asmaca')
BEGIN
    CREATE DATABASE adam_asmaca;
END;
GO
USE adam_asmaca;

-- Kategoriler tablosu oluþturuluyor
IF NOT EXISTS (SELECT * FROM sysobjects WHERE name = 'kategoriler' AND xtype = 'U')
BEGIN
    CREATE TABLE kategoriler (
        id INT IDENTITY(1,1) PRIMARY KEY,
        kategori_ad NVARCHAR(255) NOT NULL
    );
END;

-- Kelimeler tablosu
IF NOT EXISTS (SELECT * FROM sysobjects WHERE name = 'kelimeler' AND xtype = 'U')
BEGIN
    CREATE TABLE kelimeler (
        id INT IDENTITY(1,1) PRIMARY KEY,
        kelime NVARCHAR(255) NOT NULL,
        kategori_id INT NOT NULL,  -- Kategori ID'si ekleniyor
        CONSTRAINT FK_kategori FOREIGN KEY (kategori_id) REFERENCES kategoriler(id)
    );
END;

-- Kullanýcýlar tablosu
IF NOT EXISTS (SELECT * FROM sysobjects WHERE name = 'kullanicilar' AND xtype = 'U')
BEGIN
    CREATE TABLE kullanicilar (
        id INT IDENTITY(1,1) PRIMARY KEY,
        isim NVARCHAR(255) NOT NULL,
        sifre NVARCHAR(255),  -- Kullanýcý þifresi
        tarih DATETIME DEFAULT GETDATE()  -- Kayýt tarihi
    );
END;

-- Oyuncular tablosu
IF NOT EXISTS (SELECT * FROM sysobjects WHERE name = 'oyuncular' AND xtype = 'U')
BEGIN
    CREATE TABLE oyuncular (
        id INT IDENTITY(1,1) PRIMARY KEY,
        isim NVARCHAR(255) NOT NULL,
        skor INT DEFAULT 0,
        tarih DATETIME DEFAULT GETDATE(),
        kullanici_id INT NULL,  -- Kullanýcý id (misafir kullanýcýlar için NULL olabilir)
        CONSTRAINT FK_kullanici FOREIGN KEY (kullanici_id) REFERENCES kullanicilar(id)
    );
END;

-- Oyunlar tablosu
IF NOT EXISTS (SELECT * FROM sysobjects WHERE name = 'oyunlar' AND xtype = 'U')
BEGIN
    CREATE TABLE oyunlar (
        id INT IDENTITY(1,1) PRIMARY KEY,
        oyuncu_id INT NOT NULL,
        kelime_id INT NOT NULL,
        sure INT,  -- Oyunun süresi (saniye cinsinden)
        tahmin_hakki INT,  -- Oyuncunun tahmin hakký
        durum NVARCHAR(20),  -- Oyun durumu (aktif, bitti)
        CONSTRAINT FK_oyuncu FOREIGN KEY (oyuncu_id) REFERENCES oyuncular(id),
        CONSTRAINT FK_kelime FOREIGN KEY (kelime_id) REFERENCES kelimeler(id)
    );
END;

-- Tahminler tablosu
IF NOT EXISTS (SELECT * FROM sysobjects WHERE name = 'tahminler' AND xtype = 'U')
BEGIN
    CREATE TABLE tahminler (
        id INT IDENTITY(1,1) PRIMARY KEY,
        oyun_id INT NOT NULL,
        tahmin NVARCHAR(255),
        dogru_mu BIT,  -- Tahmin doðru mu yanlýþ mý
        CONSTRAINT FK_oyun FOREIGN KEY (oyun_id) REFERENCES oyunlar(id)
    );
END;

-- Kategoriler tablosuna örnek veriler ekleniyor
IF NOT EXISTS (SELECT * FROM kategoriler)
BEGIN
    INSERT INTO kategoriler (kategori_ad) VALUES
    ('Müzik'),
    ('Politika'),
    ('Teknoloji'),
    ('Doða'),
    ('Meyve'),
    ('Ev Aletleri'),
    ('Kýyafet'),
    ('Hayvan');
END;

-- Kelimeler tablosuna örnek veriler ekleniyor
IF NOT EXISTS (SELECT * FROM kelimeler)
BEGIN
    INSERT INTO kelimeler (kelime, kategori_id) VALUES
    ('Hadise', 1), -- Müzik
    ('Binali Yýldýrým', 2), -- Politika
    ('Python', 3), -- Teknoloji
    ('Ergan Daðý', 4), -- Doða
    ('Ejder Meyvesi', 5), -- Meyve
    ('Bulaþýk Makinesi', 6), -- Ev Aletleri
    ('Ceket', 7), -- Kýyafet
    ('Koala', 8),  -- Hayvan
	('Murat Boz', 1) ; --Müzik 
END;

-- Kullanýcýlar ekleniyor
IF NOT EXISTS (SELECT * FROM kullanicilar)
BEGIN
    INSERT INTO kullanicilar (isim, sifre) VALUES
    ('Rukiye',  '01082021'),
    ('Ayþenur',  '19992004'),
    ('Dorsa', 'drs123');
END;

-- Oyuncular tablosuna kayýtlý ve misafir oyuncular ekleniyor
IF NOT EXISTS (SELECT * FROM oyuncular)
BEGIN
    INSERT INTO oyuncular (isim, kullanici_id) VALUES
    ('Rukiye', 1), -- Kayýtlý kullanýcý
    ('Ayþenur', 2), -- Kayýtlý kullanýcý
    ('Dorsa', 3); -- Kayýtlý kullanýcý
    INSERT INTO oyuncular (isim) VALUES
    ('Misafir 1'),
    ('Misafir 2');
END;