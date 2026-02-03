# Drowsiness Detection System for Trucking Companies

## 🚛 Project Overview
The Drowsiness Detection System is an integrated driver safety and fleet monitoring solution designed for trucking and transport companies. The system combines a real-time **computer vision–based drowsiness detection module** with a **web-based admin dashboard**.

The detection system uses **OpenCV and Haar Cascade classifiers** to monitor driver eye behavior and detect fatigue, while the web application allows administrators to manage trucks, drivers, and drowsiness (dozing) events.

---

## 🎯 Objectives
- Detect driver drowsiness in real time using computer vision
- Record dozing events for monitoring and analysis
- Provide a centralized web dashboard for fleet management
- Allow admins to manage drivers and trucks
- Enable driver-to-truck assignment
- Improve road safety and reduce fatigue-related accidents

---

## 🛠️ Technologies Used

### Drowsiness Detection Module
- **Python**
- **OpenCV**
- **Haar Cascade Classifiers**
- **NumPy**

### Web Application
- **Python (Flask)** 
- **HTML, CSS, JavaScript**
- **SQLite**

---

## ⚙️ System Architecture
1. The camera captures live video of the driver
2. OpenCV processes frames and detects face and eyes using Haar Cascades
3. Eye closure duration is analyzed to detect drowsiness
4. Dozing events are logged into the system database
5. The web application retrieves and displays data for administrators
6. Admins manage trucks, drivers, and driver–truck assignments

---

## 🔔 Features

### Driver Monitoring
- Real-time face and eye detection
- Drowsiness detection based on eye closure
- Automatic logging of dozing events

## Admin Web Dashboard
- Driver management
- Truck management
- Driver-to-truck mapping
- Dozing event history and tracking
- Centralized fleet overview

---


---

## ▶️ How to Run the Project

### 1. Clone the repository
```bash
git clone https://github.com/your-username/drowsiness-detection-system.git
```
### Install dependancies
```
pip install -r requirements.txt
```

run app.py


📌 Use Cases
```
Trucking and logistics companies

Fleet safety monitoring

Driver performance tracking

Research and academic demonstrations

Proof-of-concept driver assistance systems
```
🚀 Future Improvements
```
Real-time alerts on the web dashboard

GPS-based truck tracking

Mobile app integration

Machine learning–based fatigue detection

Analytics and reporting on driver alertness trends


