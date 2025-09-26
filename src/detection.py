import time
import audio
import head_pose
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import numpy as np
from collections import deque
import threading

PLOT_LENGTH = 200

# 🚨 INCREASED SENSITIVITY SETTINGS
GLOBAL_CHEAT = 0
PERCENTAGE_CHEAT = 0
CHEAT_THRESH = 0.3  # Lowered from 0.7 to 0.3 (30% instead of 70%)
XDATA = list(range(PLOT_LENGTH))
YDATA = deque([0] * PLOT_LENGTH, maxlen=PLOT_LENGTH)

# More aggressive decay settings for faster response
DECAY_RATE = 1.05  # Increased from 1.01 for faster decay
LEARNING_RATE = 0.3  # Increased from 0.1 for faster response


def avg(current, previous):
    """More sensitive averaging function"""
    if previous > 1:
        return 0.8  # Higher base suspicious level
    if current == 0:
        if previous < 0.005:  # Even smaller minimum (was 0.01)
            return 0.005
        return previous / DECAY_RATE  # Faster decay
    if previous == 0:
        return current
    # More responsive to current detection
    return (1 - LEARNING_RATE) * previous + LEARNING_RATE * current


def process():
    global GLOBAL_CHEAT, PERCENTAGE_CHEAT, CHEAT_THRESH

    # Get current detection states
    try:
        audio_cheat = getattr(audio, 'AUDIO_CHEAT', 0)
        x_axis_cheat = getattr(head_pose, 'X_AXIS_CHEAT', 0)
        y_axis_cheat = getattr(head_pose, 'Y_AXIS_CHEAT', 0)
    except:
        audio_cheat = 0
        x_axis_cheat = 0
        y_axis_cheat = 0

    # 🔥 MUCH MORE AGGRESSIVE DETECTION LOGIC
    if GLOBAL_CHEAT == 0:
        # Normal state - but much more sensitive
        if x_axis_cheat == 0:
            if y_axis_cheat == 0:
                if audio_cheat == 0:
                    PERCENTAGE_CHEAT = avg(0, PERCENTAGE_CHEAT)
                else:
                    PERCENTAGE_CHEAT = avg(0.4, PERCENTAGE_CHEAT)  # Increased from 0.2
            else:
                if audio_cheat == 0:
                    PERCENTAGE_CHEAT = avg(0.35, PERCENTAGE_CHEAT)  # Increased from 0.2
                else:
                    PERCENTAGE_CHEAT = avg(0.6, PERCENTAGE_CHEAT)  # Increased from 0.4
        else:
            if y_axis_cheat == 0:
                if audio_cheat == 0:
                    PERCENTAGE_CHEAT = avg(0.3, PERCENTAGE_CHEAT)  # Increased from 0.1
                else:
                    PERCENTAGE_CHEAT = avg(0.65, PERCENTAGE_CHEAT)  # Increased from 0.4
            else:
                if audio_cheat == 0:
                    PERCENTAGE_CHEAT = avg(0.45, PERCENTAGE_CHEAT)  # Increased from 0.15
                else:
                    PERCENTAGE_CHEAT = avg(0.7, PERCENTAGE_CHEAT)  # Increased from 0.25
    else:
        # Already flagged as cheating - stay highly sensitive
        if x_axis_cheat == 0:
            if y_axis_cheat == 0:
                if audio_cheat == 0:
                    PERCENTAGE_CHEAT = avg(0.1, PERCENTAGE_CHEAT)  # Small reduction
                else:
                    PERCENTAGE_CHEAT = avg(0.75, PERCENTAGE_CHEAT)  # Increased from 0.55
            else:
                if audio_cheat == 0:
                    PERCENTAGE_CHEAT = avg(0.7, PERCENTAGE_CHEAT)  # Increased from 0.55
                else:
                    PERCENTAGE_CHEAT = avg(0.95, PERCENTAGE_CHEAT)  # Increased from 0.85
        else:
            if y_axis_cheat == 0:
                if audio_cheat == 0:
                    PERCENTAGE_CHEAT = avg(0.8, PERCENTAGE_CHEAT)  # Increased from 0.6
                else:
                    PERCENTAGE_CHEAT = avg(0.95, PERCENTAGE_CHEAT)  # Increased from 0.85
            else:
                if audio_cheat == 0:
                    PERCENTAGE_CHEAT = avg(0.75, PERCENTAGE_CHEAT)  # Increased from 0.5
                else:
                    PERCENTAGE_CHEAT = avg(0.98, PERCENTAGE_CHEAT)  # Maximum sensitivity

    # Lower threshold for cheating detection
    if PERCENTAGE_CHEAT > CHEAT_THRESH:
        GLOBAL_CHEAT = 1
        print("🚨 SUSPICIOUS BEHAVIOR DETECTED! (High Sensitivity)")
    else:
        GLOBAL_CHEAT = 0


def update_plot(frame):
    global YDATA, PERCENTAGE_CHEAT

    process()
    YDATA.append(PERCENTAGE_CHEAT)

    plt.clf()
    plt.xlim(0, PLOT_LENGTH)
    plt.ylim(0, 1)
    plt.title("HIGH SENSITIVITY Suspicious Behaviour Detection", fontsize=16, fontweight='bold', color='darkred')
    plt.xlabel("Time", fontsize=12)
    plt.ylabel("Cheat Probability", fontsize=12)

    # Color based on sensitivity zones
    if PERCENTAGE_CHEAT > 0.7:
        line_color = 'darkred'
        line_width = 3
    elif PERCENTAGE_CHEAT > CHEAT_THRESH:
        line_color = 'red'
        line_width = 2.5
    else:
        line_color = 'orange'
        line_width = 2

    plt.plot(XDATA, list(YDATA), color=line_color, linewidth=line_width,
             label=f'Cheat Probability (Threshold: {CHEAT_THRESH:.0%})')

    # Multiple threshold lines for better visualization
    plt.axhline(y=CHEAT_THRESH, color='red', linestyle='--', linewidth=2,
                label=f'Alert Threshold ({CHEAT_THRESH:.0%})')
    plt.axhline(y=0.7, color='darkred', linestyle=':', linewidth=1,
                label='High Risk (70%)')
    plt.axhline(y=0.1, color='green', linestyle=':', linewidth=1, alpha=0.7,
                label='Safe Zone (10%)')

    # Fill danger zones
    if PERCENTAGE_CHEAT > CHEAT_THRESH:
        plt.fill_between(XDATA, CHEAT_THRESH, 1, alpha=0.4, color='red', label='DANGER ZONE')

    # Enhanced status display
    if PERCENTAGE_CHEAT > 0.7:
        status_text = "🚨 HIGH RISK CHEATING!"
        status_color = 'darkred'
    elif GLOBAL_CHEAT:
        status_text = "⚠️ SUSPICIOUS BEHAVIOR"
        status_color = 'red'
    elif PERCENTAGE_CHEAT > 0.15:
        status_text = "👀 MONITORING CLOSELY"
        status_color = 'orange'
    else:
        status_text = "✅ NORMAL BEHAVIOR"
        status_color = 'green'

    plt.text(PLOT_LENGTH * 0.02, 0.95, status_text, fontsize=12, fontweight='bold',
             color=status_color, bbox=dict(boxstyle="round,pad=0.5", facecolor=status_color, alpha=0.2))

    # More detailed probability display
    plt.text(PLOT_LENGTH * 0.02, 0.85, f"Risk Level: {PERCENTAGE_CHEAT:.3f}", fontsize=11,
             bbox=dict(boxstyle="round,pad=0.3", facecolor='lightblue', alpha=0.8))

    # Sensitivity indicator
    sensitivity_text = "HIGH SENSITIVITY MODE"
    plt.text(PLOT_LENGTH * 0.02, 0.75, sensitivity_text, fontsize=10, fontweight='bold',
             bbox=dict(boxstyle="round,pad=0.3", facecolor='yellow', alpha=0.8))

    # Detection details
    try:
        audio_cheat = getattr(audio, 'AUDIO_CHEAT', 0)
        x_axis_cheat = getattr(head_pose, 'X_AXIS_CHEAT', 0)
        y_axis_cheat = getattr(head_pose, 'Y_AXIS_CHEAT', 0)
        detection_info = f"🎤Audio:{audio_cheat} | 👁️Head X:{x_axis_cheat} Y:{y_axis_cheat}"
    except:
        detection_info = "Sensors: Initializing..."

    plt.text(10, 0.05, detection_info, fontsize=9,
             bbox=dict(boxstyle="round,pad=0.2", facecolor='lightgray', alpha=0.9))

    plt.legend(loc='upper right', fontsize=8)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()


def run_detection():
    if threading.current_thread() is not threading.main_thread():
        raise RuntimeError("run_detection() must be called from the main thread!")

    print("🔥 HIGH SENSITIVITY MODE ACTIVATED!")
    print(f"📊 Alert threshold set to {CHEAT_THRESH:.0%} (was 70%)")

    plt.style.use('default')
    fig = plt.figure(figsize=(14, 8))
    fig.canvas.manager.set_window_title('🚨 HIGH SENSITIVITY AI Proctoring System')

    ani = animation.FuncAnimation(fig, update_plot, interval=150, cache_frame_data=False, blit=False)  # Faster updates

    print("🎯 Ultra-sensitive monitoring started. System will detect subtle movements!")
    try:
        plt.show()
    except KeyboardInterrupt:
        print("\n🛑 High sensitivity monitoring stopped")

    print("🛑 Monitoring stopped.")


if __name__ == "__main__":
    print("❌ Please run this through run.py")
