# 🎬 Project ASCII (English)

A fun project that converts videos into **Real-time Colored ASCII Art (True Color)**. It supports two modes: a **Terminal (CLI)** mode with ultra-smooth, flicker-free rendering, and a **Web Player (HTML)** mode that runs directly in your browser without a server.

## Install dependencies pip install opencv-python

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?style=flat-square&logo=python)
![OpenCV](https://img.shields.io/badge/OpenCV-4.x-green?style=flat-square&logo=opencv)
![License](https://img.shields.io/badge/License-MIT-yellow?style=flat-square)

---

## ✨ Features

- **🎨 Full Color Half-Block (Terminal):** Uses the `▀` character combined with *Foreground* and *Background* colors. This means 1 terminal character can display **2 original colors** simultaneously.
- **⚡ Smooth Rendering (Anti-Flicker):** Uses *Alternate Screen Buffer* and *Single Write* per frame, resulting in incredibly smooth animations with zero flickering.
- **📐 Aspect Ratio Control:** Comes with a ratio adjuster (`--ratio`) and a `--fit` mode to keep videos proportional, whether they are landscape or portrait (TikTok/Reels).
- **🌐 Web Player (HTML):** Just 1 HTML file to play ASCII videos directly in your browser.
- **🎞️ Dynamic FPS:** Adjust the frame rate to your liking (default: 30 FPS).

---

## 🛠️ System Requirements

- **Python 3.8+** (For Terminal mode)
- **Modern Browser** (Chrome, Edge, Firefox, Safari) for Web mode
- **Terminal with True Color (24-bit) support**:
  - ✅ Windows Terminal (Recommended)
  - ✅ VS Code Terminal
  - ✅ macOS Terminal / iTerm2
  - ✅ Linux (GNOME, Konsole, Alacritty, etc.)
  - ❌ Legacy CMD.exe (Colors might look broken)

---

## 🚀 Installation & Usage

### Option 1: Web Player (Easiest, No Installation)
1. Open `index.html` directly in your browser (double-click it).
2. **Drag & Drop** your video into the provided area.
3. The video will instantly play as ASCII Art!

### Option 2: Terminal CLI (Best Quality)
1. **Clone this repository:**
   ```bash
   git clone https://github.com/USERNAME/Project-ASCII.git
   cd Project-ASCII

## ❓ Troubleshooting 

1. Colors look weird / black & white in dark areas?
Make sure you are using Windows Terminal (not legacy CMD). If colors still look off, ensure your source video has sufficient contrast.

2. Video looks squashed / stretched?
This happens because the terminal font ratio differs from the video ratio. Use --ratio 0.45 (if it's too tall) or --ratio 0.65 (if it's too short). Adjust the number until the shape is proportional.

3. Video is cut off at the bottom?
If the video is vertical (portrait), use the --fit flag.

## 📜 License
This project is licensed under the MIT License. Feel free to use, modify, and share it.


# 🎬 Project ASCII (Indonesia)

Sebuah proyek yang mengubah video menjadi **ASCII Art berwarna (True Color)** secara *real-time*. Proyek ini mendukung dua mode: **Terminal (CLI)** yang super mulus tanpa *flicker*, dan **Web Player (HTML)** yang bisa dibuka langsung di browser tanpa server.

## Install dependencies pip install opencv-python

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?style=flat-square&logo=python)
![OpenCV](https://img.shields.io/badge/OpenCV-4.x-green?style=flat-square&logo=opencv)
![License](https://img.shields.io/badge/License-MIT-yellow?style=flat-square)

---

## ✨ Fitur Utama

- **🎨 Full Color Half-Block (Terminal):** Menggunakan karakter `▀` dengan kombinasi warna *Foreground* dan *Background*. Hasilnya, 1 karakter terminal bisa menampilkan **2 warna asli** secara bersamaan.
- **⚡ Smooth Rendering (Anti-Flicker):** Menggunakan *Alternate Screen Buffer* dan *Single Write* per frame, sehingga animasi berjalan sangat mulus tanpa kedip.
- **📐 Aspect Ratio Control:** Dilengkapi pengatur rasio (`--ratio`) dan mode `--fit` agar video tetap proporsional, baik untuk video landscape maupun portrait (TikTok/Reels).
- **🌐 Web Player (HTML):** Hanya dengan 1 file HTML, Anda bisa memutar video ASCII langsung di browser.
- **🎞️ Dynamic FPS:** Mengatur kecepatan frame sesuai keinginan (default: 30 FPS).

---

## 🛠️ Persyaratan Sistem

- **Python 3.8+** (Untuk versi Terminal)
- **Browser Modern** (Chrome, Edge, Firefox, Safari) untuk versi Web
- **Terminal dengan dukungan True Color (24-bit)**:
  - ✅ Windows Terminal (Disarankan)
  - ✅ VS Code Terminal
  - ✅ macOS Terminal / iTerm2
  - ✅ Linux (GNOME, Konsole, Alacritty, dll)
  - ❌ CMD.exe lama (Warna mungkin berantakan)

---

## 🚀 Instalasi & Cara Penggunaan

### Opsi 1: Web Player (Paling Gampang, Tanpa Install)
1. Buka file `index.html` langsung di browser Anda (klik dua kali).
2. **Drag & Drop** video Anda ke area yang disediakan.
3. Video akan langsung diputar sebagai ASCII Art! 

### Opsi 2: Terminal CLI (Kualitas Terbaik)
1. **Clone repository ini:**
   ```bash
   git clone https://github.com/USERNAME/Project-ASCII.git
   cd Project-ASCII

## ❓ Troubleshooting
1. Warna terlihat aneh / hitam putih di bagian gelap?
Pastikan Anda menggunakan Windows Terminal (bukan CMD biasa). Jika warna masih terasa aneh, pastikan video sumber memiliki kontras yang cukup.

2. Bentuk video gepeng / memanjang?
Ini terjadi karena rasio font terminal berbeda dengan rasio video. Gunakan parameter --ratio 0.45 (jika terlalu tinggi) atau --ratio 0.65 (jika terlalu pendek). Silakan sesuaikan angkanya sampai bentuknya proporsional.

3. Video terpotong di bagian bawah?
Jika video berbentuk vertikal (portrait), gunakan flag --fit.

## 📜 Lisensi
Proyek ini dilisensikan di bawah MIT License. Silakan digunakan, dimodifikasi, dan dibagikan dengan bebas.