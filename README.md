# KON414 – Principles of Robotics  
## SLAM Mapping Homework (ROS 2)

Bu repository, **İstanbul Teknik Üniversitesi (İTÜ) KON414 – Principles of Robotics** dersi kapsamında verilen SLAM (Simultaneous Localization and Mapping) ödevi için hazırlanmıştır.

Çalışma kapsamında **ROS 2** ve **Gazebo** simülasyon ortamı kullanılarak **Hunter2** mobil robotu üzerinde **3 farklı SLAM mapping yaklaşımı** uygulanmıştır.

---

## 📌 Proje Amacı

Bu projenin amacı, farklı sensör konfigürasyonlarının SLAM performansına etkisini incelemek ve karşılaştırmaktır. Bu doğrultuda;

- RGB-D tabanlı SLAM
- LiDAR tabanlı SLAM
- RGB-D + LiDAR füzyonu kullanan SLAM

yöntemleri uygulanmış ve haritalama sonuçları gözlemlenmiştir.

---

## 🧠 Uygulanan SLAM Yöntemleri

### 1️⃣ RGB-D SLAM
- **Sensör:** Intel RealSense D435 Depth Camera  
- **Yöntem:** Görüntü + derinlik bilgisi kullanılarak haritalama  
- **Algoritma:** RTAB-Map

### 2️⃣ LiDAR SLAM
- **Sensör:** Helios32 LiDAR  
- **Yöntem:** 3D nokta bulutu üzerinden haritalama  
- **Algoritma:** KISS-ICP

### 3️⃣ LiDAR + RGB-D SLAM
- **Sensörler:**  
  - Helios32 LiDAR  
  - Intel RealSense D435  
- **Yöntem:** LiDAR ve kamera verilerinin birlikte kullanılması  
- **Amaç:** Daha doğru ve kararlı bir harita elde etmek


---

## 🤖 Robot ve Simülasyon Ortamı
<img width="897" height="808" alt="world" src="https://github.com/user-attachments/assets/dac3d4e9-f28c-4e06-a54e-9901f7571c85" />

<img width="1060" height="671" alt="image" src="https://github.com/user-attachments/assets/9a97ed08-b6d9-4d95-88a1-701e6ebb0bd3" />
### 🔹 Robot
- **Model:** Hunter2 Mobile Robot
- **Sensörler:**
  - Helios32 LiDAR
  - Intel RealSense D435 Depth Camera

### 🔹 Simülasyon
- **Simulator:** Gazebo (ROS 2 uyumlu)
- **Environment:**  
  - `cpr_gazebo` paketi kullanılarak oluşturulmuş **agricultural map environment**
- Sensörler robot üzerine Gazebo plugin’leri ile entegre edilmiştir.

---

## 🚀 Launch Dosyaları

Projede kullanılan SLAM senaryoları aşağıdaki ROS 2 launch dosyaları ile çalıştırılmaktadır:

```bash
ros2 launch hunter2_gazebo lidar_slam.launch.py
LiDAR tabanlı SLAM çalıştırır.

ros2 launch hunter2_gazebo lidar_kiss.launch.py


KISS-ICP algoritması kullanılarak LiDAR SLAM.

ros2 launch hunter2_gazebo rgbd_camera_rtabmap.launch.py


RGB-D kamera ile RTAB-Map SLAM.

ros2 launch hunter2_gazebo rgbd_lidar_slam.launch.py


RGB-D + LiDAR sensör füzyonu ile SLAM.
