import subprocess
import sys

def main():
    print("Launching the CreditSage Streamlit Application...")
    try:
        # We run the Streamlit module with start.py as the target script
        subprocess.check_call([sys.executable, "-m", "streamlit", "run", "start.py"])
    except KeyboardInterrupt:
        print("\nApplication stopped by user.")
    except Exception as e:
        print(f"Error launching application: {e}")

if __name__ == "__main__":
    main()
