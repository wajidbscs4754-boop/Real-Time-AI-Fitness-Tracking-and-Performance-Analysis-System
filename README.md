# Real-Time AI Fitness Tracking and Performance Analysis System

An AI-powered fitness tracking application that uses computer vision and pose estimation to monitor workouts, automatically count squats, and analyze exercise performance in real time.

## Overview

The **Real-Time AI Fitness Tracking and Performance Analysis System** is designed to make workout monitoring smarter and more efficient.

Using YOLO Pose Estimation and OpenCV, the system detects human body landmarks, analyzes knee angles, and automatically counts squats based on body movement.

The application also provides a Streamlit dashboard where users can monitor workout sessions, track performance metrics, and review previous workout records.

## Key Features

- **Real-Time Pose Detection:** Detects human body keypoints using YOLO Pose Estimation.
- **Automatic Squat Counting:** Counts squats by analyzing knee joint angles and body movements.
- **Live Workout Monitoring:** Displays squat count, workout duration, and knee angle.
- **Workout Tracking:** Records completed workout sessions.
- **Performance Analytics:** Tracks total squats, workout duration, and average repetitions per minute.
- **Workout History:** Stores and retrieves previous workout records.
- **Interactive Dashboard:** Provides a centralized interface for monitoring fitness activities.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| YOLO Pose Estimation | Human pose detection |
| OpenCV | Image and video processing |
| Streamlit | Interactive dashboard |
| Streamlit WebRTC | Browser-based live camera |
| NumPy | Numerical calculations |
| Pandas | Data processing |
| SQLAlchemy | Database ORM |
| SQLite | Workout data storage |

## System Architecture

```text
Webcam
   |
   v
OpenCV + WebRTC
   |
   v
YOLO Pose Estimation
   |
   v
Body Keypoint Detection
   |
   v
Knee Angle Calculation
   |
   v
Squat Counting Logic
   |
   v
Workout Metrics
   |
   v
SQLite Database
   |
   v
Streamlit Dashboard
```

## Project Structure

```text
object-detection-project/
│
├── backened/
│   ├── database.py
│   ├── models.py
│   ├── init_db.py
│   │
│   └── dashboard/
│       ├── app.py
│       └── app_backup.py
│
├── src/
│   ├── image_detection.py
│   ├── video_detection.py
│   ├── webcam_detection.py
│   ├── pose_detection.py
│   ├── squat_counter.py
│   ├── webcam_squat_counter.py
│   ├── workout_metrics.py
│   └── workout_storage.py
│
├── images/
├── videos/
├── outputs/
│
├── main.py
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
```

### 2. Navigate to the Project Directory

```bash
cd YOUR-REPOSITORY
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 5. Install Dependencies

If the repository contains a `requirements.txt` file:

```bash
pip install -r requirements.txt
```

### 6. Initialize the Database

```bash
cd backened
python init_db.py
```

### 7. Run the Application

Return to the project root:

```bash
cd ..
```

Start the Streamlit dashboard:

```bash
streamlit run backened/dashboard/app.py
```

## Squat Detection Logic

The system uses YOLO Pose Estimation to identify important human body landmarks.

It calculates the knee angle using three keypoints:

- Hip
- Knee
- Ankle

The squat detection logic uses two movement thresholds:

- **Squat Down:** Knee angle below 100 degrees.
- **Squat Up:** Knee angle above 160 degrees.

A complete down-and-up movement is counted as one squat.

## Database

The application uses SQLite for persistent workout storage and SQLAlchemy as its Object Relational Mapper (ORM).

Workout records include:

- Workout ID
- Start time
- End time
- Total squats
- Workout duration
- Average repetitions per minute

## Future Improvements

- Real-time exercise form correction.
- Support for multiple workout exercises.
- AI-powered workout recommendations.
- Advanced fitness performance analytics.
- User authentication and personalized workout profiles.
- Cloud-based workout history and data synchronization.

## Project Purpose

This project demonstrates the practical application of computer vision, deep learning, pose estimation, and database integration to build an intelligent fitness monitoring system.

**Built with Python, YOLO Pose Estimation, OpenCV, and Streamlit.**
