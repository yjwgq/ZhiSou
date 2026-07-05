"""
打包为exe的脚本
"""
import subprocess
import sys

def build_exe():
    print("Building ZhiSou System...")
    
    cmd = [
        sys.executable,
        '-m',
        'PyInstaller',
        '--name=ZhiSou',
        '--windowed',
        '--onefile',
        '--noconfirm',
        'main.py'
    ]
    
    subprocess.run(cmd, check=True)
    print("\nBuild complete! EXE file: dist/ZhiSou.exe")

if __name__ == "__main__":
    build_exe()

