# [AI 사용 주석]
# - AI 종류: Claude (Anthropic, Claude Opus 5.5)
# - 사용 목적: 모듈3 health_gui.py 전체 코드 생성 — HealthManagerGUI 클래스(입력칸, 버튼, 목록 표,
#   결과 창), 각 버튼에 모듈2 HealthManager 메서드를 부르는 콜백 바인딩
#   (추가·수정·삭제·상세조회·검색/목록조회·통계·CSV 불러오기·내보내기)
#   → 실행 코드와 주석 모두 AI가 작성함
# - 사용 프롬프트 (2026-12-01, 같은 대화에서 순서대로):
#   (1) 과제 공지문 전문 붙여넣음 — 첫 줄 "3주차] 지정개인 과제 : BMI 건강관리프로그램 제작
#   (2) 공지문 중 "이번 주에 할 일: 모듈3 완성 … 건강정보 통계 (레코드 수, 각 필드(몸무게, 키,
#       BMI) 평균, 표준편차 등) 계산" 부분 다시 붙여넣음
#   (3) health_db.py, health_logic.py 첨부 + "db가 모듈 1 logic가 모듈 2"
# - 본인 수정: (직접 고친 부분이 있으면 적기)
# - 사용한 사람: 조하늘 (202611844)
# - 날짜: 2026-12-01

import tkinter as tk
from tkinter import ttk, messagebox, filedialog

try:
    from .health_logic import HealthManager  # main.py에서 modules 패키지로 불러올 때
except ImportError:
    from health_logic import HealthManager   # modules 폴더에서 직접 실행할 때

# 입력칸: (기록의 키, 화면 글자) — 성별은 따로 라디오버튼
ENTRY_FIELDS = [("id_num", "식별번호"), ("name", "이름"), ("birth_year", "출생연도"),
                ("height", "키(cm)"), ("weight", "몸무게(kg)")]

# 목록 표의 열: 기록의 키 순서 그대로
COLUMNS = ("id_num", "name", "birth_year", "gender", "height", "weight", "bmi", "obesity_status")
HEADINGS = ("식별번호", "이름", "출생연도", "성별", "키", "몸무게", "BMI", "비만도")

# 비만도 → 목록 줄 배경색
GRADE_COLOR = {"저체중": "lightblue", "정상": "white", "비만 전단계": "khaki",
               "1단계 비만": "lightsalmon", "2단계 비만": "salmon", "3단계 비만": "tomato"}


class HealthManagerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("BMI 건강관리 프로그램")
        self.manager = HealthManager()          # 모듈2 객체를 만들어 연결

        self.make_input_area()                  # ① 입력칸
        self.make_buttons()                     # ② 버튼 (콜백 바인딩)
        self.make_list()                        # ③ 목록 표
        self.make_output()                      # ④ 결과 창
        self.refresh_list()

        if self.manager.load_error:             # 데이터 파일을 못 읽었으면 알려 준다
            messagebox.showwarning("불러오기 실패",
                                   "저장된 데이터를 읽지 못해 빈 목록으로 시작합니다.\n"
                                   + self.manager.load_error)

    # ================= 화면 만들기 =================
    def make_input_area(self):
        frame = tk.LabelFrame(self.root, text="건강정보 입력", padx=8, pady=5)
        frame.pack(fill="x", padx=10, pady=5)

        self.entries = {}                       # {"id_num": Entry, ...}
        for i, (key, text) in enumerate(ENTRY_FIELDS):
            row, col = i // 3, (i % 3) * 2      # 한 줄에 3개씩 (글자, 입력칸)
            tk.Label(frame, text=text).grid(row=row, column=col, sticky="e", padx=3, pady=2)
            entry = tk.Entry(frame, width=14)
            entry.grid(row=row, column=col + 1, padx=3, pady=2)
            self.entries[key] = entry

        self.gender = tk.StringVar(value="남")
        tk.Label(frame, text="성별").grid(row=1, column=4, sticky="e", padx=3)
        gender_box = tk.Frame(frame)
        gender_box.grid(row=1, column=5, sticky="w")
        tk.Radiobutton(gender_box, text="남", value="남", variable=self.gender).pack(side="left")
        tk.Radiobutton(gender_box, text="여", value="여", variable=self.gender).pack(side="left")

    def make_buttons(self):
        frame = tk.Frame(self.root)
        frame.pack(fill="x", padx=10)

        # (버튼 글자, 누르면 부를 메서드) — command=에 메서드를 넘기는 것이 콜백 바인딩
        buttons = [("추가", self.on_add), ("수정", self.on_update), ("삭제", self.on_delete),
                   ("상세조회", self.on_detail), ("통계", self.on_stats),
                   ("CSV 불러오기", self.on_import), ("CSV 내보내기", self.on_export),
                   ("입력 지우기", self.clear_inputs)]
        for i, (text, command) in enumerate(buttons):
            tk.Button(frame, text=text, width=10, command=command).grid(row=0, column=i, padx=2, pady=3)

        # 검색 줄: 이름이나 식별번호 일부로 찾기 / 전체 목록
        tk.Label(frame, text="검색어").grid(row=1, column=0, sticky="e")
        self.search_entry = tk.Entry(frame, width=14)
        self.search_entry.grid(row=1, column=1, columnspan=2, sticky="we", padx=2)
        tk.Button(frame, text="검색", width=10, command=self.on_search).grid(row=1, column=3, padx=2)
        tk.Button(frame, text="전체 목록", width=10, command=self.on_show_all).grid(row=1, column=4, padx=2)

    def make_list(self):
        frame = tk.Frame(self.root)
        frame.pack(fill="both", expand=True, padx=10, pady=5)

        self.tree = ttk.Treeview(frame, columns=COLUMNS, show="headings", height=10)
        for key, text in zip(COLUMNS, HEADINGS):
            self.tree.heading(key, text=text)
            self.tree.column(key, width=80, anchor="center")
        for grade, color in GRADE_COLOR.items():
            self.tree.tag_configure(grade, background=color)

        scroll = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        # 줄을 클릭하면 on_select 호출 → 입력칸에 채움 (이벤트 콜백 바인딩)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

    def make_output(self):
        self.output = tk.Text(self.root, height=9)
        self.output.pack(fill="x", padx=10)
        self.status = tk.Label(self.root, anchor="w")
        self.status.pack(fill="x", padx=10, pady=(2, 8))

    # ================= 도우미 =================
    def get_inputs(self):
        """입력칸 값을 모듈2 add_record 순서대로 돌려준다 (검사는 모듈2가 한다)."""
        e = self.entries
        return (e["id_num"].get(), e["name"].get(), e["birth_year"].get(),
                self.gender.get(), e["height"].get(), e["weight"].get())

    def clear_inputs(self):
        for entry in self.entries.values():
            entry.delete(0, "end")
        self.gender.set("남")

    def show(self, text):
        """결과 창 내용을 바꾼다."""
        self.output.delete("1.0", "end")
        self.output.insert("end", text)

    def selected_id(self):
        """목록에서 고른 줄의 식별번호. 안 골랐으면 경고하고 None."""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("선택 필요", "목록에서 기록을 먼저 선택하세요.")
            return None
        return selected[0]                      # 줄 iid = 식별번호

    def refresh_list(self, records=None):
        """목록 표를 다시 그린다. records가 없으면 전체 목록."""
        if records is None:
            records = self.manager.get_all()
        self.tree.delete(*self.tree.get_children())
        for r in records:
            values = [r[key] for key in COLUMNS]
            self.tree.insert("", "end", iid=r["id_num"], values=values, tags=(r["obesity_status"],))
        self.status.config(text=f"표시 {len(records)}건 / 전체 {len(self.manager.get_all())}건")

    # ================= 버튼 콜백 =================
    # 모듈2는 잘못된 입력이면 ValueError, 저장 실패면 IOError를 낸다 → 여기서 받아 알림창으로
    def on_add(self):
        try:
            record = self.manager.add_record(*self.get_inputs())
        except (ValueError, IOError) as e:
            messagebox.showerror("추가 실패", str(e))
            return
        self.refresh_list()
        self.clear_inputs()
        self.show(f"추가 완료: {record['name']} (BMI {record['bmi']}, {record['obesity_status']})")

    def on_update(self):
        id_num = self.selected_id()
        if id_num is None:
            return
        _, name, birth_year, gender, height, weight = self.get_inputs()   # 식별번호는 바꾸지 않음
        try:
            record = self.manager.update_record(id_num, name, birth_year, gender, height, weight)
        except (ValueError, IOError) as e:
            messagebox.showerror("수정 실패", str(e))
            return
        self.refresh_list()
        self.show(f"수정 완료: {record['name']} → BMI {record['bmi']}, {record['obesity_status']} (자동 재계산)")

    def on_delete(self):
        id_num = self.selected_id()
        if id_num is None:
            return
        if not messagebox.askyesno("삭제 확인", f"{id_num} 기록을 삭제할까요?"):
            return
        try:
            record = self.manager.delete_record(id_num)
        except (ValueError, IOError) as e:
            messagebox.showerror("삭제 실패", str(e))
            return
        self.refresh_list()
        self.clear_inputs()
        self.show(f"삭제 완료: {record['id_num']} {record['name']}")

    def on_detail(self):
        id_num = self.selected_id()
        if id_num is None:
            return
        r = self.manager.find_record(id_num)
        m2 = (r["height"] / 100) ** 2           # 키(m)의 제곱
        self.show(f"[상세 조회]\n"
                  f"식별번호 : {r['id_num']}\n"
                  f"이름     : {r['name']} ({r['gender']}, {r['birth_year']}년생)\n"
                  f"키       : {r['height']} cm\n"
                  f"몸무게   : {r['weight']} kg\n"
                  f"BMI      : {r['bmi']}  → {r['obesity_status']}\n"
                  f"정상 BMI(18.5~22.9) 몸무게 범위 : {18.5 * m2:.1f} ~ {22.9 * m2:.1f} kg")

    def on_search(self):
        records = self.manager.search(self.search_entry.get())
        self.refresh_list(records)
        self.show(f"검색 결과 {len(records)}건")

    def on_show_all(self):
        self.search_entry.delete(0, "end")
        self.refresh_list()
        self.show("전체 목록을 표시합니다.")

    def on_stats(self):
        s = self.manager.get_statistics()
        lines = [f"[통계] 전체 기록 수: {s['count']}건",
                 f"키     평균 {s['avg_height']:>7} cm   표준편차 {s['std_height']}",
                 f"몸무게 평균 {s['avg_weight']:>7} kg   표준편차 {s['std_weight']}",
                 f"BMI    평균 {s['avg_bmi']:>7}      표준편차 {s['std_bmi']}",
                 "비만도별 인원: " + ", ".join(f"{g} {n}명" for g, n in s["grade_counts"].items())]
        self.show("\n".join(lines))

    def on_import(self):
        path = filedialog.askopenfilename(title="불러올 CSV 선택", filetypes=[("CSV 파일", "*.csv")])
        if not path:                            # 취소를 누르면 빈 문자열
            return
        try:
            added, skipped = self.manager.import_excel(path)
        except (ValueError, IOError) as e:
            messagebox.showerror("불러오기 실패", str(e))
            return
        self.refresh_list()
        self.show(f"CSV 불러오기: {added}건 추가, 값이 잘못되어 {skipped}건 건너뜀 (중복 식별번호는 제외)")

    def on_export(self):
        path = filedialog.asksaveasfilename(title="내보낼 파일 이름", defaultextension=".csv",
                                            filetypes=[("CSV 파일", "*.csv")])
        if not path:
            return
        try:
            count = self.manager.export_csv(path)
        except IOError as e:
            messagebox.showerror("내보내기 실패", str(e))
            return
        self.show(f"{count}건을 내보냈습니다: {path}")

    # ================= 이벤트 콜백 =================
    def on_select(self, event):
        """목록에서 줄을 고르면 그 기록을 입력칸에 채운다 (수정할 때 편하게)."""
        selected = self.tree.selection()
        if not selected:
            return
        record = self.manager.find_record(selected[0])
        self.clear_inputs()
        for key, entry in self.entries.items():
            entry.insert(0, str(record[key]))
        self.gender.set(record["gender"])


if __name__ == "__main__":
    root = tk.Tk()
    HealthManagerGUI(root)
    root.mainloop()
