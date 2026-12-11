"""레슨용 단계별 GIF 생성기. 실행: python3 tools/make_gifs.py"""
from PIL import Image, ImageDraw, ImageFont
import os
W, H = 480, 300
BG, FG, DIM = (13, 17, 23), (230, 237, 243), (110, 118, 129)
ACC, OK, WARN, BOX = (88, 166, 255), (63, 185, 80), (240, 136, 62), (33, 38, 45)
KO = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
F = ImageFont.truetype(KO, 17); FS = ImageFont.truetype(KO, 14)
FT = ImageFont.truetype(KO, 19)
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "gif")

def canvas(title, caption):
    im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
    d.text((14, 10), title, font=FT, fill=ACC)
    d.text((14, H - 34), caption, font=F, fill=FG)
    return im, d

def box(d, x, y, w, h, txt, col=BOX, out=DIM, tc=FG, f=F):
    d.rounded_rectangle((x, y, x + w, y + h), 6, fill=col, outline=out, width=2)
    tw = d.textlength(txt, font=f)
    d.text((x + (w - tw) / 2, y + h / 2 - 11), txt, font=f, fill=tc)

def arrow(d, x1, y1, x2, y2, col=ACC):
    d.line((x1, y1, x2, y2), fill=col, width=3)
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    for s in (2.6, -2.6):
        d.line((x2, y2, x2 - 10 * math.cos(a + s / 6), y2 - 10 * math.sin(a + s / 6)), fill=col, width=3)

def save(name, frames, ms=1300):
    frames = [f.convert("P", palette=Image.ADAPTIVE, colors=32) for f in frames]
    p = os.path.join(OUT, name)
    frames[0].save(p, save_all=True, append_images=frames[1:], duration=ms, loop=0, optimize=True)
    print(name, os.path.getsize(p) // 1024, "KB")

def code(d, lines, hi=None, x=14, y=48, done=()):
    for i, l in enumerate(lines):
        yy = y + i * 26
        if i == hi:
            d.rectangle((x - 4, yy - 2, x + 250, yy + 22), fill=(31, 58, 95))
        d.text((x, yy), l, font=FS, fill=FG if (i == hi or i in done) else DIM)

# 1) Day1: 이름표(별칭)
def day1():
    fr = []
    steps = [("a = [1, 2]", ["1", "2"], False, "리스트 객체에 이름표 a를 붙임"),
             ("b = a", ["1", "2"], True, "복사 아님! 같은 객체에 b도 붙음"),
             ("b.append(3)", ["1", "2", "3"], True, "b로 바꿨는데…"),
             ("print(a)", ["1", "2", "3"], True, "a도 [1, 2, 3] — 같은 객체니까")]
    for c, vals, hasb, cap in steps:
        im, d = canvas("변수는 이름표 : " + c, cap)
        for i, v in enumerate(vals):
            box(d, 220 + i * 56, 120, 50, 50, v, out=ACC)
        box(d, 40, 90, 60, 40, "a", (20, 50, 30), OK)
        arrow(d, 100, 110, 215, 140)
        if hasb:
            box(d, 40, 170, 60, 40, "b", (60, 40, 20), WARN)
            arrow(d, 100, 190, 215, 155, WARN)
        fr.append(im)
    save("day1-alias.gif", fr, 1600)

# 2) Day2: list 재할당
def day2_list():
    fr = []; cap = 4; items = []
    seq = [("append(1)", 1), ("append(2)", 2), ("append(3)", 3), ("append(4)", 4),
           ("append(5): 자리 없음!", None), ("새 배열(8칸) 할당 + 복사", "copy"),
           ("append(5)", 5), ("append(6)", 6)]
    for cap_txt, v in seq:
        im, d = canvas("list.append — 동적 배열", cap_txt)
        if v == "copy":
            cap = 8
        elif v is not None:
            items.append(v)
        full = v is None
        for i in range(cap):
            val = str(items[i]) if i < len(items) else ""
            out = WARN if full else (OK if v == "copy" and i < len(items) else DIM)
            box(d, 20 + i * 55, 110, 50, 50, val, out=out)
        d.text((20, 175), f"len={len(items)}  capacity={cap}", font=F, fill=DIM)
        if full:
            d.text((20, 205), "→ 더 큰 배열을 새로 잡는다 (가끔 O(n))", font=FS, fill=WARN)
        if v == "copy":
            d.text((20, 205), "→ 여유분 덕분에 다음 append는 O(1)", font=FS, fill=OK)
        fr.append(im)
    save("day2-list-grow.gif", fr)

# 3) Day2: 해시 삽입
def day2_hash():
    fr = []; slots = [""] * 8
    seq = [("name", 5, None), ("age", 2, None), ("city", 5, 6)]
    def draw(t, cap, hi=None, bad=None):
        im, d = canvas("dict 삽입 — 해시 테이블", cap)
        d.text((20, 50), t, font=F, fill=FG)
        for i in range(8):
            out = OK if i == hi else (WARN if i == bad else DIM)
            box(d, 20 + i * 56, 130, 50, 50, slots[i][:4], out=out, f=FS)
            d.text((38 + i * 56, 185), str(i), font=FS, fill=DIM)
        fr.append(im)
    draw("빈 테이블 (8칸)", "키 → hash() → 칸 번호")
    for k, idx, alt in seq:
        draw(f'd["{k}"]  hash % 8 = {idx}', f"{idx}번 칸을 확인", None, None)
        if alt is None:
            slots[idx] = k; draw(f'd["{k}"]  hash % 8 = {idx}', "비어 있음 → 저장 (O(1))", idx)
        else:
            draw(f'd["{k}"]  hash % 8 = {idx}', "충돌! 이미 차 있음", None, idx)
            slots[alt] = k; draw(f'd["{k}"] → 다른 칸 탐사', f"{alt}번 칸에 저장 (오픈 어드레싱)", alt)
    save("day2-hash-insert.gif", fr)

# 4) Day3: 콜 스택
def day3():
    fr = []
    ev = [("push", "fact(3)"), ("push", "fact(2)"), ("push", "fact(1)"),
          ("pop", "fact(1) → 1"), ("pop", "fact(2) → 2"), ("pop", "fact(3) → 6")]
    st = []
    lines = ["def fact(n):", "    if n <= 1:", "        return 1", "    return n * fact(n-1)"]
    for kind, lab in ev:
        if kind == "push":
            st.append(lab); cap = f"{lab} 호출 → 프레임 쌓기"
        else:
            st.pop(); cap = f"{lab} 반환 → 프레임 제거"
        im, d = canvas("콜 스택 (call stack)", cap)
        code(d, lines, hi=3 if kind == "push" and len(st) < 3 else 2)
        for i, s in enumerate(st):
            box(d, 300, 220 - i * 50, 160, 44, s.split(" ")[0], out=ACC if i == len(st) - 1 else DIM)
        d.text((330, 50), "스택 ↑ 위가 실행 중", font=FS, fill=DIM)
        fr.append(im)
    save("day3-call-stack.gif", fr)

# 5) Day4: MRO
def day4():
    fr = []; mro = ["C", "A", "B", "Base", "object"]
    have = {"B": True}
    for i in range(len(mro)):
        found = have.get(mro[i])
        im, d = canvas("c.hello() — MRO 순서로 찾기",
                       f"{mro[i]}에 hello가 " + ("있다! → 실행" if found else "없다 → 다음"))
        d.text((20, 50), "class C(A, B)   C.__mro__:", font=F, fill=FG)
        for j, n in enumerate(mro):
            col = (OK if found else WARN) if j == i else (DIM if j > i else (60, 60, 60))
            box(d, 14 + j * 92, 130, 80, 50, n, out=col)
            if j < 4:
                arrow(d, 96 + j * 92, 155, 104 + j * 92, 155, DIM)
        fr.append(im)
        if found:
            break
    save("day4-mro.gif", fr, 1500)

# 6) Day5: try 흐름
def day5():
    lines = ["try:", "    data = load()", "except ValueError:", "    data = {}",
             "else:", "    log('성공')", "finally:", "    close()"]
    fr = []
    for path, cap in [((0, 1, 4, 5, 6, 7), "예외 없음: try → else → finally"),
                      ((0, 1, 2, 3, 6, 7), "예외 발생: try → except → finally")]:
        done = []
        for h in path:
            im, d = canvas("try / except / else / finally", cap)
            code(d, lines, hi=h, done=done, y=46)
            fr.append(im); done.append(h)
    save("day5-try-flow.gif", fr, 800)

# 7) Day6: 제너레이터
def day6():
    lines = ["def gen():", "    print('시작')", "    yield 1", "    yield 2", "",
             "g = gen()", "next(g)", "next(g)"]
    steps = [(5, None, [], "gen() 호출: 아직 아무것도 실행 안 됨"),
             (6, 1, ["시작"], "next → '시작' 출력"),
             (6, 2, ["시작", "→ 1"], "yield 1: 값 주고 여기서 멈춤"),
             (7, 3, ["시작", "→ 1", "→ 2"], "다음 next: 멈춘 곳부터 재개"),
             (7, None, ["시작", "→ 1", "→ 2", "next → StopIteration"], "더 없으면 StopIteration")]
    fr = []
    for caller, inner, out, cap in steps:
        im, d = canvas("제너레이터: yield에서 멈췄다 재개", cap)
        code(d, lines, hi=caller, y=46)
        if inner is not None:
            yy = 46 + inner * 26
            d.rectangle((10, yy - 2, 264, yy + 22), outline=OK, width=2)
        d.text((290, 50), "출력", font=FS, fill=DIM)
        for i, o in enumerate(out):
            d.text((290, 76 + i * 26), o, font=FS, fill=FG)
        fr.append(im)
    save("day6-generator.gif", fr, 1700)

# 8) Day7: PRG (Post → Redirect → Get)
def day7():
    steps = [("GET /new/", "빈 폼", ACC, "1. GET: 빈 폼을 받는다"),
             ("POST (abc)", "폼 + 에러", WARN, "2. 잘못된 값: is_valid False → 폼 다시"),
             ("POST (20)", "save() → 302", OK, "3. 올바른 값: 저장 후 redirect"),
             ("GET /", "목록 화면", ACC, "4. 목록은 GET → 새로고침해도 안전")]
    fr = []
    for k, (req, res, col, cap) in enumerate(steps):
        im, d = canvas("PRG: 저장 후 redirect", cap)
        box(d, 20, 70, 130, 150, "브라우저")
        box(d, 330, 70, 130, 150, "goal_create")
        arrow(d, 155, 110, 325, 110, col)
        d.text((165, 82), req, font=FS, fill=col)
        arrow(d, 325, 180, 155, 180, col)
        d.text((175, 186), res, font=FS, fill=col)
        for i in range(4):
            c = col if i == k else (DIM if i > k else FG)
            d.ellipse((190 + i * 28, 236, 204 + i * 28, 250), fill=c)
        fr.append(im)
    save("day7-prg.gif", fr, 1800)


# 9) Day8: template extends → dashboard bar
def day8():
    fr = []
    # frame 1: base only
    im, d = canvas("템플릿 상속 extends", "1. base.html — 헤더 + 빈 block")
    box(d, 40, 60, 400, 50, "header: Goals 대시보드", out=ACC)
    box(d, 40, 120, 400, 90, "{% block content %}  (비어 있음)", out=DIM)
    box(d, 40, 220, 400, 40, "footer", out=DIM)
    fr.append(im)
    # frame 2: child fills block
    im, d = canvas("템플릿 상속 extends", "2. list.html — block에 목록 채움")
    box(d, 40, 60, 400, 50, "header: Goals 대시보드", out=ACC)
    box(d, 40, 120, 400, 90, "독서 20권 · 25%", out=OK, col=(20, 50, 30))
    box(d, 40, 220, 400, 40, "footer", out=DIM)
    fr.append(im)
    # frame 3: progress bar empty-ish
    im, d = canvas("pct → 진행률 바", "3. width: {{ g.pct }}%  (25%)")
    box(d, 40, 70, 400, 44, "독서 20권  5/20 (25%)", out=ACC)
    d.rounded_rectangle((40, 140, 440, 160), 5, fill=BOX, outline=DIM, width=2)
    d.rounded_rectangle((40, 140, 40 + int(400 * 0.25), 160), 5, fill=ACC)
    d.text((40, 180), "track 400px 중 100px 채움", font=FS, fill=DIM)
    fr.append(im)
    # frame 4: nearly full
    im, d = canvas("pct → 진행률 바", "4. 같은 목표 · pct=90")
    box(d, 40, 70, 400, 44, "독서 20권  18/20 (90%)", out=ACC)
    d.rounded_rectangle((40, 140, 440, 160), 5, fill=BOX, outline=DIM, width=2)
    d.rounded_rectangle((40, 140, 40 + int(400 * 0.90), 160), 5, fill=OK)
    d.text((40, 180), "거의 완료 → 막대가 길게", font=FS, fill=OK)
    fr.append(im)
    save("day8-extends.gif", fr, 1700)


# 10) Day9: session cookie -> request.user -> owner filter
def day9():
    fr = []
    im, d = canvas("로그인 · 세션", "1. 로그인 성공 → sessionid 쿠키")
    box(d, 30, 90, 150, 50, "브라우저", out=ACC)
    box(d, 300, 90, 150, 50, "Django", out=ACC)
    arrow(d, 300, 125, 185, 125, OK)
    box(d, 150, 170, 180, 40, "sessionid=abc", (20, 50, 30), OK)
    fr.append(im)
    im, d = canvas("로그인 · 세션", "2. 다음 요청: 쿠키 abc → User 찾기")
    box(d, 30, 90, 150, 50, "GET /", out=ACC)
    arrow(d, 185, 115, 295, 115)
    box(d, 300, 90, 150, 50, "abc → dong", (20, 50, 30), OK)
    d.text((300, 160), "request.user = dong", font=FS, fill=OK)
    fr.append(im)
    rows = [("1 독서", "dong"), ("7 걷기", "mom"), ("9 코딩", "dong")]
    for step in (0, 1):
        cap = ("3. Goal 전체 (owner 칸 있음)" if step == 0
               else "4. filter(owner=dong) → 내 것만")
        im, d = canvas("내 Goals만", cap)
        for i, (t, o) in enumerate(rows):
            mine = o == "dong"
            if step == 1 and not mine:
                box(d, 60, 60 + i * 56, 360, 44, t + "  · " + o + "  (숨김)", out=DIM, tc=DIM)
            else:
                col = (20, 50, 30) if step == 1 else BOX
                box(d, 60, 60 + i * 56, 360, 44, t + "  · owner=" + o, col, OK if step else ACC)
        fr.append(im)
    im, d = canvas("남의 번호로 접근", "5. /7/edit/ → pk=7 AND owner=dong 없음")
    box(d, 60, 80, 360, 50, "get(pk=7, owner=dong)", out=WARN)
    arrow(d, 240, 135, 240, 175, WARN)
    box(d, 160, 180, 160, 50, "404", (60, 30, 20), WARN, WARN)
    fr.append(im)
    save("day9-owner.gif", fr, 1800)


# 11) Day10: runserver (1 lane) vs gunicorn (workers)
def day10():
    fr = []
    reqs = ["요청1", "요청2", "요청3"]
    for k in range(4):
        cap = ["1. runserver: 코드 바뀌면 자동 재시작 (개발용)",
               "2. 워커 관리·장애 복구 없음 → 운영엔 X",
               "3. gunicorn: 워커 여러 개가 나눠 처리",
               "4. 앞에 HTTPS 프록시 → gunicorn → Django"][k]
        im, d = canvas("개발 서버 vs 운영 서버", cap)
        if k < 2:
            box(d, 300, 110, 150, 60, "runserver", out=WARN)
            n = 1 if k == 0 else 3
            for i in range(n):
                box(d, 30 + i * 85, 115, 75, 50, reqs[i], out=ACC)
            arrow(d, 30 + n * 85 - 5, 140, 295, 140, WARN)
        elif k == 2:
            for i in range(3):
                box(d, 30, 60 + i * 62, 90, 46, reqs[i], out=ACC)
                arrow(d, 125, 83 + i * 62, 285, 83 + i * 62, OK)
                box(d, 290, 60 + i * 62, 160, 46, "워커 %d" % (i + 1),
                    (20, 50, 30), OK)
        else:
            box(d, 14, 110, 100, 56, "브라우저", out=ACC)
            arrow(d, 116, 138, 150, 138)
            box(d, 152, 110, 110, 56, "HTTPS", out=ACC, f=FS)
            arrow(d, 264, 138, 298, 138)
            box(d, 300, 80, 166, 46, "gunicorn", (20, 50, 30), OK)
            box(d, 300, 150, 166, 46, "Django 앱", out=ACC)
            arrow(d, 383, 128, 383, 148, OK)
        fr.append(im)
    save("day10-deploy.gif", fr, 1800)

# 12) Day11: 요청 생명주기 (양파 미들웨어)
def day11():
    fr = []
    steps = [
        ("1. gunicorn이 HTTP를 받아 WSGI로 넘김", 0),
        ("2. 미들웨어를 위에서 아래로 통과 (요청)", 1),
        ("3. URLconf가 경로 → 뷰를 고름", 2),
        ("4. 뷰가 ORM·템플릿으로 응답을 만듦", 3),
        ("5. 응답은 미들웨어를 거꾸로 통과", 4),
    ]
    names = ["gunicorn (WSGI)", "Security · Session",
             "Csrf · Auth", "urls.py", "views.goal_list"]
    for cap, k in steps:
        im, d = canvas("요청 하나의 여행", cap)
        for i, n in enumerate(names):
            y = 46 + i * 42
            on = (i <= k) if k < 4 else (i < 3)
            col = (20, 50, 30) if on else BOX
            out = OK if on else DIM
            if k == 4 and i >= 3:
                col, out = (31, 58, 95), ACC
            box(d, 90, y, 300, 34, n, col, out, f=FS)
        if k < 4:
            arrow(d, 60, 50, 60, 60 + k * 42 + 20, ACC)
        else:
            arrow(d, 420, 60 + 4 * 42, 420, 56, WARN)
            d.text((396, 30), "응답", font=FS, fill=WARN)
        fr.append(im)
    save("day11-lifecycle.gif", fr, 1800)

# 13) Day12: FK(체크인) vs M2M(태그 + 중간 테이블)
def day12():
    fr = []
    cap = ["1. Goal 하나 = 행 하나", "2. FK: 체크인 여러 개가 goal_id로 가리킴",
           "3. M2M: 태그는 여러 Goal에 붙을 수 있음",
           "4. Django가 중간 테이블(goal_tags)을 만듦"]
    for k in range(4):
        im, d = canvas("모델 관계", cap[k])
        box(d, 170, 50, 140, 40, "Goal 1 · 독서", (20, 50, 30), OK, f=FS)
        if k == 1:
            for i, t in enumerate(["10/21 +2", "10/22 +1", "10/23 +3"]):
                y = 120 + i * 42
                box(d, 20, y, 170, 34, "CheckIn " + t, out=ACC, f=FS)
                arrow(d, 190, y + 17, 240, 92, ACC)
            d.text((260, 160), "goal_id = 1", font=FS, fill=ACC)
        if k >= 2:
            box(d, 330, 50, 140, 40, "Goal 2 · 걷기", (20, 50, 30), OK, f=FS)
            tags = ["#건강", "#습관"]
            for i, t in enumerate(tags):
                box(d, 120 + i * 160, 190, 120, 36, t, out=WARN, f=FS)
            if k == 2:
                arrow(d, 220, 92, 180, 188, WARN)
                arrow(d, 240, 92, 330, 188, WARN)
                arrow(d, 400, 92, 350, 188, WARN)
            else:
                box(d, 120, 110, 280, 64,
                    "goal_tags: (1,#습관) (2,#건강) (2,#습관)",
                    (31, 58, 95), ACC, f=FS)
                arrow(d, 260, 176, 260, 188, ACC)
        fr.append(im)
    save("day12-relations.gif", fr, 1900)

# 14) Day13: 마이그레이션 그래프 · 충돌 · merge
def day13():
    fr = []
    cap = ["1. 마이그레이션은 앞 파일을 가리키는 사슬",
           "2. 나: 0005_checkin_note 추가",
           "3. 동료도 0004 뒤에 0005_goal_color 추가",
           "4. 잎이 2개 → migrate가 멈춤 (충돌)",
           "5. makemigrations --merge 로 합침"]
    for k in range(5):
        im, d = canvas("마이그레이션 그래프", cap[k])
        box(d, 20, 120, 90, 40, "0003", f=FS)
        box(d, 130, 120, 90, 40, "0004", (20, 50, 30), OK, f=FS)
        arrow(d, 110, 140, 128, 140, ACC)
        if k >= 1:
            box(d, 236, 60, 146, 40, "0005_checkin_note", out=ACC, f=FS)
            arrow(d, 220, 132, 234, 82, ACC)
        if k >= 2:
            box(d, 236, 180, 146, 40, "0005_goal_color", out=WARN, f=FS)
            arrow(d, 220, 148, 234, 198, WARN)
        if k == 3:
            d.text((392, 128), "잎 2개!", font=FS, fill=WARN)
        if k == 4:
            box(d, 388, 120, 86, 40, "0006_merge", (31, 58, 95), ACC, f=FS)
            arrow(d, 382, 82, 420, 118, ACC)
            arrow(d, 382, 198, 420, 162, ACC)
        fr.append(im)
    save("day13-merge.gif", fr, 1800)

# 15) Day14: aggregate vs annotate
def day14():
    fr = []
    cap = ["1. 체크인 행들 (goal_id, amount)",
           "2. annotate: Goal별로 묶어 행마다 합계 칸",
           "3. aggregate: 전체를 dict 한 개로",
           "4. 쿼리는 둘 다 1번 (N+1 없음)"]
    rows = [("1", "+2"), ("1", "+3"), ("2", "+5")]
    for k in range(4):
        im, d = canvas("aggregate vs annotate", cap[k])
        for i, (g, a) in enumerate(rows):
            col = OK if g == "1" else WARN
            box(d, 20, 60 + i * 44, 130, 36, "goal " + g + "  " + a,
                out=col, f=FS)
        if k in (1, 3):
            box(d, 210, 70, 120, 36, "Goal 1 · 5", (20, 50, 30), OK, f=FS)
            box(d, 210, 140, 120, 36, "Goal 2 · 5", (60, 40, 20), WARN, f=FS)
            arrow(d, 150, 90, 206, 88, OK)
            arrow(d, 150, 168, 206, 158, WARN)
        if k in (2, 3):
            box(d, 350, 105, 116, 40, "{s: 10}", (31, 58, 95), ACC, f=FS)
            arrow(d, 150, 130, 346, 125, ACC)
        if k == 3:
            d.text((210, 200), "SQL 1번 · GROUP BY", font=FS, fill=ACC)
        fr.append(im)
    save("day14-annotate.gif", fr, 1800)

# 16) Day15: CBV 요청 흐름
def day15():
    fr = []
    steps = [("GET /", "1. URL이 as_view()가 만든 함수를 부름"),
             ("dispatch()", "2. dispatch: 메서드 보고 갈 곳 결정"),
             ("get()", "3. GET이면 get() 실행"),
             ("get_queryset()", "4. 내 것만: 여기를 오버라이드"),
             ("get_context_data()", "5. 템플릿 변수 채우기"),
             ("render", "6. goal_list.html 렌더 → 응답")]
    for k in range(len(steps)):
        im, d = canvas("ListView 안에서 일어나는 일", steps[k][1])
        for i, (t, _) in enumerate(steps):
            col = (31, 58, 95) if i == k else BOX
            out = ACC if i == k else (OK if i < k else DIM)
            x = 30 + (i % 2) * 220
            y = 52 + (i // 2) * 66
            box(d, x, y, 200, 44, t, col, out, f=FS)
        fr.append(im)
    save("day15-cbv-flow.gif", fr, 1600)

def day16():
    fr = []
    steps = [(0, "1. 뷰가 자기 값만 줌: goals"),
             (1, "2. 프로세서 1: user (auth)"),
             (2, "3. 프로세서 2: week_checkins"),
             (3, "4. 합쳐진 컨텍스트로 렌더"),
             (4, "5. 어느 페이지든 헤더에 숫자")]
    rows = [("goals = [...]", ACC), ("user = 동", OK),
            ("week_checkins = 7", WARN)]
    for k, cap in steps:
        im, d = canvas("컨텍스트 프로세서가 하는 일", cap)
        box(d, 20, 60, 130, 40, "goal_list 뷰", out=ACC, f=FS)
        box(d, 20, 120, 130, 40, "auth 프로세서", out=OK, f=FS)
        box(d, 20, 180, 130, 40, "week 프로세서", out=WARN, f=FS)
        d.rounded_rectangle((180, 56, 330, 232), 8, fill=BOX,
                            outline=DIM, width=2)
        d.text((192, 62), "context", font=FS, fill=DIM)
        for i in range(min(k + 1, 3)):
            t, c = rows[i]
            d.text((192, 92 + i * 40), t, font=FS, fill=c)
            arrow(d, 152, 80 + i * 60, 178, 98 + i * 40, c)
        if k >= 3:
            arrow(d, 332, 144, 352, 144)
            for j, pg in enumerate(["목록", "추가", "수정"]):
                y = 64 + j * 58
                out = WARN if k >= 4 else DIM
                d.rounded_rectangle((352, y, 474, y + 48), 6,
                                    fill=BOX, outline=out, width=2)
                d.text((360, y + 4), pg + " 페이지", font=FS, fill=FG)
                if k >= 4:
                    d.text((360, y + 24), "이번 주 체크인 7", font=FS,
                           fill=WARN)
        fr.append(im)
    save("day16-context.gif", fr, 1700)

def day17():
    fr = []
    st = [("① to_python", '"20" → 20', ACC),
          ("② validate·validators", "필수·최소값", ACC),
          ("③ clean_<필드>", "마감일 ≥ 오늘", OK),
          ("④ clean()", "done ≤ target", WARN),
          ("⑤ 모델 full_clean", "unique·제약", (200, 120, 255))]
    caps = ["1. 문자열을 타입으로 변환", "2. 기본 규칙 검사",
            "3. 내가 쓴 필드별 검사", "4. 여러 필드를 함께 검사",
            "5. ModelForm: 모델 규칙까지", "실패 칸은 cleaned_data에 없음"]
    for k, cap in enumerate(caps):
        im, d = canvas("is_valid() 검증 순서", cap)
        for i, (t, sub, c) in enumerate(st):
            y = 46 + i * 44
            on = i <= k
            box(d, 20, y, 220, 36, t, out=c if on else DIM,
                tc=FG if on else DIM, f=FS)
            if on:
                d.text((256, y + 8), sub, font=FS, fill=c)
            if i < 4:
                arrow(d, 130, y + 36, 130, y + 44, c if i < k else DIM)
        if k == 5:
            d.rounded_rectangle((250, 130, 470, 220), 6, fill=BOX,
                                outline=WARN, width=2)
            d.text((260, 138), "target='abc' → ① 실패", font=FS, fill=WARN)
            d.text((260, 164), "clean(): data.get('target')", font=FS, fill=FG)
            d.text((260, 190), "→ None 이면 건너뛰기", font=FS, fill=OK)
        fr.append(im)
    save("day17-pipeline.gif", fr, 1600)

def day18():
    fr = []
    caps = ["1. 로그인 성공 → login(request, user)",
            "2. 서버 DB에 세션 행 저장",
            "3. 브라우저엔 열쇠(sessionid)만",
            "4. 다음 요청: 쿠키로 세션 찾기",
            "5. request.user 복원 (필요할 때)"]
    for k, cap in enumerate(caps):
        im, d = canvas("세션 로그인은 이렇게 돈다", cap)
        on = lambda i: i <= k
        box(d, 14, 60, 130, 44, "브라우저", out=ACC if on(0) else DIM, f=FS)
        box(d, 330, 60, 136, 44, "Django", out=ACC if on(0) else DIM, f=FS)
        box(d, 330, 170, 136, 44, "django_session", out=OK if on(1) else DIM,
            tc=FG if on(1) else DIM, f=FS)
        if k == 0:
            arrow(d, 146, 74, 326, 74)
            d.text((160, 48), "POST /login", font=FS, fill=ACC)
        if on(1):
            arrow(d, 398, 106, 398, 166, OK)
            d.text((150, 138), "a1b2… → {_auth_user_id: 7}", font=FS,
                   fill=OK if k == 1 else DIM)
        if k >= 2:
            arrow(d, 326, 92, 146, 92, WARN)
            d.text((150, 112), "Set-Cookie: sessionid=a1b2…", font=FS,
                   fill=WARN if k == 2 else DIM)
        if k >= 3:
            box(d, 14, 170, 130, 44, "쿠키 a1b2…", out=WARN, f=FS)
            arrow(d, 146, 66, 326, 66, ACC)
            d.text((160, 40), "GET / (쿠키 동봉)", font=FS, fill=ACC)
        if k == 4:
            d.text((180, 226), "request.user = User(id=7)", font=FS, fill=OK)
        fr.append(im)
    save("day18-session.gif", fr, 1700)

def day19():
    fr = []
    st = [("① is_staff·is_active?", "아니면 로그인 화면", WARN),
          ("② has_view_permission", "없으면 메뉴 숨김", WARN),
          ("③ get_queryset()", "내 목표만 filter", ACC),
          ("④ 검색·필터 적용", "search_fields·list_filter", ACC),
          ("⑤ list_display 렌더", "칸마다 속성/메서드", OK)]
    caps = ["1. 직원 계정인지 확인", "2. 모델 보기 권한 확인",
            "3. 보이는 행 자체를 줄이기", "4. 검색어·필터로 좁히기",
            "5. 칸을 채워 표 그리기", "액션도 ②처럼 권한으로 노출 제한"]
    for k, cap in enumerate(caps):
        im, d = canvas("/admin/goals/goal/ 요청 흐름", cap)
        for i, (t, sub, c) in enumerate(st):
            y = 46 + i * 44
            on = i <= k
            box(d, 14, y, 226, 36, t, out=c if on else DIM,
                tc=FG if on else DIM, f=FS)
            if on:
                d.text((250, y + 8), sub, font=FS, fill=c)
            if i < 4:
                arrow(d, 127, y + 36, 127, y + 44, c if i < k else DIM)
        fr.append(im)
    save("day19-admin.gif", fr, 1600)

def day20():
    fr = []
    layers = ["Timing", "Session", "Auth"]
    seq = [(0, "in"), (1, "in"), (2, "in"), (3, "view"),
           (2, "out"), (1, "out"), (0, "out")]
    caps = ["1. Timing: 시작 시각 기록", "2. Session: 쿠키로 세션 찾기",
            "3. Auth: request.user 붙이기", "4. 뷰 실행 → 응답 생성",
            "5. Auth 나오는 길", "6. Session: 쿠키 저장",
            "7. Timing: X-Elapsed-ms 헤더"]
    for (k, way), cap in zip(seq, caps):
        im, d = canvas("미들웨어 = 양파 껍질", cap)
        cx, cy = 240, 150
        for i, name in enumerate(layers):
            r = 110 - i * 30
            col = (OK if way == "out" else ACC) if i == k else DIM
            d.ellipse((cx - r * 1.9, cy - r, cx + r * 1.9, cy + r),
                      outline=col, width=3)
            d.text((cx - r * 1.9 + 8, cy - 10), name, font=FS, fill=col)
        vc = WARN if way == "view" else DIM
        box(d, cx - 30, cy - 18, 60, 36, "뷰", out=vc, tc=FG if way == "view" else DIM, f=FS)
        d.text((14, 40), "들어감 ↓" if way == "in" else ("나옴 ↑" if way == "out" else ""),
               font=FS, fill=ACC if way == "in" else OK)
        fr.append(im)
    save("day20-onion.gif", fr, 1500)

def day21():
    fr = []
    st = [("JSON 입력", "{title, tags:[\"취미\"]}", DIM),
          ("① 필드 검사", "타입·max_length", ACC),
          ("② validate_title()", "공백 제거", ACC),
          ("③ validate()", "deadline·clean", WARN),
          ("save() → Goal", "DB 저장", OK),
          (".data → JSON", "tags·checkins 펼침", OK)]
    caps = ["1. 믿을 수 없는 입력이 들어옴", "2. 필드마다 타입·길이 검사",
            "3. 필드별 규칙 (실패 시 ③ 생략)", "4. 여러 필드를 함께 검사",
            "5. validated_data로 저장", "6. 응답은 중첩으로 펼쳐서"]
    for k, cap in enumerate(caps):
        im, d = canvas("Serializer: 들어오고 나가는 길", cap)
        for i, (t, sub, c) in enumerate(st):
            y = 42 + i * 37
            on = i <= k
            box(d, 14, y, 210, 30, t, out=c if on else DIM,
                tc=FG if on else DIM, f=FS)
            if on:
                d.text((236, y + 5), sub, font=FS, fill=c)
        fr.append(im)
    save("day21-serializer.gif", fr, 1600)

def day22():
    fr = []
    reqs = [("GET /goals/", "list"), ("POST /goals/", "create"),
            ("GET /goals/1/", "retrieve"), ("PATCH /goals/1/", "partial_update"),
            ("DELETE /goals/1/", "destroy"), ("POST /goals/1/checkin/", "checkin")]
    caps = ["1. GET 목록 → list", "2. POST 목록 → create",
            "3. GET 상세 → retrieve", "4. PATCH 상세 → partial_update",
            "5. DELETE 상세 → destroy", "6. @action → checkin"]
    for k, cap in enumerate(caps):
        im, d = canvas("Router: URL → ViewSet 동작", cap)
        box(d, 196, 112, 88, 40, "Router", out=ACC, tc=ACC, f=FS)
        for i, (u, a) in enumerate(reqs):
            y = 46 + i * 34
            on = i == k
            c = (WARN if i == 5 else ACC) if on else DIM
            d.text((10, y + 4), u, font=FS, fill=FG if on else DIM)
            box(d, 300, y, 170, 28, a, out=OK if on else DIM,
                tc=FG if on else DIM, f=FS)
            if on:
                arrow(d, 160, y + 14, 196, 132, c)
                arrow(d, 284, 132, 300, y + 14, OK)
        fr.append(im)
    save("day22-router.gif", fr, 1500)

def day23():
    fr = []
    parts = [("헤더", "HS256"), ("페이로드", "user_id:7"),
             ("서명", "HMAC(키)")]
    caps = ["1. 토큰 = 헤더.페이로드.서명",
            "2. 페이로드는 Base64 · 누구나 읽음",
            "3. 서버가 비밀키로 서명을 다시 계산",
            "4. 같으면 통과 → request.user",
            "5. user_id:1로 위조 → 서명 불일치",
            "6. 401 거부 · 키 없이는 못 만듦"]
    for k, cap in enumerate(caps):
        im, d = canvas("JWT: 서명으로 검증하기", cap)
        bad = k >= 4
        for i, (t, sub) in enumerate(parts):
            x = 14 + i * 156
            c = ACC if i < 2 else WARN
            if i == 1 and bad:
                sub, c = "user_id:1", WARN
            box(d, x, 60, 140, 34, t, out=c, f=FS)
            d.text((x + 8, 100), sub, font=FS,
                   fill=FG if k >= 1 else DIM)
        if k >= 2:
            box(d, 14, 150, 296, 40, "서버: HMAC(헤더.페이로드, 키)",
                out=ACC, f=FS)
            arrow(d, 162, 125, 162, 148)
        if k >= 3:
            col = WARN if bad else OK
            txt = "불일치 → 401" if bad else "일치 → 통과"
            box(d, 330, 150, 136, 40, txt, out=col, tc=col, f=FS)
            arrow(d, 310, 170, 328, 170, col)
        fr.append(im)
    save("day23-jwt.gif", fr, 1600)

def day24():
    fr = []
    st = ["인증", "권한", "스로틀", "필터", "페이지"]
    caps = ["1. 요청 도착 · 먼저 인증(누구?)",
            "2. 권한: 해도 돼? 아니면 403",
            "3. 스로틀: 너무 잦으면 429",
            "4. 필터: 내 목표 중 조건에 맞는 것",
            "5. 페이지: 20개씩 잘라서 응답",
            "6. 200 OK · count/next/results"]
    for k, cap in enumerate(caps):
        im, d = canvas("DRF 요청 처리 순서", cap)
        for i, t in enumerate(st):
            x = 10 + i * 94
            on = i == k
            c = (OK if i < k or k == 5 else
                 (ACC if on else DIM))
            box(d, x, 100, 82, 46, t, out=c,
                tc=FG if (on or i < k or k == 5)
                else DIM, f=FS)
            if i < 4:
                arrow(d, x + 82, 123, x + 94, 123,
                      OK if i < k else DIM)
        errs = {1: "403 Forbidden", 2: "429 Too Many"}
        if k in errs:
            x = 10 + k * 94
            arrow(d, x + 41, 148, x + 41, 190, WARN)
            box(d, x - 20, 192, 122, 32, errs[k],
                out=WARN, tc=WARN, f=FS)
        if k == 5:
            box(d, 110, 180, 260, 40,
                "{count, next, results:[...]}",
                out=OK, tc=OK, f=FS)
        fr.append(im)
    save("day24-pipeline.gif", fr, 1500)

def day25():
    fr = []
    caps = ["1. v2에서 title → name 으로 바꿈",
            "2. 버전 없이 옛 앱 → 필드 없음 · 깨짐",
            "3. URL로 버전 나눔: /v1 · /v2",
            "4. 옛 앱 → /api/v1/goals/ → title",
            "5. 새 앱 → /api/v2/goals/ → name",
            "6. 둘 다 200 · 계약이 버전마다 고정"]
    for k, cap in enumerate(caps):
        im, d = canvas("API 버저닝: 옛 클라 지키기", cap)
        # clients
        box(d, 14, 55, 100, 36, "옛 앱", out=ACC if k in (1, 3, 5) else DIM,
            tc=FG if k in (1, 3, 5) else DIM, f=FS)
        box(d, 14, 145, 100, 36, "새 앱", out=WARN if k in (0, 4, 5) else DIM,
            tc=FG if k in (0, 4, 5) else DIM, f=FS)
        if k == 0:
            box(d, 160, 90, 280, 50, "breaking: title → name",
                out=WARN, tc=WARN, f=FS)
        elif k == 1:
            arrow(d, 114, 73, 170, 100, WARN)
            box(d, 170, 70, 160, 40, "/api/goals/", out=WARN, f=FS)
            box(d, 350, 70, 116, 40, '{"name":…}', out=WARN, tc=WARN, f=FS)
            d.text((170, 130), "옛 앱은 title 기대 → 깨짐", font=FS, fill=WARN)
        elif k == 2:
            box(d, 170, 55, 140, 40, "/api/v1/", out=ACC, f=FS)
            box(d, 170, 145, 140, 40, "/api/v2/", out=WARN, f=FS)
            d.text((330, 70), "옛 계약", font=FS, fill=ACC)
            d.text((330, 160), "새 계약", font=FS, fill=WARN)
        elif k == 3:
            arrow(d, 114, 73, 170, 75, ACC)
            box(d, 170, 55, 150, 40, "/api/v1/goals/", out=ACC, f=FS)
            box(d, 340, 55, 126, 40, '{"title":…}', out=OK, tc=OK, f=FS)
        elif k == 4:
            arrow(d, 114, 163, 170, 165, WARN)
            box(d, 170, 145, 150, 40, "/api/v2/goals/", out=WARN, f=FS)
            box(d, 340, 145, 126, 40, '{"name":…}', out=OK, tc=OK, f=FS)
        else:
            arrow(d, 114, 73, 170, 75, ACC)
            arrow(d, 114, 163, 170, 165, WARN)
            box(d, 170, 55, 150, 40, "/api/v1/goals/", out=ACC, f=FS)
            box(d, 340, 55, 126, 40, "200 title", out=OK, tc=OK, f=FS)
            box(d, 170, 145, 150, 40, "/api/v2/goals/", out=WARN, f=FS)
            box(d, 340, 145, 126, 40, "200 name", out=OK, tc=OK, f=FS)
        fr.append(im)
    save("day25-versioning.gif", fr, 1500)


def day26():
    fr = []
    caps = [
        "1. Goals 목록 쿼리 1번",
        "2. 루프에서 g.owner 접근…",
        "3. 목표 20개 → 쿼리 21번!",
        "4. FK는 JOIN 한 방",
        "5. M2M·역FK는 IN 추가 1번",
        "6. get_queryset에 미리 올리기",
    ]
    # 1
    im, d = canvas("N+1 문제", caps[0])
    box(d, 40, 70, 120, 40, "View", out=ACC)
    box(d, 300, 70, 120, 40, "DB", out=DIM)
    arrow(d, 160, 90, 295, 90, ACC)
    box(d, 160, 140, 200, 40, "SELECT goals ×1", out=OK, tc=OK)
    fr.append(im)
    # 2
    im, d = canvas("N+1 문제", caps[1])
    box(d, 40, 70, 120, 40, "View", out=ACC)
    box(d, 300, 70, 120, 40, "DB", out=WARN)
    for i in range(3):
        y = 130 + i * 36
        arrow(d, 160, 90, 295, y + 15, WARN)
        box(d, 300, y, 150, 28, f"SELECT user #{i+1}",
            out=WARN, tc=WARN, f=FS)
    fr.append(im)
    # 3
    im, d = canvas("N+1 문제", caps[2])
    box(d, 90, 90, 300, 80, "1 + N = 21 queries",
        out=WARN, tc=WARN, f=FT)
    d.text((120, 190), "데이터가 늘수록 선형으로 느려짐",
           font=FS, fill=WARN)
    fr.append(im)
    # 4
    im, d = canvas("select_related", caps[3])
    box(d, 40, 70, 120, 40, "View", out=ACC)
    box(d, 300, 70, 120, 40, "DB", out=OK)
    arrow(d, 160, 90, 295, 90, OK)
    box(d, 100, 140, 280, 44, "SELECT goals JOIN users",
        out=OK, tc=OK, f=FS)
    d.text((130, 200), "owner 접근 → 추가 쿼리 0",
           font=FS, fill=OK)
    fr.append(im)
    # 5
    im, d = canvas("prefetch_related", caps[4])
    box(d, 20, 60, 100, 36, "goals", out=ACC, f=FS)
    box(d, 190, 60, 100, 36, "tags IN", out=OK, f=FS)
    box(d, 360, 60, 100, 36, "checkins", out=OK, f=FS)
    arrow(d, 120, 78, 185, 78, OK)
    arrow(d, 290, 78, 355, 78, OK)
    box(d, 80, 140, 320, 50, "총 쿼리 ≈ 3번", out=OK, tc=OK, f=FT)
    d.text((90, 210), "파이썬에서 goal_id로 매칭",
           font=FS, fill=DIM)
    fr.append(im)
    # 6
    im, d = canvas("Goals API", caps[5])
    box(d, 40, 70, 400, 50, 'select_related("owner")',
        out=ACC, f=FS)
    box(d, 40, 140, 400, 50,
        'prefetch_related("tags","checkins")',
        out=OK, f=FS)
    d.text((100, 210), "중첩 응답도 가볍게", font=F, fill=OK)
    fr.append(im)
    save("day26-nplus1.gif", fr, 1450)


def day28():
    fr = []
    caps = [
        "1. atomic 블록 시작 (BEGIN)",
        "2. CheckIn INSERT 성공",
        "3. streak UPDATE 중 에러!",
        "4. ROLLBACK: 둘 다 없던 일",
        "5. 둘 다 성공하면 COMMIT",
    ]
    def base(i, ci, up, end):
        im, d = canvas("transaction.atomic()", caps[i])
        d.rounded_rectangle((20, 50, 460, 250), 8,
                            outline=ACC, width=2)
        d.text((30, 56), "with transaction.atomic():",
               font=FS, fill=ACC)
        box(d, 40, 90, 180, 44, ci[0], out=ci[1], tc=ci[1], f=FS)
        box(d, 260, 90, 180, 44, up[0], out=up[1], tc=up[1], f=FS)
        if end:
            box(d, 110, 170, 260, 50, end[0], out=end[1],
                tc=end[1], f=FT)
        return im
    fr.append(base(0, ("CheckIn 저장", DIM),
                   ("streak +1", DIM), ("BEGIN", ACC)))
    fr.append(base(1, ("CheckIn 저장 ✓", OK),
                   ("streak +1", DIM), None))
    fr.append(base(2, ("CheckIn 저장 ✓", OK),
                   ("streak +1 실패", WARN), ("예외 발생", WARN)))
    fr.append(base(3, ("CheckIn 취소", WARN),
                   ("streak 그대로", WARN), ("ROLLBACK", WARN)))
    fr.append(base(4, ("CheckIn 저장 ✓", OK),
                   ("streak +1 ✓", OK), ("COMMIT", OK)))
    save("day28-atomic.gif", fr, 1500)

def day29():
    fr = []
    caps = [
        "1. 요청1이 Goal A를 잠금",
        "2. 요청2가 Goal B를 잠금",
        "3. 요청1은 B를, 요청2는 A를 기다림",
        "4. 고리 발견! DB가 요청2를 롤백",
        "5. 해결: 둘 다 id 순(A→B)으로 잠그기",
    ]
    def base(i):
        im, d = canvas("데드락 (deadlock)", caps[i])
        return im, d
    def scene(i, a_out, b_out, w1=None, w2=None, t2=WARN):
        im, d = base(i)
        box(d, 30, 70, 110, 44, "요청 1", out=ACC, tc=ACC)
        box(d, 30, 170, 110, 44, "요청 2", out=t2, tc=t2)
        box(d, 330, 70, 120, 44, "Goal A", out=a_out, tc=a_out)
        box(d, 330, 170, 120, 44, "Goal B", out=b_out, tc=b_out)
        for (x1, y1, x2, y2, c) in (w1 or []) + (w2 or []):
            arrow(d, x1, y1, x2, y2, c)
        return im
    fr.append(scene(0, ACC, DIM, [(140, 92, 325, 92, ACC)]))
    fr.append(scene(1, ACC, WARN, [(140, 92, 325, 92, ACC)],
                    [(140, 192, 325, 192, WARN)]))
    fr.append(scene(2, ACC, WARN,
                    [(140, 92, 325, 92, ACC),
                     (140, 100, 325, 185, ACC)],
                    [(140, 192, 325, 192, WARN),
                     (140, 185, 325, 100, WARN)]))
    fr.append(scene(3, ACC, ACC,
                    [(140, 92, 325, 92, ACC),
                     (140, 100, 325, 185, ACC)], None, DIM))
    fr.append(scene(4, OK, OK,
                    [(140, 92, 325, 92, OK),
                     (140, 100, 325, 185, OK)],
                    [(140, 185, 325, 100, DIM)], DIM))
    save("day29-deadlock.gif", fr, 1600)


def day30():
    fr = []
    caps = [
        "1. save() 루프: 1개마다 INSERT 1번",
        "2. 1000개 → 왕복 1000번",
        "3. bulk_create: 묶어서 보냄",
        "4. batch_size=500 → 왕복 2번",
    ]
    im, d = canvas("save() in loop", caps[0])
    box(d, 30, 110, 110, 44, "Python", out=ACC, tc=ACC)
    box(d, 340, 110, 110, 44, "DB", out=DIM)
    arrow(d, 140, 125, 335, 125, WARN)
    arrow(d, 335, 142, 140, 142, DIM)
    d.text((180, 160), "INSERT 1행", font=FS, fill=WARN)
    fr.append(im)
    im, d = canvas("save() in loop", caps[1])
    box(d, 30, 110, 110, 44, "Python", out=ACC, tc=ACC)
    box(d, 340, 110, 110, 44, "DB", out=WARN, tc=WARN)
    for i in range(6):
        y = 70 + i * 22
        arrow(d, 140, y, 335, y + 8, WARN)
    d.text((170, 210), "× 1000 (네트워크 왕복)",
           font=F, fill=WARN)
    fr.append(im)
    im, d = canvas("bulk_create", caps[2])
    box(d, 30, 110, 110, 44, "Python", out=ACC, tc=ACC)
    box(d, 340, 110, 110, 44, "DB", out=OK, tc=OK)
    arrow(d, 140, 132, 335, 132, OK)
    box(d, 150, 70, 180, 34, "INSERT ... VALUES", out=OK,
        tc=OK, f=FS)
    d.text((165, 165), "(..),(..),(..) ×1000", font=FS, fill=OK)
    fr.append(im)
    im, d = canvas("bulk_create(batch_size=500)", caps[3])
    box(d, 30, 110, 110, 44, "Python", out=ACC, tc=ACC)
    box(d, 340, 110, 110, 44, "DB", out=OK, tc=OK)
    arrow(d, 140, 115, 335, 115, OK)
    arrow(d, 140, 150, 335, 150, OK)
    box(d, 120, 190, 240, 40, "1000번 → 2번", out=OK, tc=OK,
        f=FT)
    fr.append(im)
    save("day30-bulk.gif", fr, 1500)


def day31():
    fr = []
    caps = [
        "1. test_a 시작: BEGIN (트랜잭션 열기)",
        "2. Goal '독서' 생성 → count == 1 통과",
        "3. test_a 끝: ROLLBACK → 흔적 없음",
        "4. test_b 시작: 다시 빈 DB에서 출발",
    ]
    def scene(i, test, rows, state, col):
        im, d = canvas("pytest-django 테스트 격리", caps[i])
        box(d, 24, 70, 150, 44, test, out=ACC, tc=ACC)
        box(d, 24, 140, 150, 40, state, out=col, tc=col, f=FS)
        d.rounded_rectangle((260, 60, 456, 230), 8,
                            outline=DIM, width=2, fill=BOX)
        d.text((272, 66), "테스트 DB · goal", font=FS, fill=DIM)
        for j, r in enumerate(rows):
            box(d, 276, 100 + j * 44, 164, 36, r, out=OK, tc=OK,
                f=FS)
        if not rows:
            d.text((318, 140), "(비어 있음)", font=FS, fill=DIM)
        arrow(d, 174, 92, 255, 120, col)
        return im
    fr.append(scene(0, "test_a", [], "BEGIN", ACC))
    fr.append(scene(1, "test_a", ["Goal: 독서"], "INSERT", OK))
    fr.append(scene(2, "test_a", [], "ROLLBACK", WARN))
    fr.append(scene(3, "test_b", [], "BEGIN", ACC))
    save("day31-rollback.gif", fr, 1600)


def day32():
    fr = []
    caps = [
        "1. test_my_goal(goal) — 인자 이름을 본다",
        "2. goal fixture는 user가 필요 → user 먼저",
        "3. user 만들고 → goal 만들기",
        "4. 완성된 goal을 테스트 인자로 주입",
        "5. 테스트 끝: yield 뒤 정리 → 롤백",
    ]
    def scene(i, on):
        im, d = canvas("fixture 의존성 주입", caps[i])
        def c(k):
            return OK if k in on else DIM
        box(d, 20, 60, 140, 40, "user", out=c("u"), tc=c("u"))
        box(d, 20, 140, 140, 40, "goal(user)",
            out=c("g"), tc=c("g"))
        box(d, 270, 100, 190, 44, "test_my_goal(goal)",
            out=ACC if "t" in on else DIM,
            tc=ACC if "t" in on else DIM, f=FS)
        if "a1" in on:
            arrow(d, 90, 100, 90, 135, OK)
        if "a2" in on:
            arrow(d, 160, 160, 265, 125, OK)
        if "x" in on:
            box(d, 270, 175, 190, 36, "정리 · ROLLBACK",
                out=WARN, tc=WARN, f=FS)
        return im
    fr.append(scene(0, {"t"}))
    fr.append(scene(1, {"t", "a1"}))
    fr.append(scene(2, {"t", "u", "g", "a1"}))
    fr.append(scene(3, {"t", "u", "g", "a1", "a2"}))
    fr.append(scene(4, {"t", "x"}))
    save("day32-fixture.gif", fr, 1600)


def day33():
    fr = []
    caps = [
        "1. notify.send_push = 진짜 함수",
        "2. views가 from-import → 이름표 하나 더",
        "3. patch(notify.send_push): views는 그대로",
        "4. patch(views.send_push): 쓰는 곳을 바꿈",
        "5. 체크인 → 가짜 호출, 기록만 남음",
    ]
    def scene(i, vlink, nfake, vfake, call=False):
        im, d = canvas("patch는 '쓰는 곳'을 바꾼다", caps[i])
        box(d, 300, 110, 160, 46, "진짜 send_push",
            out=WARN, tc=WARN)
        box(d, 300, 190, 160, 40, "Mock (가짜)",
            out=OK if (nfake or vfake) else DIM,
            tc=OK if (nfake or vfake) else DIM)
        box(d, 20, 70, 170, 40, "notify.send_push")
        if vlink:
            box(d, 20, 170, 170, 40, "views.send_push",
                out=ACC, tc=ACC)
        if nfake:
            arrow(d, 190, 90, 295, 205, OK)
        else:
            arrow(d, 190, 90, 295, 125, WARN)
        if vlink:
            if vfake:
                arrow(d, 190, 195, 295, 210, OK)
            else:
                arrow(d, 190, 185, 295, 140, WARN)
        if call:
            d.text((300, 238), "call_count = 1",
                   font=FS, fill=OK)
        return im
    fr.append(scene(0, False, False, False))
    fr.append(scene(1, True, False, False))
    fr.append(scene(2, True, True, False))
    fr.append(scene(3, True, False, True))
    fr.append(scene(4, True, False, True, True))
    save("day33-patch.gif", fr, 1700)

def day34():
    fr = []
    steps = ["git push", "checkout", "pip install",
             "pytest", "coverage"]
    caps = [
        "1. git push / PR 열기 → CI 시작",
        "2. 빈 서버에 코드 받기",
        "3. 의존성 설치 (requirements)",
        "4. pytest — 테스트 전부 실행",
        "5. 커버리지 80% 이상? → 초록불, 통과",
        "6. 하나라도 실패 → 빨간불, 머지 금지",
    ]
    def scene(i, fail=False):
        im, d = canvas("CI: push마다 자동 테스트", caps[i])
        for j, s in enumerate(steps):
            y = 50 + j * 40
            if fail and j == 3:
                o = WARN
            elif fail and j == 4:
                o = DIM
            elif j < i or (j == i and i < 5):
                o = OK if j < i else ACC
            else:
                o = OK if i == 4 and j == 4 else DIM
            box(d, 20, y, 170, 32, s, out=o, tc=o, f=FS)
            if j < 4:
                arrow(d, 105, y + 32, 105, y + 38, DIM)
        if i == 4:
            box(d, 260, 110, 190, 60, "main 머지 OK",
                out=OK, tc=OK)
        if fail:
            box(d, 260, 110, 190, 60, "머지 차단",
                out=WARN, tc=WARN)
        return im
    for i in range(5):
        fr.append(scene(i))
    fr.append(scene(5, fail=True))
    save("day34-ci.gif", fr, 1500)


def day35():
    fr = []
    RED, BLUE = (248, 81, 73), ACC
    st = [("Red", RED, "1. 실패하는 테스트를 먼저 쓴다",
           "assert streak([], 17) == 0", "FAIL"),
          ("Green", OK, "2. 통과할 만큼만 최소 구현",
           "return 0", "PASS"),
          ("Refactor", BLUE, "3. 초록 유지한 채 다듬기",
           "set() 으로 빠르게", "PASS"),
          ("Red", RED, "4. 다음 테스트 → 다시 빨강",
           "assert streak([17], 17) == 1", "FAIL")]
    pos = [(180, 50), (300, 150), (60, 150)]
    for i, (name, col, cap, line, res) in enumerate(st):
        im, d = canvas("TDD: Red → Green → Refactor", cap)
        k = i % 3
        for j, (nm, c) in enumerate([("Red", RED),
                ("Green", OK), ("Refactor", BLUE)]):
            x, y = pos[j]
            on = j == k
            box(d, x, y, 120, 44, nm, (40, 44, 52) if on else BOX,
                c if on else DIM, c if on else DIM)
        arrow(d, 300, 95, 340, 145, DIM)
        arrow(d, 295, 172, 185, 172, DIM)
        arrow(d, 110, 145, 175, 95, DIM)
        d.text((60, 215), line, font=FS, fill=FG)
        d.text((380, 215), res, font=F,
               fill=OK if res == "PASS" else RED)
        fr.append(im)
    save("day35-tdd.gif", fr, 1600)

def day36():
    fr = []
    caps = ["1. 요청: stats:7 주세요",
            "2. 캐시에 없음 → miss",
            "3. DB에서 집계 (느림)",
            "4. 결과를 캐시에 저장 (TTL 300초)",
            "5. 다음 요청: 캐시에 있음 → hit!",
            "6. 체크인 저장 → cache.delete → 다시 miss"]
    for i, cap in enumerate(caps):
        im, d = canvas("cache-aside: hit vs miss", cap)
        box(d, 20, 110, 90, 50, "요청", out=ACC if i in (0, 4) else DIM)
        c_out = WARN if i in (1, 5) else (OK if i in (3, 4) else DIM)
        box(d, 190, 60, 110, 50, "Redis", out=c_out)
        if i in (3, 4):
            d.text((205, 118), "stats:7 = {..}", font=FS, fill=OK)
        if i in (1, 5):
            d.text((215, 118), "없음 (miss)", font=FS, fill=WARN)
        box(d, 190, 175, 110, 50, "DB", out=WARN if i == 2 else DIM)
        if i in (0, 4):
            arrow(d, 110, 130, 185, 90)
        if i == 2:
            arrow(d, 110, 145, 185, 195, WARN)
            d.text((320, 190), "집계 300ms", font=FS, fill=WARN)
        if i == 3:
            arrow(d, 245, 175, 245, 115, OK)
        if i == 4:
            d.text((320, 75), "응답 2ms", font=F, fill=OK)
        if i == 5:
            box(d, 330, 120, 130, 40, "CheckIn 저장", out=WARN, tc=WARN, f=FS)
            arrow(d, 330, 130, 305, 100, WARN)
        fr.append(im)
    save("day36-cache.gif", fr, 1600)

def day37():
    fr = []
    caps = ["1. 뷰: 체크인 저장 + delay(ci.id)",
            "2. 메시지(JSON)가 Redis 큐에 쌓임",
            "3. 뷰는 바로 응답 (빠름!)",
            "4. 워커가 큐에서 꺼내 실행",
            "5. 메일 발송 완료 → ack → 큐에서 삭제"]
    for i, cap in enumerate(caps):
        im, d = canvas("Celery: 뷰 → 브로커 → 워커", cap)
        box(d, 14, 110, 100, 50, "Django 뷰", out=ACC if i in (0, 2) else DIM, f=FS)
        box(d, 180, 100, 120, 70, "Redis", out=WARN if i in (1, 2) else DIM)
        if i in (1, 2, 3):
            box(d, 178, 178, 124, 30, "send_cheer(7)", out=WARN, tc=WARN, f=FS)
        box(d, 360, 110, 100, 50, "워커", out=OK if i in (3, 4) else DIM)
        if i in (0, 1):
            arrow(d, 114, 135, 175, 135, ACC)
        if i == 2:
            d.text((20, 70), "응답 30ms", font=F, fill=OK)
        if i == 3:
            arrow(d, 300, 135, 355, 135, OK)
        if i == 4:
            d.text((350, 175), "메일 발송 ✓", font=FS, fill=OK)
            d.text((200, 182), "큐 비었음", font=FS, fill=DIM)
        fr.append(im)
    save("day37-celery.gif", fr, 1600)

def day38():
    fr = []
    steps = [("1차 실행", "실패 (SMTP 타임아웃)", 0, WARN),
             ("1초 뒤 재시도", "또 실패", 1, WARN),
             ("2초 뒤 재시도", "또 실패", 2, WARN),
             ("4초 뒤 재시도", "성공! 메일 1통", 3, OK)]
    for i, (lab, cap, k, col) in enumerate(steps):
        im, d = canvas("재시도: 지수 백오프 + 지터", f"{i+1}. {lab} → {cap}")
        d.line((30, 150, 450, 150), fill=DIM, width=2)
        xs = [40, 120, 210, 380]
        for j in range(k + 1):
            c = OK if (j == 3 and k == 3) else WARN
            box(d, xs[j] - 22, 125, 44, 50, "OK" if c == OK else "X", out=c, tc=c)
            if j:
                d.text(((xs[j-1] + xs[j]) / 2 - 14, 95), f"{2**(j-1)}s", font=F, fill=ACC)
        d.text((30, 200), "대기 1s → 2s → 4s … (±지터)", font=FS, fill=DIM)
        fr.append(im)
    save("day38-retry.gif", fr, 1600)

def day39():
    fr = []
    caps = ["1. 동기 뷰: API 3개를 하나씩 기다림",
            "2. 동기 뷰: 1s + 1s + 1s = 3초",
            "3. async 뷰: gather로 3개를 동시에 요청",
            "4. async 뷰: 가장 느린 것만큼 = 1초"]
    names = ["날씨", "명언", "잔디"]
    for i, cap in enumerate(caps):
        im, d = canvas("동기 vs async: 기다림을 겹치기", cap)
        sync = i < 2
        d.text((14, 50), "동기 (차례로)" if sync else "async (동시에)",
               font=F, fill=WARN if sync else OK)
        x0, unit = 90, 110
        for j, n in enumerate(names):
            y = 90 + j * 44
            d.text((14, y + 6), n, font=FS, fill=FG)
            x = x0 + (j * unit if sync else 0)
            show = (i in (1, 3)) or j == 0 or not sync
            if show:
                col = WARN if sync else OK
                box(d, x, y, unit - 6, 32, "1s", out=col, tc=col, f=FS)
        d.line((x0, 228, x0 + 3 * unit, 228), fill=DIM, width=2)
        for k in range(4):
            d.text((x0 + k * unit - 6, 232), f"{k}s", font=FS, fill=DIM)
        if i == 1:
            d.text((300, 50), "총 3초", font=F, fill=WARN)
        if i == 3:
            d.text((300, 50), "총 1초", font=F, fill=OK)
        fr.append(im)
    save("day39-async.gif", fr, 1600)

def day40():
    fr = []
    caps = ["1. 마스터가 워커 3개를 fork",
            "2. 요청 3개 → 놀고 있는 워커가 받음",
            "3. 4번째 요청은 빈 워커를 기다림",
            "4. 워커2가 timeout으로 죽음 (502)",
            "5. 마스터가 새 워커를 즉시 fork"]
    for i, cap in enumerate(caps):
        im, d = canvas("gunicorn: 마스터 1 + 워커 N", cap)
        box(d, 20, 120, 100, 50, "마스터", out=ACC)
        for j in range(3):
            y = 60 + j * 62
            dead = i == 3 and j == 1
            new = i == 4 and j == 1
            busy = i in (1, 2) or (i >= 3 and j != 1)
            col = WARN if dead else (OK if new else
                  (ACC if busy else DIM))
            lab = "죽음 X" if dead else (
                "새 워커" if new else f"워커{j+1}")
            box(d, 190, y, 110, 44, lab, out=col, tc=col if dead or new else FG, f=FS)
            arrow(d, 120, 145, 185, y + 22, DIM)
            if busy and not dead:
                box(d, 330, y + 7, 70, 30, f"요청{j+1}", out=ACC, f=FS)
        if i == 2:
            box(d, 400, 60, 70, 30, "요청4", out=WARN, tc=WARN, f=FS)
            d.text((404, 95), "대기 중…", font=FS, fill=WARN)
        fr.append(im)
    save("day40-workers.gif", fr, 1600)

def day41():
    fr = []
    caps = ["1. 브라우저 요청은 먼저 nginx가 받음",
            "2. /static/ → nginx가 디스크에서 바로",
            "3. /goals/ → gunicorn으로 넘김(proxy)",
            "4. 느린 폰: nginx가 다 받고서 넘김",
            "5. 워커는 0.05초만 쓰고 바로 해방"]
    for i, cap in enumerate(caps):
        im, d = canvas("nginx: 앞문을 지키는 문지기", cap)
        box(d, 14, 120, 80, 50, "브라우저", out=ACC, f=FS)
        box(d, 160, 120, 90, 50, "nginx", out=OK, tc=OK)
        box(d, 330, 60, 130, 44, "static/ 디스크", out=DIM, f=FS)
        box(d, 330, 190, 130, 44, "gunicorn 워커", out=DIM, f=FS)
        arrow(d, 94, 145, 155, 145, ACC if i == 0 else DIM)
        if i == 1:
            arrow(d, 250, 135, 325, 85, OK)
            d.text((262, 100), "CSS", font=FS, fill=OK)
        if i == 2:
            arrow(d, 250, 155, 325, 210, ACC)
        if i == 3:
            d.text((20, 70), "3G… 10초 업로드", font=FS, fill=WARN)
            d.text((165, 178), "버퍼에 쌓는 중", font=FS, fill=WARN)
            d.text((340, 240), "워커는 대기 안 함", font=FS, fill=OK)
        if i == 4:
            arrow(d, 250, 155, 325, 210, OK)
            d.text((300, 160), "완성된 요청만", font=FS, fill=OK)
        fr.append(im)
    save("day41-nginx.gif", fr, 1700)

def day42():
    fr = []
    layers = ["FROM python:3.12-slim", "COPY requirements.txt",
              "RUN pip install", "COPY . .", "CMD gunicorn"]
    caps = [("1. 첫 빌드: 모든 레이어를 새로 만듦", -1, "new"),
            ("2. 다시 빌드: 바뀐 게 없으면 전부 캐시", 99, "hit"),
            ("3. views.py 수정 → COPY . . 부터 다시", 3, "mix"),
            ("4. pip install은 캐시 재사용 → 수 초", 3, "mix")]
    for cap, ch, mode in caps:
        im, d = canvas("레이어 캐시: 바뀐 줄부터 아래만", cap)
        for i, l in enumerate(layers):
            y = 220 - i * 36
            if mode == "new":
                out, tag = ACC, "새로"
            elif i < ch:
                out, tag = OK, "캐시"
            else:
                out, tag = WARN, "다시"
            box(d, 30, y, 300, 30, l, out=out, f=FS)
            d.text((345, y + 4), tag, font=FS, fill=out)
        fr.append(im)
    save("day42-layers.gif", fr, 1700)

def day43():
    fr = []
    caps = [("1. 이미지 하나: 코드 + 의존성만", None),
            ("2. 개발: DEBUG=True 주입 → 개발 컨테이너", "dev"),
            ("3. 운영: DEBUG=False + 비밀키 주입", "prod"),
            ("4. SECRET_KEY 없음 → 시작 즉시 실패", "fail")]
    for cap, mode in caps:
        im, d = canvas("같은 이미지, 다른 환경변수", cap)
        box(d, 24, 110, 120, 60, "goals 이미지", out=ACC, f=FS)
        if mode == "dev":
            box(d, 190, 60, 120, 40, "DEBUG=True", out=OK, f=FS)
            arrow(d, 144, 140, 330, 140, OK)
            box(d, 335, 115, 125, 50, "개발 서버", out=OK, tc=OK, f=FS)
        if mode == "prod":
            box(d, 175, 50, 150, 30, "DEBUG=False", out=ACC, f=FS)
            box(d, 175, 84, 150, 30, "SECRET_KEY=…", out=ACC, f=FS)
            arrow(d, 144, 140, 330, 140, ACC)
            box(d, 335, 115, 125, 50, "운영 서버", out=ACC, tc=ACC, f=FS)
        if mode == "fail":
            box(d, 175, 60, 150, 36, "SECRET_KEY ?", out=WARN, f=FS)
            arrow(d, 144, 140, 330, 140, WARN)
            box(d, 335, 115, 125, 50, "KeyError!", out=WARN, tc=WARN, f=FS)
            d.text((300, 180), "조용히 잘못 뜨는 것보다", font=FS, fill=DIM)
            d.text((300, 200), "바로 죽는 게 안전", font=FS, fill=OK)
        fr.append(im)
    save("day43-env.gif", fr, 1700)

def day44():
    fr = []
    # (캡션, 머신1, 머신2, DB 상태)
    st = [("1. 지금: v1 두 대가 트래픽을 받음",
           ("v1", OK), ("v1", OK), ("DB", DIM)),
          ("2. release: migrate 먼저, v1은 계속 서빙",
           ("v1", OK), ("v1", OK), ("migrate", ACC)),
          ("3. v2 한 대 기동 → /healthz 대기",
           ("v2 검사중", WARN), ("v1", OK), ("DB", DIM)),
          ("4. 통과하면 투입, 다음 대 교체",
           ("v2", ACC), ("v2 검사중", WARN), ("DB", DIM)),
          ("5. 둘 다 v2: 끊김 없이 교체 끝",
           ("v2", ACC), ("v2", ACC), ("DB", DIM)),
          ("실패하면? 교체 중단, v1이 계속 서빙",
           ("v2 실패", WARN), ("v1", OK), ("DB", DIM))]
    for cap, m1, m2, db in st:
        im, d = canvas("롤링 배포: 검사 통과한 것만 투입", cap)
        box(d, 18, 110, 92, 50, "LB", out=ACC, f=FS)
        for (t, c), y in ((m1, 60), (m2, 160)):
            box(d, 190, y, 130, 50, t, out=c, tc=c, f=FS)
            live = c != WARN
            arrow(d, 110, 135, 186, y + 25,
                  OK if live else DIM)
            arrow(d, 320, y + 25, 372, 135, DIM)
        box(d, 376, 110, 90, 50, db[0], out=db[1], f=FS)
        fr.append(im)
    save("day44-rolling.gif", fr, 1700)

def day45():
    fr = []
    # (캡션, 보일 상자들, 강조 상자, 화살표들)
    U, G = (18, 60, 120, 44), (342, 60, 120, 44)
    M, C = (180, 60, 120, 44), (180, 180, 120, 44)
    st = [("v1: 주인 한 명, 체크인은 목표에만",
           ["U", "G", "C"], None, [("U", "G"), ("G", "C")]),
          ("요구사항: 친구와 함께 → 누가 체크인?",
           ["U", "G", "C"], "C", [("U", "G"), ("G", "C")]),
          ("관계에 역할·가입일 → 엔티티로 승격",
           ["U", "G", "M", "C"], "M",
           [("U", "M"), ("G", "M"), ("G", "C")]),
          ("체크인에도 user FK: 누가 했는지",
           ["U", "G", "M", "C"], "C",
           [("U", "M"), ("G", "M"), ("G", "C"), ("U", "C")]),
          ("제약: (goal,user) 1번, (goal,user,day) 1번",
           ["U", "G", "M", "C"], "ALL",
           [("U", "M"), ("G", "M"), ("G", "C"), ("U", "C")])]
    pos = {"U": U, "G": G, "M": M, "C": C}
    name = {"U": "User", "G": "Goal",
            "M": "GoalMember", "C": "CheckIn"}
    def mid(k):
        x, y, w, h = pos[k]
        return x + w / 2, y + h / 2
    for cap, shown, hi, arrows in st:
        im, d = canvas("ERD 재설계: 요구사항이 모양을 바꾼다", cap)
        for a, b in arrows:
            (x1, y1), (x2, y2) = mid(a), mid(b)
            d.line((x1, y1, x2, y2), fill=DIM, width=3)
            d.ellipse((x2 - 5, y2 - 5, x2 + 5, y2 + 5), fill=DIM)
        for k in shown:
            x, y, w, h = pos[k]
            c = OK if hi == "ALL" else (WARN if hi == k else ACC)
            box(d, x, y, w, h, name[k], out=c, f=FS)
        fr.append(im)
    save("day45-erd.gif", fr, 1800)

def day46():
    fr = []
    T = "권한 두 겹: 요청이 통과하는 길"
    steps = ["인증", "get_queryset", "object 권한", "응답"]
    xs = [14, 128, 252, 376]
    st = [("GET /goals/ 목록 (나)", 3, None, "내 목표만 200"),
          ("GET /goals/2/ 남의 목표", 1, 1, "범위 밖 → 404"),
          ("PATCH /goals/7/ 멤버", 2, 2, "방장 아님 → 403"),
          ("PATCH /goals/7/ 방장", 3, None, "수정 200"),
          ("POST 체크인: object 권한 없음", 1, None,
           "범위 queryset에서 목표 다시 찾기")]
    for cap, reach, fail, res in st:
        im, d = canvas(T, cap)
        for i, (x, s) in enumerate(zip(xs, steps)):
            if fail is not None and i == fail:
                c = WARN
            elif i <= reach and (fail is None or i < fail):
                c = OK
            else:
                c = DIM
            box(d, x, 90, 100, 50, s, out=c, f=FS)
            if i < 3:
                arrow(d, x + 102, 115, x + 112, 115, DIM)
        col = WARN if fail is not None else OK
        tw = d.textlength(res, font=F)
        d.text(((W - tw) / 2, 180), res, font=F, fill=col)
        fr.append(im)
    save("day46-perm.gif", fr, 1800)

def day47():
    fr = []
    T = "부하를 올리면: 처리량은 멈추고 지연이 튄다"
    # (사용자 수, RPS, p95 ms)
    data = [(10, 20, 80), (50, 80, 90),
            (100, 120, 250), (150, 120, 1800)]
    caps = ["1. 10명: 여유, 요청 오는 대로 처리",
            "2. 50명: RPS도 같이 오름 (정상)",
            "3. 100명: RPS 오름이 둔해짐",
            "4. 150명: RPS 그대로, p95 폭등 = 포화",
            "→ 무릎(knee) 직전이 지금의 한계"]
    base, top = 230, 70
    for k, cap in enumerate(caps):
        im, d = canvas(T, cap)
        d.text((14, 44), "■ RPS", font=FS, fill=ACC)
        d.text((90, 44), "■ p95(ms)", font=FS, fill=OK)
        d.line((20, base, 460, base), fill=DIM, width=2)
        n = min(k + 1, 4)
        for i in range(n):
            u, rps, p95 = data[i]
            x = 40 + i * 110
            h1 = (base - top) * rps / 130
            h2 = (base - top) * min(p95, 1900) / 1900
            d.rectangle((x, base - h1, x + 30, base),
                        fill=ACC)
            c = WARN if p95 > 1000 else OK
            if k == 4 and i == 2:
                c = (255, 220, 90)
            d.rectangle((x + 36, base - h2,
                         x + 66, base), fill=c)
            d.text((x + 2, base - h1 - 20), str(rps),
                   font=FS, fill=ACC)
            d.text((x + 36, base - h2 - 20), str(p95),
                   font=FS, fill=c)
            d.text((x + 8, base + 4), f"{u}명",
                   font=FS, fill=DIM)
        fr.append(im)
    save("day47-load.gif", fr, 1800)

def day48():
    fr = []
    T = "공격 하나, 방어선 하나"
    st = [("q = \"' OR 1=1 --\"", "ORM 파라미터",
           "그냥 글자로 검색 → 0건", OK, "A05 인젝션 (SQL)"),
          ("제목 <script>…</script>", "템플릿 autoescape",
           "&lt;script&gt; 로 표시", OK, "A05 인젝션 (XSS)"),
          ("로그인 1000번 시도", "Throttle (Redis)",
           "6번째부터 429", OK, "A07 인증 실패 · 무차별 대입"),
          ("남의 사이트 폼이 POST", "CSRF 토큰",
           "토큰 없음 → 403", OK, "A01 접근 통제 · CSRF"),
          ("?token=… 이 로그에", "로그 마스킹",
           "token=*** 로 기록", OK, "A09 로깅 · 민감정보 노출"),
          ("requirements.txt", "pip-audit (CI)",
           "취약 버전 → 빌드 실패", WARN, "A03 공급망 (취약 의존성)")]
    for atk, guard, res, col, cat in st:
        im, d = canvas(T, cat)
        box(d, 14, 100, 180, 56, atk, (60, 40, 20),
            WARN, f=FS)
        arrow(d, 198, 128, 270, 128)
        box(d, 274, 100, 190, 56, guard, (20, 50, 30),
            OK, f=FS)
        tw = d.textlength(res, font=F)
        d.text(((W - tw) / 2, 190), res, font=F,
               fill=col)
        fr.append(im)
    save("day48-owasp.gif", fr, 1800)

def day49():
    fr = []
    T = "리뷰어가 README를 읽는 3분"
    secs = ["한 줄 소개 · 데모", "아키텍처 · ERD",
            "결과 (p95 · 쿼리 수)", "make demo 실행",
            "tests/ · CI 배지 · 커밋"]
    caps = ["0~10초: 무엇을·왜 만들었나?",
            "10~30초: 어떻게 생겼나?",
            "30~60초: 얼마나 잘 되나? 숫자로",
            "1~2분: 명령 하나로 돌아가나?",
            "2~3분: 테스트·기록이 믿을 만한가?"]
    for k, cap in enumerate(caps):
        im, d = canvas(T, cap)
        for i, t in enumerate(secs):
            on = i == k
            col = (31, 58, 95) if on else BOX
            out = ACC if on else DIM
            tc = FG if on or i < k else DIM
            box(d, 60, 48 + i * 42, 360, 34, t, col,
                out, tc, FS)
            if i < k:
                d.text((430, 54 + i * 42), "✓",
                       font=F, fill=OK)
        fr.append(im)
    save("day49-readme.gif", fr, 1800)

def day50():
    fr = []
    T = "서버 3대: 상태는 어디에?"
    st = [(0, False, "1. 로그인 → web1 메모리에 세션 저장"),
          (1, False, "2. 다음 요청은 web2로 → 로그인 풀림!"),
          (2, False, "3. web3도 모름 → 서버 안 상태는 위험"),
          (0, True, "4. 세션을 Redis로 → 밖에 하나만"),
          (1, True, "5. web2도 Redis에서 읽음 → 로그인 유지"),
          (2, True, "→ 무상태: 아무 서버나 같은 결과")]
    for k, ext, cap in st:
        im, d = canvas(T, cap)
        box(d, 14, 110, 70, 44, "LB", out=ACC)
        for i in range(3):
            y = 52 + i * 62
            on = i == k
            box(d, 150, y, 110, 44, f"web{i + 1}",
                (31, 58, 95) if on else BOX,
                ACC if on else DIM)
            if not ext and i == 0:
                d.text((268, y + 12), "← 세션 sid1",
                       font=FS, fill=WARN)
        arrow(d, 86, 132, 146, 74 + k * 62)
        if ext:
            box(d, 340, 104, 120, 56, "Redis 세션",
                (20, 50, 30), OK, f=FS)
            arrow(d, 262, 74 + k * 62, 336, 132, OK)
            d.text((300, 180), "OK user=kim", font=F,
                   fill=OK)
        elif k > 0:
            d.text((300, 52 + k * 62 + 10), "세션 없음!", font=F,
                   fill=WARN)
        fr.append(im)
    save("day50-scale.gif", fr, 1800)

def day51():
    fr = []
    T = "읽기 복제본: 방금 쓴 게 안 보여요"
    st = [(0, "1. 체크인 POST → primary에 저장", False),
          (1, "2. 복제는 비동기 → replica는 아직 0개", False),
          (2, "3. 대시보드 GET → replica: 체크인 없음!", False),
          (3, "4. 1초 뒤 복제 도착 → 그제야 보임", False),
          (2, "5. 해결: 쓴 직후엔 primary에서 읽기", True)]
    for k, cap, fix in st:
        im, d = canvas(T, cap)
        box(d, 14, 110, 90, 44, "Django", out=ACC)
        pv = "체크인 1"
        rv = "체크인 1" if k >= 3 else "체크인 0"
        box(d, 200, 60, 130, 50, "primary", (31, 58, 95), ACC)
        d.text((212, 116), pv, font=FS, fill=OK)
        box(d, 200, 170, 130, 50, "replica",
            (20, 50, 30) if k >= 3 else BOX,
            OK if k >= 3 else DIM)
        d.text((212, 226), rv, font=FS,
               fill=OK if k >= 3 else WARN)
        if k == 0:
            arrow(d, 104, 124, 196, 86)
        if k in (1, 3):
            arrow(d, 265, 136, 265, 166,
                  OK if k == 3 else WARN)
            d.text((345, 140), "WAL 복제…" if k == 1
                   else "도착", font=FS,
                   fill=WARN if k == 1 else OK)
        if k == 2 and not fix:
            arrow(d, 104, 140, 196, 194, WARN)
            d.text((345, 186), "옛 데이터!", font=F,
                   fill=WARN)
        if fix:
            arrow(d, 104, 124, 196, 86, OK)
            d.text((345, 76), "최신 OK", font=F, fill=OK)
        fr.append(im)
    save("day51-replica.gif", fr, 1800)

def day52():
    fr = []
    T = "이벤트 한 번, 소비자 셋"
    names = ["알림", "통계", "배지"]
    st = [(1, 0, (0, 0, 0), "1. 체크인 → 이벤트 1건 발행"),
          (1, 1, (1, 1, 1), "2. 소비자마다 자기 사본을 받음"),
          (3, 2, (3, 3, 1), "3. 배지 워커 다운 → 이벤트 대기"),
          (3, 3, (3, 3, 3), "4. 복구 → 밀린 위치부터 이어서"),
          (4, 4, (4, 4, 4), "5. 그동안 체크인 API는 계속 빠름")]
    for n, k, got, cap in st:
        im, d = canvas(T, cap)
        box(d, 14, 112, 90, 44, "체크인", out=ACC)
        box(d, 150, 92, 150, 84, "", (31, 58, 95), ACC)
        d.text((160, 98), "checkins 스트림", font=FS, fill=FG)
        for i in range(n):
            col = OK if i < min(got) else WARN
            d.rectangle((162 + i * 32, 130, 186 + i * 32, 160),
                        fill=col)
        arrow(d, 104, 134, 146, 134, OK if k == 4 else ACC)
        for j, nm in enumerate(names):
            y = 50 + j * 66
            down = (k == 2 and j == 2)
            box(d, 350, y, 110, 44, nm,
                (60, 30, 20) if down else BOX,
                WARN if down else OK)
            d.text((352, y + 46), "다운!" if down
                   else f"처리 {got[j]}건", font=FS,
                   fill=WARN if down else DIM)
            if k >= 1 and not down:
                arrow(d, 300, 134, 346, y + 22, OK)
        fr.append(im)
    save("day52-fanout.gif", fr, 1800)

def day53():
    fr = []
    T = "짧은 코드, 어떻게 만들까"
    st = [("id", [("1000", "g8"), ("1001", "g9"), ("1002", "ga")], OK, "1. id→base62: 충돌 0, 짧다"),
          ("id", [("1000", "g8"), ("1001", "g9"), ("1002", "ga")], WARN, "2. 하지만 다음 코드가 뻔하다(열거)"),
          ("hash", [("url A", "3fK9x2b"), ("url B", "3fK9x2b"), ("url C", "Zq81mPe")], WARN, "3. 해시 자르기: 다른 URL끼리 충돌"),
          ("rand", [("1", "fBiwIbP"), ("2", "2evIz6A"), ("3", "Qx9pT0r")], OK, "4. 랜덤+유일 제약: 추측 불가"),
          ("rand", [("1", "fBiwIbP"), ("2", "fBiwIbP"), ("2'", "Lm4sV8c")], OK, "5. 겹치면 IntegrityError → 다시 뽑기")]
    for kind, rows, col, cap in st:
        im, d = canvas(T, cap)
        label = {"id": "DB id", "hash": "긴 URL", "rand": "시도"}[kind]
        d.text((40, 52), label, font=FS, fill=DIM)
        d.text((300, 52), "코드", font=FS, fill=DIM)
        for i, (a, b) in enumerate(rows):
            y = 78 + i * 60
            box(d, 30, y, 130, 42, a)
            arrow(d, 166, y + 21, 280, y + 21)
            bad = (col == WARN and (kind == "id" or i < 2)) or (kind == "rand" and i == 1 and rows[1][0] == "2" and rows[1][1] == rows[0][1])
            box(d, 290, y, 160, 42, b, (60, 30, 20) if bad else BOX, WARN if bad else OK)
        fr.append(im)
    save("day53-codegen.gif", fr, 1900)

def day54():
    fr = []
    T = "피드: 쓸 때 퍼뜨릴까, 읽을 때 모을까"
    st = [("push", 0, "1. 푸시: 체크인 → 팔로워 인박스에 복사"),
          ("push", 1, "2. 피드 열기 = 내 인박스만 읽기 (빠름)"),
          ("celeb", 0, "3. 셀럽(팔로워 1000만) → 복사 폭발"),
          ("pull", 0, "4. 풀: 열 때 팔로우한 사람 글을 모음"),
          ("hyb", 0, "5. 하이브리드: 보통은 푸시, 셀럽만 풀")]
    for kind, k, cap in st:
        im, d = canvas(T, cap)
        if kind in ("push", "celeb"):
            star = kind == "celeb"
            box(d, 20, 112, 110, 46, "셀럽" if star else "민지",
                (60, 30, 20) if star else BOX, WARN if star else ACC)
            for j in range(3):
                y = 50 + j * 66
                box(d, 330, y, 130, 44, f"인박스 {j + 1}",
                    out=WARN if star else OK)
                arrow(d, 130, 135, 326, y + 22,
                      WARN if star else OK)
            if star:
                d.text((200, 230), "× 10,000,000", font=F, fill=WARN)
            if k == 1:
                d.text((338, 238), "← 나는 여기만 읽음", font=FS, fill=OK)
        elif kind == "pull":
            for j, nm in enumerate(["민지", "준호", "셀럽"]):
                y = 50 + j * 66
                box(d, 20, y, 110, 44, nm, out=ACC)
                arrow(d, 130, y + 22, 326, 135, ACC)
            box(d, 330, 112, 130, 46, "내 피드", out=OK)
            d.text((180, 236), "열 때마다 모아서 정렬", font=FS, fill=DIM)
        else:
            box(d, 20, 60, 110, 44, "민지", out=OK)
            arrow(d, 130, 82, 196, 82, OK)
            box(d, 200, 60, 110, 44, "내 인박스", out=OK)
            box(d, 20, 170, 110, 44, "셀럽",
                (60, 30, 20), WARN)
            arrow(d, 310, 82, 356, 128, OK)
            arrow(d, 130, 192, 356, 150, WARN)
            box(d, 360, 112, 100, 50, "병합", out=ACC)
            d.text((170, 200), "읽을 때 풀", font=FS, fill=WARN)
        fr.append(im)
    save("day54-feed.gif", fr, 1900)

def day55():
    fr = []
    T = "GIL: 마이크는 하나"
    st = [("cpu", 0, "1. CPU 작업: 스레드 1만 실행 중"),
          ("cpu", 1, "2. 스레드 2로 교대 — 동시에는 못 함"),
          ("cpu", 2, "3. 4개여도 결국 한 줄로 차례차례"),
          ("io", 0, "4. I/O: 응답 기다리는 동안 GIL 반납"),
          ("proc", 0, "5. 프로세스: 각자 GIL → 코어 전부 사용")]
    for kind, k, cap in st:
        im, d = canvas(T, cap)
        for j in range(3):
            y = 56 + j * 64
            lab = ("프로세스 " if kind == "proc" else "스레드 ") + str(j + 1)
            d.text((14, y + 12), lab, font=FS, fill=FG)
            for t in range(5):
                x = 110 + t * 70
                if kind == "cpu":
                    on = (t % 3 == j) and t <= k + 2
                    col, out, txt = ((20, 50, 30), OK, "실행") if on else (BOX, DIM, "")
                elif kind == "io":
                    on = (t + j) % 3 == 0
                    col, out, txt = ((20, 50, 30), OK, "실행") if on else ((40, 40, 60), ACC, "대기")
                else:
                    col, out, txt = (20, 50, 30), OK, "실행"
                box(d, x, y, 64, 44, txt, col, out, f=FS)
        if kind == "proc":
            d.text((330, 32), "GIL × 3", font=FS, fill=OK)
        elif kind == "io":
            d.text((300, 32), "대기 중엔 남이 실행", font=FS, fill=ACC)
        else:
            d.text((350, 32), "GIL × 1", font=FS, fill=WARN)
        fr.append(im)
    save("day55-gil.gif", fr, 1900)


def day56():
    fr = []
    T = "Django 요청 생명주기 (양파)"
    layers = ["Security", "Session", "Auth"]
    st = [(0, "1. Gunicorn이 요청 → HttpRequest 생성"),
          (1, "2. 미들웨어 바깥 → 안 (위에서 아래로)"),
          (2, "3. URLconf가 경로 매칭 → 뷰 선택"),
          (3, "4. 뷰: 인증·권한 → Serializer → ORM"),
          (4, "5. 응답은 미들웨어를 역순으로 통과")]
    for k, cap in st:
        im, d = canvas(T, cap)
        for i, name in enumerate(layers):
            x = 20 + i * 34; y = 50 + i * 26
            on = (k == 1) or (k == 4)
            d.rounded_rectangle((x, y, 460 - i * 34, 250 - i * 26), 8,
                                outline=(OK if on else DIM), width=2)
            d.text((x + 8, y + 2), name, font=FS, fill=(OK if on else DIM))
        box(d, 128, 136, 100, 40, "URL", (31, 58, 95) if k == 2 else BOX, ACC if k == 2 else DIM)
        box(d, 252, 136, 100, 40, "View", (20, 50, 30) if k == 3 else BOX, OK if k == 3 else DIM)
        if k == 0:
            d.text((330, 30), "GET /api/goals/", font=FS, fill=WARN)
        if k == 1:
            arrow(d, 30, 40, 120, 150, WARN)
        if k == 2:
            arrow(d, 228, 156, 248, 156, WARN)
        if k == 3:
            d.text((250, 182), "DRF→DB", font=FS, fill=OK)
        if k == 4:
            arrow(d, 352, 160, 450, 40, WARN)
            d.text((360, 30), "200 응답", font=FS, fill=WARN)
        fr.append(im)
    save("day56-lifecycle.gif", fr, 1900)

def day57():
    fr = []
    T = "goals.app 첫 요청: 왕복(RTT) 세기"
    st = [("DNS", "1. DNS: goals.app → IP (캐시면 0)", 0),
          ("SYN", "2. TCP SYN → SYN-ACK → ACK (1 RTT)", 1),
          ("TLS", "3. TLS 1.3: 키 교환·인증서 (1 RTT)", 2),
          ("GET", "4. HTTP GET /api/goals/ (1 RTT)", 3),
          ("keep", "5. keep-alive: 다음 요청은 1 RTT만", 3)]
    msgs = [("DNS 조회 (리졸버)", WARN), ("TCP 연결", ACC),
            ("TLS 핸드셰이크", OK), ("GET → 200", FG)]
    for tag, cap, k in st:
        im, d = canvas(T, cap)
        box(d, 20, 44, 90, 34, "브라우저", f=FS)
        box(d, 370, 44, 90, 34, "서버", f=FS)
        d.line((65, 80, 65, 250), fill=DIM, width=2)
        d.line((415, 80, 415, 250), fill=DIM, width=2)
        for i in range(k + 1):
            if tag == "keep" and i < 3:
                continue
            name, col = msgs[i]
            y = 96 + i * 38
            arrow(d, 70, y, 410, y + 12, col)
            arrow(d, 410, y + 18, 70, y + 30, col)
            d.text((170, y - 14), name, font=FS, fill=col)
        rtt = {"DNS": 0, "SYN": 1, "TLS": 2, "GET": 3, "keep": 1}[tag]
        d.text((200, 52), f"누적 {rtt} RTT", font=FS, fill=WARN)
        fr.append(im)
    save("day57-handshake.gif", fr, 1900)


def day58():
    fr = []
    T = "슬라이딩 윈도우: 연속 3일 합"
    mins = [30, 0, 45, 20, 60, 10, 50]
    best = 0
    for s in range(len(mins) - 2):
        win = sum(mins[s:s + 3])
        best = max(best, win)
        cap = f"창 [{s}..{s+2}] 합 {win} · 최대 {best}"
        im, d = canvas(T, cap)
        for i, m in enumerate(mins):
            x = 20 + i * 64
            col = ACC if s <= i < s + 3 else DIM
            box(d, x, 110, 56, 44, str(m), f=FS)
            d.rectangle((x, 160, x + 56, 166), fill=col)
        x0 = 16 + s * 64
        d.rectangle((x0, 104, x0 + 64 * 3 - 4, 172),
                    outline=WARN, width=3)
        fr.append(im)
    save("day58-window.gif", fr, 1500)


def day59():
    fr = []
    T = "꼬리질문 사다리: 한 칸씩 깊이"
    qs = [("1칸", "왜 select_related?", "Day 56"),
          ("2칸", "prefetch와 차이는?", "Day 56"),
          ("3칸", "인덱스는 탔나?", "Day 57"),
          ("4칸", "데이터가 100배면?", "Day 51")]
    for n in range(len(qs) + 1):
        cap = ("프로젝트 소개 2분 (STAR)" if n == 0
               else f"{qs[n-1][0]} 버팀 → 근거: {qs[n-1][2]}")
        if n == len(qs):
            cap = "4칸까지 버티면 '진짜 해 봤다'"
        im, d = canvas(T, cap)
        for i, (lv, q, _) in enumerate(qs):
            x, y = 20 + i * 30, 52 + i * 46
            on = i < n
            box(d, x, y, 330, 38, f"{lv} · {q}",
                (31, 58, 95) if on else BOX,
                ACC if on else DIM, FG if on else DIM, FS)
            if on:
                d.text((x + 340, y + 8), "✓", font=F, fill=OK)
        fr.append(im)
    save("day59-ladder.gif", fr, 1500)


def day60():
    fr = []
    T = "한 요청의 여행 (응답은 거꾸로)"
    st = ["Nginx", "Gunicorn", "미들웨어", "URLconf", "뷰", "ORM", "DB"]
    path = list(range(7)) + list(range(5, -1, -1))
    for k, cur in enumerate(path):
        back = k >= 7
        cap = ("응답: 미들웨어를 거꾸로 통과" if back
               else f"요청 → {st[cur]}")
        im, d = canvas(T, cap)
        for i, s in enumerate(st):
            x, y = 14 + (i % 4) * 116, 70 + (i // 4) * 90
            on = i == cur
            box(d, x, y, 104, 44, s,
                (31, 58, 95) if on else BOX,
                (WARN if back else ACC) if on else DIM,
                FG if on else DIM, FS)
        fr.append(im)
    save("day60-journey.gif", fr, 900)


import sys
FNS = {f.__name__: f for f in
       (day1, day2_list, day2_hash, day3, day4, day5, day6, day7, day8, day9, day10, day11, day12, day13, day14, day15, day16, day17, day18, day19, day20, day21, day22, day23, day24, day25, day26, day28, day29, day30, day31, day32, day33, day34, day35, day36, day37, day38, day39, day40, day41, day42, day43, day44, day45, day46, day47, day48, day49, day50, day51, day52, day53, day54, day55, day56, day57, day58, day59, day60)}
for name in (sys.argv[1:] or FNS):
    FNS[name]()
