# 8주차 퀴즈 · API 다듬기·성능·보안·확장·이벤트 (Day 46~52)

> Day 46~52(핵심 API·권한, 성능 튜닝·부하테스트, 보안 점검(OWASP), README·포트폴리오, 확장성·무상태, DB 복제·샤딩, 메시지 큐·이벤트)를 점검하는 10문제입니다.
> 답을 생각해 본 뒤 `<details>`를 열어 확인하세요.
> 채점·점수는 채팅으로 알려 주시면 기록해 둡니다.

---

## Q1. 권한을 한 겹만 두면 (Day 46)

함께하는 목표 API에 `has_object_permission`만 두었습니다. "멤버만 볼 수 있다"는 규칙이 지켜질까요? `GET /api/goals/`(목록)와 `GET /api/goals/999/`(남의 목표)에서 각각 무슨 일이 생기나요?

```python
class GoalViewSet(ModelViewSet):
    queryset = Goal.objects.all()
    permission_classes = [IsMember]
```

<details>
<summary>정답 보기</summary>

지켜지지 않습니다. `has_object_permission`은 **객체 하나를 꺼낼 때**(retrieve·update·destroy)만 불립니다.

1. **목록**에는 객체 권한 검사가 없어서 **모든 사람의 목표**가 나옵니다. 전형적인 BOLA(객체 수준 권한 실패, OWASP API 1위)입니다.
2. **남의 목표 상세**는 403이 납니다. 막히긴 했지만 "999번이 존재한다"는 사실이 새어 나갑니다.

```python
def get_queryset(self):
    u = self.request.user
    return (Goal.objects
            .filter(memberships__user=u)
            .distinct())
```

`get_queryset`으로 **범위를 먼저 좁히면** 목록엔 내 것만 나오고, 남의 목표는 아예 못 찾아 **404**가 됩니다. 그 위에 permission은 "방장만 수정" 같은 **역할** 검사만 맡깁니다. 이것이 "권한 두 겹"입니다.

</details>

---

## Q2. 평균은 괜찮다는데 (Day 47)

Locust 결과입니다. 팀원이 "평균 120ms니까 SLO(200ms) 통과"라고 합니다. 맞나요? 이 서버의 SLO를 어떻게 말해야 하나요?

```text
users  RPS  avg   p95
 100   180  90ms  160ms
 150   182  120ms 900ms
```

<details>
<summary>정답 보기</summary>

틀렸습니다. 평균은 소수의 매우 느린 요청을 가립니다. 150명에서 **20명 중 1명은 0.9초 이상** 기다립니다. 게다가 사용자가 1.5배인데 RPS는 180 → 182로 거의 그대로입니다. 처리량은 멈추고 대기열만 길어진 **포화(무릎)** 상태입니다.

SLO는 **처리량과 백분위를 함께** 말합니다. "180 RPS에서 p95 200ms 이하"처럼요. 이 서버는 100명(180 RPS)까지는 통과, 150명은 실패입니다. 다음은 측정 → 가설(DB 쿼리? 워커 수?) → **하나만 고치기** → 같은 시나리오로 재측정입니다.

</details>

---

## Q3. 합계가 부풀었다 (Day 47)

목표마다 "이번 주 체크인 합계"와 "멤버 수"를 한 쿼리로 붙였더니, 멤버가 3명인 목표의 합계가 정확히 3배로 나옵니다. 원인과 고친 코드는?

```python
qs = Goal.objects.annotate(
    week_done=Sum("checkins__amount"),
    n_members=Count("memberships"))
```

<details>
<summary>정답 보기</summary>

`checkins`와 `memberships` 두 관계를 **한 쿼리에서 JOIN**하면 체크인 행 × 멤버 행으로 곱해집니다. 체크인 1건이 멤버 수(3)만큼 복제돼 `Sum`이 3배가 됩니다. `Count`도 같은 이유로 부풀어 오릅니다.

```python
week = (CheckIn.objects
    .filter(goal=OuterRef("pk"),
            date__gte=monday)
    .values("goal")
    .annotate(s=Sum("amount"))
    .values("s"))
```

```python
qs = Goal.objects.annotate(
    week_done=Coalesce(Subquery(week), 0),
    n_members=Count("memberships",
                    distinct=True))
```

합계는 **Subquery**로 따로 계산하고, 개수는 `distinct=True`로 셉니다. `Sum`에는 `distinct`가 답이 아닙니다(같은 금액 두 건이 하나로 합쳐짐). 이런 회귀는 테스트에 "멤버 3명, 체크인 2건 → 합계 2"를 넣어 막습니다.

</details>

---

## Q4. 정렬 파라미터 (Day 48)

목록 API가 `?sort=title`을 받아 raw SQL로 정렬합니다. 무엇이 위험하고, 파라미터(`%s`)로 바꾸면 해결될까요?

```python
sort = request.GET.get("sort", "id")
sql = (f"SELECT * FROM goals_goal "
       f"ORDER BY {sort}")
rows = Goal.objects.raw(sql)
```

<details>
<summary>정답 보기</summary>

**SQL 인젝션**입니다. `sort`에 `id; DROP TABLE ...`이나 `(CASE WHEN (SELECT ...) THEN id ELSE title END)` 같은 SQL 조각을 넣어 데이터를 캐낼 수 있습니다. 또 `WHERE`가 없어서 **남의 목표까지** 다 나옵니다(BOLA).

`%s`로는 해결되지 않습니다. 파라미터는 **값** 자리용이고, 컬럼 이름은 **식별자**라서 `ORDER BY 'title'`(문자열 상수)이 되어 정렬이 무시됩니다. 식별자는 **화이트리스트**로만 받습니다.

```python
ALLOWED = {"title", "-title",
           "created", "-created"}
sort = request.GET.get("sort", "-created")
if sort not in ALLOWED:
    sort = "-created"
qs = (Goal.objects
      .filter(memberships__user=request.user)
      .order_by(sort))
```

raw SQL 대신 ORM을 쓰면 값은 자동으로 파라미터가 되고, `order_by`도 화이트리스트로 감싸 안전해집니다. 테스트에 악성 `sort`를 넣어 기본 정렬로 떨어지는지 확인합니다.

</details>

---

## Q5. "왜 JWT 말고 세션이에요?" (Day 49)

면접관이 Goals README를 보고 묻습니다. 이 결정을 ADR로 남긴다면 네 칸에 무엇을 쓰고, 면접에서 어떻게 1분 안에 답하나요?

<details>
<summary>정답 보기</summary>

ADR은 **맥락·결정·결과(포기한 것 포함)**를 짧게 남깁니다.

```text
# 2. 인증은 Django 세션 + CSRF
상태: 채택
맥락: 웹 화면 하나, 같은 도메인 API
결정: 세션 쿠키(httpOnly, Secure)
결과: 즉시 로그아웃·강제 만료 쉬움.
      대신 모바일 앱이 생기면 토큰 추가
```

답변: "Goals는 같은 도메인의 웹 화면 하나라서 세션을 골랐습니다. 세션은 서버에서 바로 끊을 수 있고, httpOnly 쿠키라 XSS로 토큰이 털리지 않습니다. JWT는 무상태라 확장에 유리하지만 만료 전 강제 폐기가 어렵습니다. 세션 저장소를 Redis/DB로 두어 서버 3대에서도 무상태를 지켰습니다. 모바일 앱이 생기면 그때 토큰 인증을 추가하겠다고 ADR에 적어 두었습니다."

핵심은 **"이유 + 포기한 것 + 다시 볼 조건"**을 말하는 것입니다. 정답을 고르는 문제가 아니라 트레이드오프를 아는지 보는 질문입니다.

</details>

---

## Q6. 서버 3대, 로그인이 풀려요 (Day 50)

Goals를 web 3대 + 로드 밸런서로 늘렸더니 다음 증상이 생겼습니다. 각각 원인과 해결은?

1. 새로고침할 때마다 로그인이 풀렸다 돌아왔다 한다.
2. 로그인 실패 제한(분당 5회)이 실제로는 15회까지 통과한다.
3. 매일 아침 요약 메일이 3통씩 온다.

<details>
<summary>정답 보기</summary>

셋 다 **서버 안에 숨은 상태** 때문입니다.

1. 세션을 서버 메모리(또는 서버 로컬 파일)에 둬서, 다른 서버로 가면 세션이 없습니다. → `SESSION_ENGINE`을 DB·`cached_db`로, 캐시는 Redis로. 서버마다 `SECRET_KEY`가 같은지도 확인합니다.
2. throttle 카운터가 `LocMemCache`(프로세스 메모리)라 서버마다 따로 셉니다. → 공유 Redis 캐시.
3. 앱 안 스케줄러가 서버마다 돌아 **3번 실행**됩니다. → Celery beat를 **딱 1개**만 띄우고, 작업도 멱등하게.

```python
CACHES = {"default": {
    "BACKEND": "django.core.cache"
               ".backends.redis.RedisCache",
    "LOCATION": REDIS_URL}}
SESSION_ENGINE = (
    "django.contrib.sessions"
    ".backends.cached_db")
```

스티키 세션(같은 사용자는 같은 서버로)은 1번만 가리는 **임시방편**입니다. 서버가 죽거나 빠지면 그 사용자 세션도 사라집니다.

</details>

---

## Q7. DB 연결이 바닥났다 (Day 50)

web 4대, 각 gunicorn 워커 5개·스레드 4개, Celery 워커 2대(각 동시성 8)입니다. Postgres `max_connections=100`입니다. 필요한 최대 연결 수와 대책은? `CONN_MAX_AGE`를 크게 잡으면 나아질까요?

<details>
<summary>정답 보기</summary>

web: 4 × 5 × 4 = **80**, Celery: 2 × 8 = **16**, 합계 **96**에 관리·마이그레이션 연결을 더하면 100에 닿습니다. 서버를 1대만 더 늘려도 넘칩니다.

대책은 앞에 **PgBouncer**(연결 풀러)를 둬서 수백 개의 클라이언트 연결을 실제 DB 연결 수십 개로 나눠 쓰는 것입니다. 트랜잭션 모드에선 세션 단위 기능(서버 측 커서, `SET`, 일부 prepared statement)을 못 쓰는 점에 주의합니다.

```python
DATABASES["default"].update({
    "CONN_MAX_AGE": 0,
    "DISABLE_SERVER_SIDE_CURSORS": True,
})
```

`CONN_MAX_AGE`를 키우면 연결을 다시 맺는 비용은 줄지만, 스레드마다 연결을 **오래 붙잡고 있어서** 동시 연결 수는 오히려 꽉 찬 상태로 유지됩니다. 숫자를 줄이는 해결책이 아닙니다. 연결 수 = 워커 × 스레드 × 대수 공식을 먼저 계산하는 습관이 핵심입니다.

</details>

---

## Q8. 트랜잭션 안의 읽기 (Day 51)

`DATABASE_ROUTERS`로 읽기는 replica, 쓰기는 default로 보냅니다. 아래 코드에서 `n`이 늘 하나 적게 나옵니다. 왜이고, 어떻게 고치나요?

```python
with transaction.atomic():
    CheckIn.objects.create(goal=g, user=u)
    n = CheckIn.objects.filter(
        goal=g, date=today).count()
```

<details>
<summary>정답 보기</summary>

라우터는 **트랜잭션 중인지 모릅니다**. `create`는 쓰기라 default(primary)로, `count()`는 읽기라 replica로 갑니다. 아직 커밋도 안 된 새 행은 primary 연결 안에만 있으니 replica에선 안 보입니다. 복제 지연까지 더해지면 더 적게 나옵니다.

```python
with transaction.atomic():
    CheckIn.objects.create(goal=g, user=u)
    n = (CheckIn.objects
         .using("default")
         .filter(goal=g, date=today)
         .count())
```

쓰기 흐름 안의 읽기는 `using("default")`로 명시하고, `select_for_update()`도 primary에서 합니다. 트랜잭션 밖이라도 "방금 쓴 사용자"의 읽기는 몇 초간 primary로 보내는 **sticky-after-write**(쿠키 + 미들웨어 + `contextvars`)로 처리합니다.

</details>

---

## Q9. 샤드를 3개에서 4개로 (Day 51)

체크인을 `owner_id % 3`으로 샤드 3개에 나눴습니다. 샤드를 4개로 늘리면 데이터 몇 %를 옮겨야 하나요? 이사량을 줄이는 방법은? 그리고 샤드 키로 `owner_id`를 고른 이유는?

<details>
<summary>정답 보기</summary>

`k % 3 == k % 4`인 키는 12개 중 3개(0, 1, 2)뿐이라 **약 75%**가 이사합니다.

```python-run
keys = range(12000)
moved = sum(k % 3 != k % 4 for k in keys)
print(moved / 12000)
# 출력: 0.75
```

줄이는 방법은 두 가지입니다. **일관된 해싱**(가상 노드를 원 위에 뿌림)은 새 샤드가 가져갈 약 1/4만 옮깁니다. 또는 처음부터 **논리 샤드**를 많이(예: 1024개) 만들고 물리 DB에 묶어 두면, 증설 때 논리 샤드 몇 개를 통째로 옮기면 됩니다.

`owner_id`를 고른 이유는 **대부분의 쿼리가 "내 목표·내 체크인"**이라 샤드 하나에서 끝나기 때문입니다. JOIN과 트랜잭션도 한 샤드 안에서 됩니다. 대가는 "전체 사용자 통계" 같은 쿼리가 모든 샤드를 돌아야 하고, 함께하는 목표처럼 여러 owner에 걸친 데이터를 어디 둘지 정해야 한다는 점입니다.

</details>

---

## Q10. 배지가 두 번, 혹은 유령 배지 (Day 52)

체크인 뷰를 이렇게 바꿨습니다. 배지 소비자는 Redis Streams에서 이벤트를 읽어 배지를 줍니다. 생길 수 있는 문제 두 가지와 해결 구조는?

```python
with transaction.atomic():
    c = CheckIn.objects.create(
        goal=g, user=u)
    r.xadd("checkins",
           {"checkin_id": c.id})
    update_streak(g)
```

<details>
<summary>정답 보기</summary>

1. **유령 이벤트**: XADD 후 `update_streak`에서 예외가 나면 DB는 롤백되는데 이벤트는 이미 나갔습니다. 없는 체크인에 배지가 갑니다. 반대로 커밋 후 발행(`on_commit`)으로 옮기면 그 사이 장애에 **유실**됩니다. DB와 브로커는 한 트랜잭션이 안 되는 **이중 쓰기 문제**입니다.
2. **중복 배지**: 소비자가 배지를 주고 ack 전에 죽으면 같은 이벤트가 **재전달**(at-least-once)되어 배지가 두 번 갑니다.

해결은 **아웃박스 + 멱등 소비자** 한 쌍입니다. 이벤트를 같은 DB의 outbox에 함께 커밋하고, 릴레이가 나중에 XADD합니다.

```python
with transaction.atomic():
    c = CheckIn.objects.create(
        goal=g, user=u)
    update_streak(g)
    Outbox.objects.create(
        topic="checkins", payload={
            "id": uuid.uuid4().hex,
            "checkin_id": c.id})
```

소비자는 `(consumer, event_id)` **유일 제약**이 있는 `ProcessedEvent`를 배지 지급과 같은 트랜잭션에 기록하고, `IntegrityError`면 건너뛴 뒤 ack합니다. 아웃박스가 "유실 없음", 멱등 소비자가 "중복 무해"를 맡습니다.

</details>

---

수고하셨습니다! 몇 개 맞혔는지 채팅으로 알려 주세요. 다음 주에는 **URL 단축기·피드/알림 설계 실습**으로 시스템 디자인을 마무리하고, 마지막 주 **면접 총정리**로 넘어갑니다.
