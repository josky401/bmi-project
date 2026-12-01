# [AI 사용 주석]
# - AI 종류: Claude (Anthropic, Claude Opus 5.5)
# - 사용 목적: 프로그램 시작 파일 main.py 작성 (모듈3 GUI 창을 띄움),
#   어느 폴더에서 실행해도 모듈1의 데이터 경로가 맞도록 현재 폴더를 맞추는 부분
# - 사용 프롬프트 (2026-12-01, 같은 대화에서 순서대로):
#   (2) 저장소 파일 전체 첨부 
# - 사용한 사람: 조하늘 (202611844)
# - 날짜: 2026-12-01
import os
import sys
import tkinter as tk

# 모듈1의 파일 경로가 "health_management_project\data\..." 이므로
# health_management_project 폴더가 들어 있는 바깥 폴더를 현재 폴더로 맞춘다
if getattr(sys, "frozen", False):      # exe로 실행할 때 → exe 파일이 있는 폴더
    base = os.path.dirname(sys.executable)
else:                                   # python으로 실행할 때 → main.py의 한 칸 바깥 폴더
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(base)

from modules.health_gui import HealthManagerGUI

if __name__ == "__main__":
    root = tk.Tk()
    HealthManagerGUI(root)
    root.mainloop()