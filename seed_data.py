import json
import numpy as np
from typing import List, Dict
from models import Gesture, GestureSample
from services.embedding import build_prototype, extract_feature_vector

def generate_hand_landmarks(pose_type: str, noise: float = 0.01) -> List[Dict[str, float]]:
    """
    Generates realistic 21-landmark 3D coordinate frames for canonical gestures:
    - 'open_palm' (HELP / "I need help.")
    - 'fist' (YES / "Yes.")
    - 'w_sign' (WATER / "I want some water.")
    - 'flat_hand' (THANK_YOU / "Thank you.")
    Adding subtle noise simulates multiple real sample captures.
    """
    rng = np.random.default_rng()

    # Base hand proportions:
    # Wrist at (0.5, 0.8, 0.0)
    wrist = np.array([0.5, 0.8, 0.0])
    
    # MCP joints relative to wrist
    mcp_offsets = {
        "thumb": np.array([-0.08, -0.10, 0.0]),
        "index": np.array([-0.05, -0.22, 0.0]),
        "middle": np.array([0.0, -0.24, 0.0]),
        "ring": np.array([0.05, -0.22, 0.0]),
        "pinky": np.array([0.09, -0.19, 0.0])
    }

    landmarks = [wrist.copy()] # 0: Wrist

    # Digit definitions: segment lengths
    # Fingers have 3 segments from MCP to TIP: PIP, DIP, TIP
    finger_configs = {
        "open_palm": {
            "thumb": [np.array([-0.04, -0.05, 0.0]), np.array([-0.04, -0.04, 0.0]), np.array([-0.03, -0.04, 0.0])],
            "index": [np.array([-0.01, -0.08, 0.0]), np.array([-0.01, -0.07, 0.0]), np.array([0.0, -0.06, 0.0])],
            "middle": [np.array([0.0, -0.09, 0.0]), np.array([0.0, -0.07, 0.0]), np.array([0.0, -0.06, 0.0])],
            "ring": [np.array([0.01, -0.08, 0.0]), np.array([0.01, -0.07, 0.0]), np.array([0.0, -0.06, 0.0])],
            "pinky": [np.array([0.02, -0.06, 0.0]), np.array([0.02, -0.05, 0.0]), np.array([0.01, -0.05, 0.0])]
        },
        "fist": {
            # Fingers curled into palm
            "thumb": [np.array([0.02, -0.03, 0.04]), np.array([0.04, -0.01, 0.03]), np.array([0.05, 0.02, 0.01])],
            "index": [np.array([0.0, 0.04, 0.04]), np.array([0.0, 0.05, 0.03]), np.array([0.0, 0.04, 0.01])],
            "middle": [np.array([0.0, 0.04, 0.04]), np.array([0.0, 0.05, 0.03]), np.array([0.0, 0.04, 0.01])],
            "ring": [np.array([0.0, 0.04, 0.04]), np.array([0.0, 0.05, 0.03]), np.array([0.0, 0.04, 0.01])],
            "pinky": [np.array([0.0, 0.04, 0.04]), np.array([0.0, 0.04, 0.03]), np.array([0.0, 0.03, 0.01])]
        },
        "w_sign": {
            # Index, Middle, Ring extended; Thumb and Pinky curled
            "thumb": [np.array([0.03, -0.02, 0.04]), np.array([0.04, -0.01, 0.03]), np.array([0.05, 0.02, 0.01])],
            "index": [np.array([-0.01, -0.08, 0.0]), np.array([-0.01, -0.07, 0.0]), np.array([0.0, -0.06, 0.0])],
            "middle": [np.array([0.0, -0.09, 0.0]), np.array([0.0, -0.07, 0.0]), np.array([0.0, -0.06, 0.0])],
            "ring": [np.array([0.01, -0.08, 0.0]), np.array([0.01, -0.07, 0.0]), np.array([0.0, -0.06, 0.0])],
            "pinky": [np.array([0.0, 0.04, 0.04]), np.array([0.0, 0.04, 0.03]), np.array([0.0, 0.03, 0.01])]
        },
        "flat_hand": {
            # Flat hand slightly rotated
            "thumb": [np.array([-0.03, -0.06, -0.01]), np.array([-0.03, -0.05, -0.01]), np.array([-0.02, -0.04, -0.01])],
            "index": [np.array([-0.01, -0.07, -0.02]), np.array([-0.01, -0.06, -0.02]), np.array([0.0, -0.05, -0.02])],
            "middle": [np.array([0.0, -0.08, -0.02]), np.array([0.0, -0.06, -0.02]), np.array([0.0, -0.05, -0.02])],
            "ring": [np.array([0.01, -0.07, -0.02]), np.array([0.01, -0.06, -0.02]), np.array([0.0, -0.05, -0.02])],
            "pinky": [np.array([0.02, -0.05, -0.02]), np.array([0.02, -0.04, -0.02]), np.array([0.01, -0.04, -0.02])]
        }
    }

    cfg = finger_configs.get(pose_type, finger_configs["open_palm"])

    # Thumb: 1 (CMC), 2 (MCP), 3 (IP), 4 (TIP)
    cmc = wrist + mcp_offsets["thumb"]
    mcp_thumb = cmc + cfg["thumb"][0]
    ip_thumb = mcp_thumb + cfg["thumb"][1]
    tip_thumb = ip_thumb + cfg["thumb"][2]
    landmarks.extend([cmc, mcp_thumb, ip_thumb, tip_thumb])

    # Index: 5 (MCP), 6 (PIP), 7 (DIP), 8 (TIP)
    mcp_idx = wrist + mcp_offsets["index"]
    pip_idx = mcp_idx + cfg["index"][0]
    dip_idx = pip_idx + cfg["index"][1]
    tip_idx = dip_idx + cfg["index"][2]
    landmarks.extend([mcp_idx, pip_idx, dip_idx, tip_idx])

    # Middle: 9 (MCP), 10 (PIP), 11 (DIP), 12 (TIP)
    mcp_mid = wrist + mcp_offsets["middle"]
    pip_mid = mcp_mid + cfg["middle"][0]
    dip_mid = pip_mid + cfg["middle"][1]
    tip_mid = dip_mid + cfg["middle"][2]
    landmarks.extend([mcp_mid, pip_mid, dip_mid, tip_mid])

    # Ring: 13 (MCP), 14 (PIP), 15 (DIP), 16 (TIP)
    mcp_rng = wrist + mcp_offsets["ring"]
    pip_rng = mcp_rng + cfg["ring"][0]
    dip_rng = pip_rng + cfg["ring"][1]
    tip_rng = dip_rng + cfg["ring"][2]
    landmarks.extend([mcp_rng, pip_rng, dip_rng, tip_rng])

    # Pinky: 17 (MCP), 18 (PIP), 19 (DIP), 20 (TIP)
    mcp_pnk = wrist + mcp_offsets["pinky"]
    pip_pnk = mcp_pnk + cfg["pinky"][0]
    dip_pnk = pip_pnk + cfg["pinky"][1]
    tip_pnk = dip_pnk + cfg["pinky"][2]
    landmarks.extend([mcp_pnk, pip_pnk, dip_pnk, tip_pnk])

    # Add subtle jitter to simulate real camera capture variations
    result = []
    for pt in landmarks:
        jitter = rng.normal(0, noise, size=3)
        noisy_pt = pt + jitter
        result.append({
            "x": float(noisy_pt[0]),
            "y": float(noisy_pt[1]),
            "z": float(noisy_pt[2])
        })

    return result

def generate_dual_hand_landmarks(pose_type: str, noise: float = 0.01) -> List[Dict[str, float]]:
    """
    Generates realistic 42-landmark (Left Hand 0..20, Right Hand 21..41) frames for two-hand gestures:
    - 'namaste' (Namaste / Prayer pose)
    - 'help_two_hand' (Help / Supportive fist on flat palm)
    """
    rng = np.random.default_rng()

    if pose_type == "namaste":
        # Left Hand (x: 0.46, y: 0.6) facing Right
        h1 = generate_hand_landmarks("flat_hand", noise=noise)
        for pt in h1:
            pt["x"] = pt["x"] * 0.7 + 0.12
            pt["y"] = pt["y"] * 0.7 + 0.15

        # Right Hand (x: 0.54, y: 0.6) facing Left (mirrored)
        h2 = generate_hand_landmarks("flat_hand", noise=noise)
        for pt in h2:
            pt["x"] = (1.0 - pt["x"]) * 0.7 + 0.18
            pt["y"] = pt["y"] * 0.7 + 0.15

        return h1 + h2

    elif pose_type == "help_two_hand":
        # Left Hand: flat palm under
        h1 = generate_hand_landmarks("open_palm", noise=noise)
        for pt in h1:
            pt["x"] = pt["x"] * 0.7 + 0.15
            pt["y"] = pt["y"] * 0.7 + 0.30

        # Right Hand: thumbs up fist above
        h2 = generate_hand_landmarks("fist", noise=noise)
        for pt in h2:
            pt["x"] = pt["x"] * 0.7 + 0.15
            pt["y"] = pt["y"] * 0.7 + 0.10

        return h1 + h2

    else:
        h1 = generate_hand_landmarks("open_palm", noise=noise)
        h2 = generate_hand_landmarks("open_palm", noise=noise)
        return h1 + h2

def seed_default_gestures(db):
    """Populates initial gesture library with canonical single-hand and dual-hand gestures."""
    if db.query(Gesture).count() > 0:
        return

    defaults = [
        {"name": "NAMASTE", "message": "Namaste, hello and welcome.", "is_dual": True, "pose": "namaste", "samples_count": 15, "image": "/signs/namaste.jpg"},
        {"name": "HELP", "message": "I need help, please.", "is_dual": True, "pose": "help_two_hand", "samples_count": 15, "image": "/signs/help.jpg"},
        {"name": "WATER", "message": "I want some water, please.", "is_dual": False, "pose": "w_sign", "samples_count": 12, "image": "/signs/water.jpg"},
        {"name": "YES", "message": "Yes, I agree.", "is_dual": False, "pose": "fist", "samples_count": 18, "image": "/signs/yes.jpg"},
        {"name": "THANK YOU", "message": "Thank you very much.", "is_dual": False, "pose": "flat_hand", "samples_count": 14, "image": "/signs/thank_you.jpg"}
    ]

    for item in defaults:
        if item.get("is_dual"):
            frames = [generate_dual_hand_landmarks(item["pose"], noise=0.008) for _ in range(item["samples_count"])]
        else:
            frames = [generate_hand_landmarks(item["pose"], noise=0.008) for _ in range(item["samples_count"])]
        
        proto = build_prototype(frames)

        g = Gesture(
            name=item["name"],
            message=item["message"],
            image_data=item.get("image"),
            sample_count=item["samples_count"]
        )
        g.set_prototype(proto)
        db.add(g)
        db.commit()
        db.refresh(g)

        # Store samples
        for f in frames:
            feat = extract_feature_vector(f)
            sample_obj = GestureSample(
                gesture_id=g.id,
                features=json.dumps(feat.tolist())
            )
            db.add(sample_obj)

    db.commit()
