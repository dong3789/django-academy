# 9주차 퀴즈 · 설계 실습·면접 총정리 (Day 53~59)

> Day 53~59(URL 단축기, 피드/알림, Python 면접, Django/DRF 면접, DB·네트워크·OS, 코딩테스트, 모의 면접·이력서)를 점검하는 10문제입니다.
> 답을 생각해 본 뒤 `<details>`를 열어 확인하세요.
> 채점·점수는 채팅으로 알려 주시면 기록해 둡니다.

---

## Q1. 짧은 코드를 어떻게 만들까 (Day 53)

Goals 공유 링크를 짧게 만들려고 DB의 자동 증가 id를 그대로 base62로 바꿨습니다. 7자리 base62의 코드 공간은 대략 얼마이고, 이 방식의 보안상 약점은 무엇인가요?

```python-run
print(f"{62 ** 7:,}")
```

<details>
<summary>정답 보기</summary>

62^7 = **3,521,614,606,208**, 약 3.5조 개입니다. 공간은 넉넉해요.

약점은 **열거 공격**입니다. id가 1, 2, 3…으로 늘어나니 코드도 순서대로 나옵니다. 내 링크 코드에서 한 글자만 바꿔 보면 **남의 공유 목표**가 줄줄이 보여요. 서비스 규모(가입자 수·하루 생성량)도 새어 나갑니다.

대안:

```python
import secrets
code = "".join(
    secrets.choice(ALPHABET)
    for _ in range(7))
```

`random`이 아닌 `secrets`(암호학적 난수)를 쓰고, `code`에 **유일 제약**을 건 뒤 `IntegrityError`면 다시 뽑습니다. 또는 id를 Feistel·Sqids로 섞어 순서를 감춥니다. 비공개 목표라면 코드가 길어도 권한 검사는 따로 해야 해요.

</details>

---

## Q2. 301이냐 302냐 (Day 53)

마케팅 팀이 "링크 클릭 수를 정확히 세 주세요"라고 합니다. 리다이렉트를 301(영구)로 하면 무슨 문제가 생기나요?

<details>
<summary>정답 보기</summary>

**301은 브라우저가 캐시**합니다. 같은 사용자가 두 번째로 누르면 브라우저가 서버에 묻지 않고 바로 원래 URL로 갑니다. 그래서 **클릭이 서버에 안 찍혀** 집계가 줄어요.

- 클릭을 세야 하면 **302**(또는 307)로 매번 서버를 거치게 합니다.
- 서버 부하를 줄이는 게 더 중요하면 301이 유리합니다.

이것이 "분석 정확도 vs 서버 부하"의 트레이드오프입니다. 클릭 기록 자체는 요청 안에서 DB에 `UPDATE ... +1`하면 핫 로우 락 경합이 생기니, 이벤트로 흘려 **배치 집계**합니다.

</details>

---

## Q3. 팔로워 200만 명의 셀럽 (Day 54)

Goals 피드를 fan-out on write(쓸 때 팔로워 인박스에 다 밀어 넣기)로 만들었습니다. 팔로워 200만 명인 사용자가 체크인하면 어떻게 되나요? 어떻게 고치나요?

<details>
<summary>정답 보기</summary>

체크인 **1번이 인박스 쓰기 200만 번**이 됩니다(쓰기 증폭). 큐가 밀려 다른 사람 피드까지 늦어지고, 대부분은 접속도 안 하는 팔로워에게 쓰는 낭비예요.

**하이브리드**로 고칩니다.

1. 일반 사용자 → 쓸 때 푸시(fan-out on write). 읽기가 빠릅니다.
2. 팔로워가 많은 "셀럽" → 푸시하지 않고, **읽을 때 끌어와 병합**(fan-out on read).
3. 오래 접속 안 한 사용자 인박스는 아예 채우지 않고, 접속 시 다시 만듭니다(lazy 재구성).

읽을 때 여러 정렬된 목록을 합치는 건 `heapq.merge`(k-way 병합, O(n log k))로 합니다.

</details>

---

## Q4. 피드를 내리는데 같은 글이 또 (Day 54)

피드를 `?page=2`(offset) 방식으로 내렸더니, 그사이 새 글이 올라오면 **같은 글이 두 번** 보입니다. 왜 그렇고, 어떻게 고치나요?

<details>
<summary>정답 보기</summary>

offset은 "앞에서 20개 건너뛰기"입니다. 1페이지를 본 뒤 새 글 3개가 맨 앞에 들어오면 전체가 3칸씩 밀려서, 1페이지 끝 3개가 **2페이지 앞에 다시** 나와요. 또 offset이 클수록 DB가 건너뛸 행을 다 읽어 느려집니다.

**커서 페이지네이션**으로 바꿉니다. "마지막으로 본 `(created, id)`보다 작은 것"부터 가져와요.

```python
qs = (Post.objects
      .filter(created__lte=c)
      .exclude(created=c, id__gte=i)
      .order_by("-created", "-id")[:20])
```

DRF에서는 `CursorPagination`이 이걸 해 줍니다. `id`를 함께 정렬 키로 쓰는 이유는 `created`가 같은 글이 있어도 순서가 흔들리지 않게 하기 위해서예요.

</details>

---

## Q5. 목표마다 태그가 쌓인다 (Day 55)

아래 함수를 두 번 부르면 출력은 무엇일까요? 왜 그런가요?

```python-run
def add_tag(tag, tags=[]):
    tags.append(tag)
    return tags
print(add_tag("운동"))
print(add_tag("독서"))
```

<details>
<summary>정답 보기</summary>

`['운동']`, 그다음 `['운동', '독서']`입니다.

기본 인자는 **함수를 정의할 때 딱 한 번** 만들어집니다. 그래서 모든 호출이 같은 리스트 하나를 공유해요. JS는 호출할 때마다 기본값을 새로 평가해서 이런 일이 없습니다.

```python-run
def add_tag(tag, tags=None):
    if tags is None:
        tags = []
    tags.append(tag)
    return tags
print(add_tag("운동"), add_tag("독서"))
```

가변 객체(list·dict·set)는 기본값으로 두지 말고 `None`을 표지(sentinel)로 씁니다.

</details>

---

## Q6. 쿼리가 101번 (Day 56)

목표 100개 목록 API에서 쿼리가 101번 나갑니다. 시리얼라이저가 `goal.owner.username`과 `goal.tags`(M2M)를 씁니다. 각각 무엇으로 고치고, 둘은 SQL이 어떻게 다른가요?

<details>
<summary>정답 보기</summary>

N+1 문제입니다. 목록 1번 + 목표마다 관련 객체 1번씩.

```python
qs = (Goal.objects
      .select_related("owner")
      .prefetch_related("tags"))
```

| 도구 | 대상 | SQL |
|---|---|---|
| select_related | FK·1:1 | JOIN 한 번 |
| prefetch_related | M2M·역방향 | 별도 IN 쿼리 |

M2M을 JOIN하면 목표 1개가 태그 수만큼 행으로 불어나서, 따로 `WHERE id IN (...)` 한 번으로 가져와 파이썬에서 붙입니다. 결과는 쿼리 **2번**(목표+owner JOIN 1번, 태그 1번). 테스트에서 `assertNumQueries(2)`로 회귀를 막아요.

</details>

---

## Q7. 인덱스가 있는데 왜 느리지 (Day 57)

`Meta.indexes`에 `(owner, created_at)` 복합 인덱스가 있습니다. 아래 두 쿼리 중 인덱스를 잘 타는 쪽은?

```python
# A
Goal.objects.filter(owner=u).order_by(
    "-created_at")
# B
Goal.objects.filter(created_at__gte=d)
```

<details>
<summary>정답 보기</summary>

**A**입니다. 복합 인덱스는 전화번호부처럼 **왼쪽 컬럼부터** 정렬돼 있어요(leftmost prefix). A는 `owner`로 범위를 좁히고, 그 안이 이미 `created_at` 순이라 정렬도 공짜입니다.

B는 맨 왼쪽 `owner` 조건이 없어서 이 인덱스를 효율적으로 못 씁니다. 보통 Seq Scan이 나와요. B가 자주 쓰이면 `created_at` 단독 인덱스를 추가합니다.

확인은 추측 말고 `qs.explain()`으로 합니다. 규칙: **같다(=) 조건 컬럼 먼저, 범위·정렬 컬럼은 뒤로.**

</details>

---

## Q8. 워커 4개의 함정 (Day 57)

Gunicorn `--workers 4`로 띄운 Goals에서 로그인 실패 횟수를 모듈 전역 dict에 세서 5번이면 잠급니다. 무엇이 잘못됐나요?

<details>
<summary>정답 보기</summary>

워커는 **프로세스**입니다. 프로세스는 메모리를 공유하지 않아서 워커마다 자기 dict를 따로 가져요. 요청이 4개 워커로 흩어지면 워커마다 4번씩, **최대 16번**까지 시도해도 안 잠길 수 있습니다. 서버가 여러 대면 더 심해지고, 재시작하면 기록이 사라져요.

공유 상태는 프로세스 밖에 둡니다.

```python
cache.add(key, 0, timeout=900)
n = cache.incr(key)
if n >= 5:
    lock_account(user)
```

Redis 같은 공유 캐시에서 원자적 `INCR`로 셉니다(`add`는 키가 없을 때만 만들어 만료 시간을 겁니다). Node의 `cluster`나 PM2도 똑같은 함정이 있어요. "프로세스 안 전역 변수에 상태를 두지 않는다"가 무상태 서버(Day 50)의 기본입니다.

</details>

---

## Q9. 운동 시간 상위 3명 (Day 58)

사용자 100만 명의 이번 주 운동 시간에서 상위 3명을 뽑습니다. 결과를 맞혀 보고, 전체 정렬보다 나은 이유를 말해 보세요.

```python-run
import heapq
mins = {"a": 90, "b": 30, "c": 150,
        "d": 60, "e": 120}
top = heapq.nlargest(
    3, mins.items(), key=lambda x: x[1])
print([k for k, _ in top])
```

<details>
<summary>정답 보기</summary>

`['c', 'e', 'a']`입니다.

`nlargest`는 내부적으로 **크기 k짜리 최소 힙**을 유지합니다. 새 값이 힙의 최솟값보다 크면 최솟값을 밀어내요. 그래서 시간은 **O(n log k)**, 메모리는 **O(k)**입니다.

전체 정렬은 O(n log n)에 n개를 다 메모리에 둡니다. k=3이면 log k가 아주 작아 거의 O(n)이고, 데이터가 스트림으로 흘러와도 쓸 수 있어요. JS에는 내장 힙이 없어서 직접 구현하거나 라이브러리를 씁니다.

</details>

---

## Q10. 이력서 한 줄 고치기 (Day 59)

아래 bullet을 면접관이 더 묻고 싶게 고쳐 보세요. 무엇이 빠졌나요?

```text
Redis를 사용하여 캐시 기능 구현
```

<details>
<summary>정답 보기</summary>

빠진 것: **왜(문제)**, **무엇을 어떻게(방법)**, **얼마나(직접 측정한 결과)**.

예시 답안(숫자는 내가 실제로 잰 값으로):

```text
대시보드 집계 API에 cache-aside를
도입하고 저장 시 키 무효화로 일관성
유지, p95 620→90ms·DB 쿼리 70% 감소
```

이 한 줄이 꼬리질문 사다리를 만듭니다. "무효화는 언제 하나요?" → "캐시 스탬피드는?" → "서버가 3대면 LocMemCache는요?"(Day 50) → "Redis가 죽으면?" 이 4칸까지 답할 수 있을 때만 이력서에 쓰세요. 지어낸 숫자는 절대 쓰지 않습니다.

</details>
