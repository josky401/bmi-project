# [AI 사용 주석]
# - AI 종류: Claude (Anthropic, Claude Opus 5.5)
# - 사용 목적: 모듈3 health_gui.py 전체 코드 생성 — HealthManagerGUI 클래스(입력칸, 버튼, 목록, 결과),
#   각 버튼에 모듈2 HealthManager 메서드를 부르는 콜백 바인딩
#   (추가·수정·삭제·상세조회·목록조회·통계) → 실행 코드와 주석 모두 AI가 작성함
# - 사용 프롬프트 (2026-12-01, 같은 대화에서 순서대로):
#   (1) 과제 공지문 전문 붙여넣음 — 첫 줄 "3주차] 지정개인 과제 : BMI 건강관리프로그램 제작
#   (2) 모듈3 완성 … 건강정보 통계 (레코드 수, 각 필드(몸무게, 키,
#       BMI) 평균, 표준편차 등) 계산" 부분 다시 붙여넣음
#   (3) health_db.py, health_logic.py 첨부 + "db가 모듈 1 logic가 모듈 2"
# - 본인 수정: (직접 고친 부분이 있으면 적기)
# - 사용한 사람: 조하늘 (202611844)
# - 날짜: 2026-12-01

import tkinter as tk
from tkinter import messagebox

try:
    from .health_logic import HealthManager  # main.py에서 modules 패키지로 불러올 때
except ImportError:
    from health_logic import HealthManager   # modules 폴더에서 직접 실행할 때

# 입력칸 (기록의 키, 화면 글자) — 순서가 모듈2 add_record / update_record 인자 순서와 같다
FIELDS = [("id_num", "식별번호"), ("name", "이름"), ("birth_year", "출생연도"),
          ("gender", "성별(남/여)"), ("height", "키(cm)"), ("weight", "몸무게(kg)")]


class HealthManagerGUI:
    def __init__(self, root):
        root.title("BMI 건강관리 프로그램")
        self.manager = HealthManager()           # 모듈2 객체를 만들어 연결

        # ① 입력칸 6개
        self.entries = {}
        for i, (key, text) in enumerate(FIELDS):
            tk.Label(root, text=text).grid(row=i, column=0, sticky="e", padx=5)
            entry = tk.Entry(root, width=25)
            entry.grid(row=i, column=1, sticky="w", pady=2)
            self.entries[key] = entry

        # ② 버튼 — command=에 메서드를 넘기는 것이 "콜백 바인딩"
        frame = tk.Frame(root)
        frame.grid(row=6, column=0, columnspan=2, pady=5)
        tk.Button(frame, text="추가", command=self.add).pack(side="left", padx=2)
        tk.Button(frame, text="수정", command=self.update).pack(side="left", padx=2)
        tk.Button(frame, text="삭제", command=self.delete).pack(side="left", padx=2)
        tk.Button(frame, text="상세조회", command=self.detail).pack(side="left", padx=2)
        tk.Button(frame, text="목록조회", command=self.show_list).pack(side="left", padx=2)
        tk.Button(frame, text="통계", command=self.stats).pack(side="left", padx=2)

        # ③ 목록 — 줄을 클릭하면 select가 불려 입력칸이 채워진다
        self.listbox = tk.Listbox(root, width=60, height=10)
        self.listbox.grid(row=7, column=0, columnspan=2, padx=10)
        self.listbox.bind("<<ListboxSelect>>", self.select)

        # ④ 결과 줄
        self.result = tk.Label(root, text="", justify="left")
        self.result.grid(row=8, column=0, columnspan=2, sticky="w", padx=10, pady=5)

        self.show_list()

    def get_values(self):
        """입력칸 6개 값을 순서대로 돌려준다 (값 검사는 모듈2가 한다)."""
        return [self.entries[key].get() for key, _ in FIELDS]

    # ---------- 버튼 콜백 ----------
    # 모듈2는 입력이 잘못되면 ValueError, 저장 실패면 IOError → 여기서 받아 알림창으로
    def add(self):
        try:
            r = self.manager.add_record(*self.get_values())
        except (ValueError, IOError) as e:
            messagebox.showerror("추가 실패", str(e))
            return
        self.show_list()
        self.result.config(text=f"추가 완료: {r['name']} (BMI {r['bmi']}, {r['obesity_status']})")

    def update(self):
        try:
            r = self.manager.update_record(*self.get_values())   # 식별번호로 찾아서 수정
        except (ValueError, IOError) as e:
            messagebox.showerror("수정 실패", str(e))
            return
        self.show_list()
        self.result.config(text=f"수정 완료: {r['name']} (BMI {r['bmi']}, {r['obesity_status']})")

    def delete(self):
        id_num = self.entries["id_num"].get()
        if not messagebox.askyesno("삭제 확인", f"{id_num} 기록을 삭제할까요?"):
            return
        try:
            r = self.manager.delete_record(id_num)
        except (ValueError, IOError) as e:
            messagebox.showerror("삭제 실패", str(e))
            return
        self.show_list()
        self.result.config(text=f"삭제 완료: {r['id_num']} {r['name']}")

    def detail(self):
        r = self.manager.find_record(self.entries["id_num"].get())
        if r is None:
            messagebox.showerror("상세조회", "해당 식별번호의 기록이 없습니다.")
            return
        self.result.config(text=f"식별번호: {r['id_num']}\n"
                                f"이름: {r['name']} ({r['gender']}, {r['birth_year']}년생)\n"
                                f"키: {r['height']} cm / 몸무게: {r['weight']} kg\n"
                                f"BMI: {r['bmi']} → {r['obesity_status']}")

    def show_list(self):
        """모듈2에서 전체 목록을 받아 Listbox를 다시 채운다."""
        self.records = self.manager.get_all()
        self.listbox.delete(0, "end")
        for r in self.records:
            self.listbox.insert("end", f"{r['id_num']}  {r['name']}  {r['height']}cm  "
                                       f"{r['weight']}kg  BMI {r['bmi']}  {r['obesity_status']}")

    def stats(self):
        s = self.manager.get_statistics()
        self.result.config(text=f"전체 {s['count']}건\n"
                                f"키 평균 {s['avg_height']} / 표준편차 {s['std_height']}\n"
                                f"몸무게 평균 {s['avg_weight']} / 표준편차 {s['std_weight']}\n"
                                f"BMI 평균 {s['avg_bmi']} / 표준편차 {s['std_bmi']}\n"
                                f"비만도별: {s['grade_counts']}")

    # ---------- 이벤트 콜백 ----------
    def select(self, event):
        """목록에서 고른 줄의 기록을 입력칸에 채운다."""
        selected = self.listbox.curselection()
        if not selected:
            return
        r = self.records[selected[0]]
        for key, entry in self.entries.items():
            entry.delete(0, "end")
            entry.insert(0, str(r[key]))


if __name__ == "__main__":
    root = tk.Tk()
    HealthManagerGUI(root)
    root.mainloop()