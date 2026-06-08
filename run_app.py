import sys
import subprocess

try:
    import streamlit  # type: ignore
except Exception:
    print("Streamlit이 설치되어 있지 않습니다.")
    print("다음 명령으로 설치하세요:")
    print(f"{sys.executable} -m pip install -r requirements.txt")
    sys.exit(1)

# Run Streamlit using the current Python interpreter
cmd = [sys.executable, "-m", "streamlit", "run", "app.py"]
subprocess.run(cmd)
