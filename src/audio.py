import sounddevice as sd
import numpy as np
import threading
import time

# Global variables for compatibility with detection module
AUDIO_CHEAT = 0
SOUND_AMPLITUDE = 0


def audio_callback(indata, frames, time_info, status):
    """Callback function for audio processing"""
    global AUDIO_CHEAT, SOUND_AMPLITUDE

    try:
        if indata is not None and len(indata) > 0:
            # Calculate RMS amplitude
            SOUND_AMPLITUDE = np.sqrt(np.mean(indata ** 2))

            # Threshold for audio detection (adjust as needed)
            audio_threshold = 0.003
            AUDIO_CHEAT = 1 if SOUND_AMPLITUDE > audio_threshold else 0
    except Exception as e:
        print(f"Audio callback error: {e}")
        AUDIO_CHEAT = 0
        SOUND_AMPLITUDE = 0


def start_audio_monitoring():
    """Start audio monitoring - compatible function name"""
    print("🎤 Audio monitoring started...")

    try:
        # List available audio devices for debugging
        devices = sd.query_devices()
        default_device = sd.default.device[0]  # Input device
        print(f"Using audio device: {devices[default_device]['name']}")

        with sd.InputStream(
                callback=audio_callback,
                channels=1,
                samplerate=44100,
                blocksize=1024,
                device=default_device
        ):
            while True:
                time.sleep(0.1)

    except Exception as e:
        print(f"❌ Audio monitoring error: {e}")
        print("📝 Continuing without audio detection...")
        # Set audio to always 0 if there's an error
        global AUDIO_CHEAT, SOUND_AMPLITUDE
        while True:
            AUDIO_CHEAT = 0
            SOUND_AMPLITUDE = 0
            time.sleep(1)


# Alternative function names for compatibility
def start_monitoring():
    """Alternative function name"""
    start_audio_monitoring()


def monitor_audio():
    """Alternative function name"""
    start_audio_monitoring()


if __name__ == "__main__":
    start_audio_monitoring()
