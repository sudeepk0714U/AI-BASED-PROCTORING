import time
import threading
import matplotlib.pyplot as plt

# Import your modules
import audio
import head_pose
import detection


def main():
    print("Starting AI Proctoring System...")

    # Start detection threads as daemons
    print("Initializing head pose detection...")
    head_thread = threading.Thread(target=head_pose.pose, daemon=True)
    head_thread.start()

    # For audio, we'll start it differently since the function name might be different
    print("Initializing audio monitoring...")
    try:
        # Try different possible function names in your audio module
        if hasattr(audio, 'start_audio_monitoring'):
            audio_thread = threading.Thread(target=audio.start_audio_monitoring, daemon=True)
        elif hasattr(audio, 'start_monitoring'):
            audio_thread = threading.Thread(target=audio.start_monitoring, daemon=True)
        elif hasattr(audio, 'monitor_audio'):
            audio_thread = threading.Thread(target=audio.monitor_audio, daemon=True)
        else:
            print("⚠️  Audio module loaded but no monitoring function found")
            print("Available functions in audio module:", [attr for attr in dir(audio) if not attr.startswith('_')])
            audio_thread = None

        if audio_thread:
            audio_thread.start()
    except Exception as e:
        print(f"⚠️  Audio monitoring failed to start: {e}")

    # Wait for threads to initialize
    print("Waiting for detection systems to initialize...")
    time.sleep(3)

    # Run matplotlib GUI in main thread
    print("Starting real-time monitoring interface...")
    detection.run_detection()


if __name__ == "__main__":
    main()
