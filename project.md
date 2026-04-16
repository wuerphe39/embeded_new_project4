# Moodify — Spotify 플레이리스트 심리 분석기

## 프로젝트 개요

| 항목 | 내용 |
|------|------|
| 프로젝트명 | Moodify |
| 기술 스택 | Django, Spotipy, Python-dotenv, Tailwind CSS, Chart.js |
| 핵심 기능 | Spotify 플레이리스트 Audio Features 분석 → 심리 리포트 생성 → 공유 |
| 주요 외부 API | Spotify Web API (OAuth2, Audio Features, Playlists) |

---

## 아키텍처 블록도

```mermaid
graph TD
    A[사용자 브라우저] -->|GET /login| B[Django: LoginView]
    B -->|redirect| C[Spotify OAuth2 인증 페이지]
    C -->|authorization code| D[Django: CallbackView]
    D -->|access_token 저장| E[Django Session / DB]
    D -->|redirect| F[Django: AnalyzeView]

    F -->|플레이리스트 목록 요청| G[Spotipy Client]
    G -->|Spotify API| H[(Spotify Web API)]
    H -->|playlist data| G
    G -->|트랙 리스트 반환| F

    F -->|Audio Features 요청| G
    H -->|audio features data| G
    G -->|features 반환| I[analyze_playlist 함수]

    I -->|평균값 딕셔너리| J[generate_report 함수]
    J -->|심리 리포트 텍스트| K[AnalysisResult 모델 저장]
    K -->|share_id UUID| L[Django: ResultView]

    L -->|템플릿 렌더링| M[result.html]
    M -->|Chart.js 레이더 차트| A
    M -->|클립보드 복사 URL| A

    N[비로그인 사용자] -->|GET /result/share_id| L
```

---

## 전체 플로우

```mermaid
flowchart LR
    subgraph AUTH["🔐 인증 단계"]
        A1["/login"] --> A2["Spotify OAuth 리다이렉트"]
        A2 --> A3["/callback 토큰 수신"]
        A3 --> A4["세션에 access_token 저장"]
    end

    subgraph DATA["📊 데이터 수집"]
        B1["플레이리스트 목록 조회"] --> B2["플레이리스트 선택"]
        B2 --> B3["트랙 목록 수집"]
        B3 --> B4["Audio Features 배치 요청"]
    end

    subgraph ANALYSIS["🧠 분석"]
        C1["5개 지표 평균 계산\n(valence, energy,\ndanceability, tempo,\nacousticness)"] --> C2["조건 분기\n(8~10가지 케이스)"]
        C2 --> C3["심리 리포트 텍스트 생성"]
    end

    subgraph RESULT["🎨 결과"]
        D1["AnalysisResult DB 저장\n(share_id UUID 생성)"] --> D2["결과 페이지 렌더링"]
        D2 --> D3["레이더 차트 시각화"]
        D3 --> D4["공유 URL 클립보드 복사"]
    end

    AUTH --> DATA --> ANALYSIS --> RESULT
```

---

## DB 모델 다이어그램

```mermaid
erDiagram
    AnalysisResult {
        int id PK
        string share_id "UUID, unique"
        string playlist_id "Spotify playlist ID"
        string playlist_name
        string playlist_cover_url
        text report_text
        float valence "0.0 ~ 1.0"
        float energy "0.0 ~ 1.0"
        float danceability "0.0 ~ 1.0"
        float tempo "BPM, 정규화 전 원본값"
        float acousticness "0.0 ~ 1.0"
        datetime created_at "auto_now_add"
    }
```

---

## URL 구조

```mermaid
graph LR
    ROOT["/"] --> LOGIN["/login/\n로그인 시작"]
    ROOT --> CALLBACK["/callback/\nOAuth 콜백"]
    ROOT --> ANALYZE["/analyze/\n플레이리스트 선택 + 분석"]
    ROOT --> RESULT["/result/share_id/\n결과 공유 페이지"]
    ROOT --> LOGOUT["/logout/\n로그아웃 + 세션 삭제"]
```

---

## 스텝별 세부 계획

---

### STEP 1 — 프로젝트 초기 세팅

**목표:** Django 프로젝트 뼈대 구성 및 환경 변수 설정

#### 작업 목록
- [ ] `django-admin startproject moodify` 실행
- [ ] `python manage.py startapp analyzer` 실행
- [ ] `requirements.txt` 작성
- [ ] `.env` 파일 생성 (아래 변수 포함)
- [ ] `settings.py`에서 `load_dotenv()` 호출 및 환경변수 연결
- [ ] `analyzer` 앱을 `INSTALLED_APPS`에 등록
- [ ] `python manage.py runserver` 정상 실행 확인

#### 파일 구조
```
moodify/
├── moodify/
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── analyzer/
│   ├── views.py
│   ├── urls.py
│   ├── models.py
│   ├── services/
│   │   ├── spotify_client.py   # Spotipy 클라이언트 초기화
│   │   ├── analysis.py         # Audio Features 분석 함수
│   │   └── report.py           # 심리 리포트 생성 함수
│   └── templates/
│       └── analyzer/
│           ├── base.html
│           ├── analyze.html    # 플레이리스트 선택
│           └── result.html     # 결과 페이지
├── .env
├── .gitignore                  # .env 반드시 포함
└── requirements.txt
```

#### requirements.txt
```
django>=4.2
spotipy>=2.23
python-dotenv>=1.0
```

#### .env 구조
```
SPOTIFY_CLIENT_ID=your_client_id
SPOTIFY_CLIENT_SECRET=your_client_secret
SPOTIFY_REDIRECT_URI=http://localhost:8000/callback/
DJANGO_SECRET_KEY=your_django_secret_key
DEBUG=True
```

**완료 기준:** `python manage.py runserver` 후 `http://127.0.0.1:8000` 정상 접속

---

### STEP 2 — Spotify OAuth 로그인 연동

**목표:** Spotipy OAuth2 흐름 구현 및 토큰 세션 저장

#### 작업 목록
- [ ] `spotify_client.py`에 `SpotifyOAuth` 인스턴스 생성 (cache_handler 지정)
- [ ] `/login/` 뷰: `auth_url` 생성 후 리다이렉트
- [ ] `/callback/` 뷰: `code` 파라미터로 토큰 교환, 세션 저장
- [ ] `/logout/` 뷰: 세션 flush 및 캐시 파일 삭제
- [ ] 로그인 상태 체크 데코레이터 or 유틸 함수 작성
- [ ] `analyzer/urls.py` 작성 후 `moodify/urls.py`에 include

#### 주의사항
- `SpotifyOAuth`의 기본 캐시 파일(`.cache`)은 단일 유저 기준 → 다중 유저 대응 시 `FlaskSessionCacheHandler` 대신 커스텀 `DjangoSessionCacheHandler` 구현 필요
- scope 명시: `playlist-read-private user-top-read`
- Spotify Developer Dashboard에서 Redirect URI 등록 필수

#### 흐름
```mermaid
sequenceDiagram
    participant U as 사용자
    participant D as Django
    participant S as Spotify

    U->>D: GET /login/
    D->>S: auth_url 생성 (client_id, scope, redirect_uri)
    D-->>U: redirect to Spotify
    U->>S: 로그인 + 권한 승인
    S-->>U: redirect to /callback/?code=xxx
    U->>D: GET /callback/?code=xxx
    D->>S: code → access_token 교환
    S-->>D: access_token + refresh_token
    D->>D: 세션에 토큰 저장
    D-->>U: redirect to /analyze/
```

**완료 기준:** Spotify 계정으로 로그인 후 `/analyze/`로 정상 이동

---

### STEP 3 — 플레이리스트 불러오기 + 분석

**목표:** 사용자 플레이리스트 조회 및 Audio Features 평균값 계산

#### 작업 목록
- [ ] `analysis.py`에 `get_user_playlists(sp)` 함수 작성
- [ ] `analysis.py`에 `get_track_ids(sp, playlist_id)` 함수 작성
- [ ] `analysis.py`에 `get_audio_features(sp, track_ids)` 함수 작성 (100개 배치 처리)
- [ ] `analysis.py`에 `analyze_playlist(sp, playlist_id)` 함수 작성 (평균값 딕셔너리 반환)
- [ ] `AnalyzeView`에서 POST 처리: 선택된 playlist_id로 분석 실행
- [ ] `analyze.html` 템플릿: 플레이리스트 목록 카드 UI

#### 반환 딕셔너리 형식
```python
{
    "valence": 0.65,
    "energy": 0.72,
    "danceability": 0.58,
    "tempo": 128.4,        # 원본 BPM
    "acousticness": 0.21,
    "track_count": 42,     # 분석된 트랙 수
    "playlist_name": "My Playlist",
    "playlist_cover_url": "https://..."
}
```

#### 주의사항
- **Audio Features API 접근 권한 확인 필수** — Spotify Developer Dashboard에서 Extended Quota Mode 신청 필요
- `track_ids`가 100개 초과 시 100개 단위로 배치 분할 필요
- `None` 반환되는 트랙(로컬 파일 등) 필터링 필요

**완료 기준:** 콘솔에 분석 수치 딕셔너리 정상 출력

---

### STEP 4 — 심리 리포트 텍스트 생성

**목표:** Audio Features 평균값 기반 개성 있는 심리 리포트 생성

#### 작업 목록
- [ ] `report.py`에 `generate_report(features: dict) -> str` 함수 작성
- [ ] 8~10가지 조건 케이스 구현 (우선순위 명시)
- [ ] 단위 테스트용 샘플 데이터로 각 케이스 출력 확인

#### 조건 케이스 (우선순위 순)

| 우선순위 | 조건 | 리포트 텍스트 |
|---------|------|--------------|
| 1 | valence < 0.3 AND energy < 0.4 | "당신은 요즘 번아웃 직전입니다. 조용히 혼자 있고 싶은 날들이죠." |
| 2 | valence > 0.7 AND energy > 0.7 | "에너지 넘치는 당신, 요즘 인생 최전성기 아닌가요?" |
| 3 | valence < 0.4 AND energy > 0.6 | "감정은 복잡한데 몸은 움직이고 싶은 상태. 화나서 운동하는 타입." |
| 4 | valence > 0.6 AND energy < 0.4 | "여유롭고 평화로운 마음. 햇살 좋은 오후를 즐기는 중." |
| 5 | danceability > 0.7 | "몸이 먼저 반응하는 타입. 스트레스는 춤으로 푸는 스타일." |
| 6 | tempo > 140 | "빠른 비트 중독자. 멈추면 불안한 사람." |
| 7 | acousticness > 0.6 | "감성 충만. 카페 창가 자리를 좋아할 것 같아요." |
| 8 | tempo < 80 AND acousticness > 0.4 | "느리고 감성적인 것들에 끌리는 중. 요즘 감정 정리가 필요한 시기." |
| 9 | energy > 0.7 AND danceability < 0.4 | "에너지는 넘치지만 혼자만의 방식으로 분출하는 타입." |
| 10 | default | "당신의 플레이리스트는 다양한 감정이 공존하는 복잡한 내면을 보여줘요." |

#### 주의사항
- 조건은 `if/elif` 체인으로 구현, **위 우선순위 순서 유지**
- `tempo` 정규화: 차트용은 별도 처리, 리포트 조건에서는 원본 BPM 사용

**완료 기준:** 각 케이스 입력값에 따라 다른 리포트 텍스트 반환 확인

---

### STEP 5 — 결과 페이지 UI

**목표:** 다크모드 감성의 분석 결과 페이지 구현

#### 작업 목록
- [ ] `base.html`: Tailwind CSS CDN + Chart.js CDN 로드
- [ ] `result.html` 구현 (아래 섹션 포함)
- [ ] tempo 정규화 로직 (0~250 BPM → 0~1): `tempo_normalized = min(tempo / 250, 1.0)`
- [ ] Chart.js 레이더 차트 JavaScript 작성
- [ ] 클립보드 복사 버튼 JavaScript 작성

#### result.html 섹션 구성

```
┌─────────────────────────────────────────┐
│  [플레이리스트 커버 이미지]  플레이리스트 이름  │  ← 상단
│  트랙 수 | 분석일시                         │
├─────────────────────────────────────────┤
│                                          │
│   "에너지 넘치는 당신,                     │  ← 중앙 (크게)
│    요즘 인생 최전성기 아닌가요?"             │
│                                          │
├─────────────────────────────────────────┤
│         [레이더 차트]                      │  ← 하단
│  valence / energy / danceability         │
│  acousticness / tempo(정규화)             │
├─────────────────────────────────────────┤
│         [결과 공유하기 버튼]               │  ← 푸터
└─────────────────────────────────────────┘
```

#### 디자인 가이드
- 배경: `#0f0f0f` (딥 블랙)
- 강조색: `#1DB954` (Spotify 그린)
- 텍스트: `#ffffff` / `#b3b3b3`
- 폰트: Pretendard 또는 Noto Sans KR
- 레이더 차트 색상: 반투명 Spotify 그린

**완료 기준:** 브라우저에서 결과 페이지 시각적으로 완성 확인

---

### STEP 6 — 공유 기능 + 마무리

**목표:** 분석 결과 DB 저장 및 공유 URL 기능 구현

#### 작업 목록
- [ ] `AnalysisResult` 모델 작성 (아래 필드)
- [ ] `python manage.py makemigrations && python manage.py migrate` 실행
- [ ] `AnalyzeView`에서 분석 완료 후 DB 저장 + `share_id` 생성
- [ ] `/result/<share_id>/` 뷰: 인증 없이 접근 가능 (로그인 데코레이터 제외)
- [ ] 공유 URL 클립보드 복사 JavaScript 구현
- [ ] `admin.py`에 `AnalysisResult` 등록

#### AnalysisResult 모델
```python
import uuid
from django.db import models

class AnalysisResult(models.Model):
    share_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    playlist_id = models.CharField(max_length=100)
    playlist_name = models.CharField(max_length=255)
    playlist_cover_url = models.URLField(blank=True)
    report_text = models.TextField()
    valence = models.FloatField()
    energy = models.FloatField()
    danceability = models.FloatField()
    tempo = models.FloatField()
    acousticness = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.playlist_name} ({self.share_id})"
```

#### 공유 흐름
```mermaid
sequenceDiagram
    participant U as 사용자
    participant D as Django
    participant DB as Database
    participant F as 친구

    U->>D: 플레이리스트 선택 + 분석 요청
    D->>DB: AnalysisResult 저장 (share_id 생성)
    DB-->>D: share_id 반환
    D-->>U: /result/share_id/ 로 redirect
    U->>U: "공유하기" 버튼 클릭
    U->>U: URL 클립보드 복사
    U->>F: URL 전달
    F->>D: GET /result/share_id/
    D->>DB: share_id로 결과 조회
    DB-->>D: AnalysisResult 반환
    D-->>F: 결과 페이지 렌더링
```

**완료 기준:** 공유 링크로 비로그인 상태에서 결과 페이지 접근 가능

---

## 리스크 및 대응

| 리스크 | 심각도 | 대응 방안 |
|--------|--------|----------|
| Audio Features API 접근 제한 | 높음 | Spotify Developer Dashboard에서 Extended Quota Mode 신청 선행 |
| 다중 유저 토큰 캐시 충돌 | 중간 | 커스텀 `CacheHandler` 구현으로 세션별 토큰 분리 |
| 토큰 만료 (1시간) | 중간 | `refresh_access_token()` 자동 갱신 로직 추가 |
| 빈 플레이리스트 / 로컬 파일 | 낮음 | `None` 필터링 + 최소 트랙 수 검증 |
| Redirect URI 불일치 | 낮음 | 로컬/배포 환경별 `.env` 분리 관리 |

---

## 개발 순서 요약

```mermaid
gantt
    title Moodify 개발 계획
    dateFormat  YYYY-MM-DD
    section 기반
    STEP 1: 프로젝트 세팅     :s1, 2026-04-16, 1d
    section 인증
    STEP 2: OAuth 로그인       :s2, after s1, 1d
    section 기능
    STEP 3: 플레이리스트 분석  :s3, after s2, 2d
    STEP 4: 심리 리포트 생성   :s4, after s3, 1d
    section UI
    STEP 5: 결과 페이지 UI     :s5, after s4, 2d
    section 마무리
    STEP 6: 공유 기능          :s6, after s5, 1d
```
