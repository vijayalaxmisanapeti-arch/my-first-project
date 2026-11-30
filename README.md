# SILENT SIGNAL

> **"Give Your Hands a Voice."**  
> *An AI-Powered Personalized Hand Gesture Recognition and Speech System*

---

## 1. Executive Summary & Vision

**Silent Signal** is a privacy-first, full-stack assistive communication platform designed to empower individuals with speech impairments or non-verbal communication needs. Rather than imposing rigid, predefined sign-language lexicons, Silent Signal enables users to define, teach, and adapt **their own personalized hand gestures** to trigger spoken sentences.

The application pairs real-time on-device computer vision (21 MediaPipe hand landmarks) with mathematical feature vector extraction, cosine similarity prototype matching, offline speech synthesis, an interactive 3D hand visualizer, and a realistic AI speaking avatar with animated mouth visemes and audio waveforms.

---

## 2. Key Features

- **Personalized Gesture Learning**: Register any natural hand motion or shape in seconds. The system captures 10–20 sample frames, calculates coordinate translations, scale normalization, and bone directional vectors, and produces a 147-dimensional prototype vector stored in local SQLite.
- **Real-Time Webcam CV**: 60 FPS browser-based hand landmark tracking with single-hand constraint enforcement (`Please show one hand`) and lighting level assessment.
- **Multimodal AI Output**:
  - Offline text-to-speech powered by `pyttsx3` / system speech engines.
  - Realistic humanoid speaking avatar with natural eyelid blinking, subtle breathing, head sways, and lip-synced mouth visemes.
  - Real-time animated audio frequency sound wave visualizer.
- **Caregiver Feedback Loop**: Caregiver dashboard with accuracy tracking, feedback submission (`CORRECT`, `INCORRECT`, `NEEDS IMPROVEMENT`), clinical notes, and gesture trend analytics to guide continuous retraining.
- **Local Activity Audit**: Real-time chronological logging of recognition events, confidence scores, timestamps, and status with instant audio replay.
- **100% Offline & Private**: Zero video streaming to cloud servers. Zero third-party AI APIs. Raw pixels stay inside the local browser; only anonymized normalized coordinate arrays are evaluated on `localhost (127.0.0.1)`.

---

## 3. System Architecture & Data Flow

```
                      ┌────────────────────────────────┐
                      │    USER PERFORMS HAND GESTURE  │
                      └───────────────┬────────────────┘
                                      │
                                      ▼
                      ┌────────────────────────────────┐
                      │    WEBCAM (HTML5 MediaStream)  │
                      └───────────────┬────────────────┘
                                      │
                                      ▼
                      ┌────────────────────────────────┐
                      │  MediaPipe Hands (Browser Wasm)│
                      └───────────────┬────────────────┘
                                      │
                                      ▼
                      ┌────────────────────────────────┐
                      │     21 3D HAND LANDMARKS       │
                      └───────┬────────────────┬───────┘
                              │                │
            (Wrist Translation & Scale Norm)   │ (Canvas Overlay)
                              ▼                ▼
     ┌────────────────────────────────┐ ┌─────────────────────────────┐
     │ 147-D Robust Feature Vector    │ │ Glowing Skeletal Bones HUD  │
     │  - 63D Normalized Coordinates  │ └─────────────────────────────┘
     │  - 69D Bone Unit Vectors       │
     │  - 15D Inter-Fingertip Ratios  │
     └────────────────┬───────────────┘
                      │
                      ▼
     ┌────────────────────────────────┐
     │ Local FastAPI Backend Engine   │
     │ POST /api/recognize            │
     └────────────────┬───────────────┘
                      │
                      ▼
     ┌────────────────────────────────┐
     │ Cosine & Euclidean Prototype   │
     │ Matching vs Saved Gestures     │
     └────────────────┬───────────────┘
                      │
     ┌────────────────┴────────────────────────┐
     │                                         │
     ▼                                         ▼
[Confidence >= 85%]                  [Confidence 60-84%]
  RECOGNIZED                            UNCERTAIN
     │                                         │
     ├─────────────────┬─────────────────┐     │
     ▼                 ▼                 ▼     ▼
[UI Message]    [Offline TTS]    [AI Avatar Speaks]
                (pyttsx3/System)  - Viseme mouth sync
                                  - Pulsing waveform
                                       │
                                       ▼
                       ┌───────────────────────────────┐
                       │  Local SQLite Activity Log    │
                       └───────────────┬───────────────┘
                                       │
                                       ▼
                       ┌───────────────────────────────┐
                       │  Caregiver Feedback Dashboard │
                       │  - Review & Verify Events     │
                       │  - Correct / Needs Retraining │
                       └───────────────────────────────┘
```

---

## 4. Viva / College Major Project Presentation Defense Points

| Component | Technical Implementation | Viva Explanation |
| :--- | :--- | :--- |
| **Input** | Webcam (`getUserMedia`) | Uncompressed RGB frames captured at 60 FPS in browser. |
| **Detection** | Google MediaPipe Hands | 2.5D/3D landmark localization predicting 21 anatomical joints without cloud inference. |
| **Normalization** | Translation & Scale Invariance | Wrist joint (0) translated to origin `(0,0,0)`. Distances scaled by palm length (0 to 9) to ensure recognition is distance-invariant. |
| **Feature Space** | 147-Dimensional Vector | Combines normalized coordinates (63D), unit vectors for all 23 anatomical bone segments (69D), and fingertip-to-fingertip distance ratios (15D). |
| **Classification** | Nearest Prototype with Cosine Metric | Computes dot product between candidate unit vector and saved prototype mean: $\text{similarity} = \vec{v}_{\text{cand}} \cdot \vec{v}_{\text{proto}}$. |
| **Confidence** | Calibrated Sigmoidal Metric | Maps cosine score into a human-interpretable 0–100% confidence scale with configurable thresholds (default 85%). |
| **Speech** | Offline `pyttsx3` / System Voice | Offline TTS generating system speech and base64 audio streams with Web Audio API frequency analysis. |
| **AI Avatar** | Procedural WebGL / Canvas | Humanoid head mesh with procedural eyelid blinking, sinusoidal breathing, and mouth visemes opening dynamically to speech audio frequencies. |
| **Storage** | SQLite (`silent_signal.db`) | Relational persistence for gestures, training samples, activity logs, and caregiver clinical notes. |
| **Privacy** | Zero Cloud Egress | 100% on-device. No images leave the user's laptop. |

---

## 5. Technology Stack

### Frontend
- **Framework**: React 18 with Vite
- **Styling**: Tailwind CSS (custom dark midnight cyberpunk palette)
- **Motion & Animations**: Framer Motion
- **3D Graphics**: Three.js & React Three Fiber (`@react-three/fiber`)
- **Icons**: Lucide React
- **Celebration Effects**: Canvas Confetti

### Backend
- **Framework**: Python 3.11+ FastAPI & Uvicorn
- **Database**: SQLite with SQLAlchemy ORM
- **Validation**: Pydantic v2
- **Vector Mathematics**: NumPy
- **Text-to-Speech**: `pyttsx3` + Native macOS / Linux speech engines

---

## 6. Directory Structure

```
silent-signal/
├── README.md                          # Project documentation
├── backend/
│   ├── main.py                        # FastAPI application entry & router registration
│   ├── database.py                    # SQLite connection & session factory
│   ├── models.py                      # SQLAlchemy ORM models (Gesture, Sample, Activity, Feedback)
│   ├── schemas.py                     # Pydantic request & response schemas
│   ├── seed_data.py                   # Default canonical gesture prototypes (HELP, WATER, YES, THANK YOU)
│   ├── requirements.txt               # Backend Python dependencies
│   ├── data/                          # SQLite persistent database storage
│   ├── routes/
│   │   ├── gestures.py                # CRUD endpoints & sample registration
│   │   ├── recognition.py             # Live landmark evaluation & inference
│   │   ├── activity.py                # Activity audit trail queries & deletion
│   │   ├── caregiver.py               # Feedback assessment & accuracy analytics
│   │   ├── speech.py                  # Offline text-to-speech synthesis
│   │   └── system.py                  # Live diagnostics & settings
│   ├── services/
│   │   ├── embedding.py               # 21-landmark normalization & 147D feature math
│   │   ├── recognition.py             # Prototype similarity & confidence thresholding
│   │   └── speech.py                  # pyttsx3 / native audio synthesis
│   └── tests/
│       └── test_api.py                # Automated backend test suite
└── frontend/
    ├── package.json                   # Dependencies & scripts
    ├── vite.config.js                 # Vite dev server & backend proxy
    ├── tailwind.config.js             # Cyberpunk palette & glow utilities
    ├── index.html                     # HTML root
    └── src/
        ├── main.jsx                   # React DOM root
        ├── App.jsx                    # App shell, tab router & startup intro
        ├── index.css                  # Custom glassmorphism & HUD scrollbars
        ├── services/
        │   └── api.js                 # API service connecting to backend
        ├── hooks/
        │   ├── useWebcam.js           # Camera permissions, FPS, & lighting assessment
        │   ├── useMediaPipe.js        # Landmark canvas overlay & single-hand detection
        │   └── useSpeech.js           # Offline speech playback & audio viseme analyzer
        ├── three/
        │   ├── HandVisualizer.jsx     # Interactive 3D hand skeleton (React Three Fiber)
        │   └── AvatarCanvas.jsx       # Realistic humanoid AI speaking avatar
        ├── components/
        │   ├── CinematicIntro.jsx     # 21-landmark sequential startup sequence
        │   ├── Navbar.jsx             # Floating glass header with live telemetry
        │   └── Footer.jsx             # Architecture flowchart reference
        └── pages/
            ├── Overview.jsx           # Landing page story & 3D hero visualization
            ├── LiveRecognition.jsx    # Signature 3-column live recognition hub
            ├── TeachGesture.jsx       # 3-step gesture enrollment wizard
            ├── GestureLibrary.jsx     # Gesture cards, test, edit, retrain, delete
            ├── ActivityLog.jsx        # History table, search, filters & audio replay
            ├── CaregiverDashboard.jsx # Accuracy stats, verification voting, clinical notes
            ├── PrivacyCenter.jsx      # Zero cloud egress audit & local verification
            └── Settings.jsx           # Thresholds, voice rates, demo mode & data wiping
```

---

## 7. Installation & Setup Guide

### Prerequisites
- **Node.js**: v18 or later
- **Python**: 3.11 or later
- **Webcam**: Any built-in or USB webcam

---

### Step 1: Backend Setup

1. Open a terminal and navigate to the backend directory:
   ```bash
   cd silent-signal/backend
   ```

2. Create and activate a Python virtual environment:
   - **macOS / Linux**:
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```
   - **Windows**:
     ```bash
     python -m venv venv
     venv\Scripts\activate
     ```

3. Install requirements:
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

4. Run the automated test suite to verify everything is working:
   ```bash
   python -m unittest discover -s tests -p "test_*.py"
   ```

5. Start the FastAPI backend server:
   ```bash
   uvicorn main:app --reload --host 127.0.0.1 --port 8000
   ```
   *The backend will automatically create `data/silent_signal.db` and seed canonical gestures (HELP, WATER, YES, THANK YOU).*

---

### Step 2: Frontend Setup

1. In a separate terminal window, navigate to the frontend directory:
   ```bash
   cd silent-signal/frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Start the Vite development server:
   ```bash
   npm run dev
   ```

4. Open your browser and navigate to:
   ```
   http://localhost:5173
   ```

---

## 8. Step-by-Step User Guide

### 1. Cinematic Startup
- When you launch the web app, 21 landmark nodes sequentially illuminate on a futuristic hand skeleton.
- Click **"ENTER SILENT SIGNAL"** to transition to the main system.

### 2. Live Recognition (The Signature Screen)
- Navigate to **"Live Recognition"** in the top navigation.
- Allow camera permissions when prompted by your browser.
- Hold your hand inside the camera frame. Glowing cyan joint dots and skeletal lines appear immediately with the badge `21 LANDMARKS DETECTED`.
- Perform a registered gesture (e.g. an open palm for **HELP**).
- The center hub recognizes the gesture, displays the confidence score (e.g., `94.7%`), and speaks the message: *"I need help."*
- Simultaneously, the **AI Speaking Avatar** on the right enters `● SPEAKING` mode, animates its mouth visemes in synchronization with speech, and pulses the audio waveform.

### 3. Teaching a New Gesture
- Click **"Teach Gesture"** in the navigation.
- **Step 1**: Enter a unique gesture name (e.g., `PEACE` or `HUNGRY`).
- **Step 2**: Enter the spoken sentence (e.g., *"I would like to have lunch."*).
- **Step 3**: Position your hand in front of the camera and click **"Start Capture"**. The countdown ticks down, and 15 sample frames are recorded in ~2 seconds.
- The mathematical prototype is computed and saved to local SQLite. A confetti celebration confirms registration!

### 4. Reviewing via Caregiver Dashboard
- Navigate to **"Caregiver"**.
- View recent recognition events with confidence scores.
- Click any event and submit an assessment: **CORRECT**, **INCORRECT**, or **NEEDS IMPROVEMENT**.
- Add a clinical note and click **"Submit Assessment"**.
- Observe the real-time system accuracy percentage update automatically.

---

## 9. Troubleshooting & FAQ

- **Camera blocked or denied**: Click the lock icon in your browser's address bar next to the URL, set Camera to "Allow", and refresh.
- **"Please show one hand" warning**: Silent Signal enforces single-hand tracking for precision. Ensure only one hand is in the camera frame.
- **Testing without a camera (Demo Mode)**: In the Live Recognition Hub or Settings, toggle Demo Mode or click any of the **Demo Quick-Triggers** (`⚡ HELP`, `⚡ WATER`, `⚡ YES`, `⚡ THANK YOU`) to test recognition, speech audio, and avatar visemes instantly.
- **Offline speech**: Silent Signal uses local offline system synthesis (`pyttsx3` / Web Speech API) and does not require an active internet connection.

---

## 10. License & Credits

Built as a major project demonstration for assistive AI, computer vision, and accessible human-computer interaction.  
Designed with Apple Vision Pro aesthetics, zero cloud egress, and modular extensibility.
