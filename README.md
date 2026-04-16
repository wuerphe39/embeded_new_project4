# Moodify 🎵

Spotify 플레이리스트를 분석해 심리 리포트를 생성하는 Django 웹앱

---

## 프로젝트 소개

사용자의 Spotify 플레이리스트를 선택하면 트랙들의 Audio Features(valence, energy, danceability, tempo, acousticness)를 분석하여 개성 있는 심리 리포트와 레이더 차트를 보여줍니다. 결과는 고유 URL로 공유할 수 있습니다.

---

## 기술 스택

| 분류 | 기술 |
|------|------|
| Backend | Django 6.0.4 |
| Spotify 연동 | Spotipy 2.26.0 |
| 환경변수 | python-dotenv |
| Frontend | Tailwind CSS (CDN), Chart.js |
| DB | SQLite3 |

---

## 폴더 구조

```
moodify/
├── moodify/
│   ├── settings.py
│   └── urls.py
├── analyzer/
│   ├── views.py          # 뷰 (login, callback, analyze, result, logout)
│   ├── models.py         # AnalysisResult 모델
│   ├── urls.py           # URL 라우팅
│   ├── admin.py
│   ├── services/
│   │   ├── spotify_client.py   # Spotipy OAuth 클라이언트
│   │   ├── analysis.py         # Audio Features 분석 함수
│   │   └── report.py           # 심리 리포트 생성 함수
│   └── templates/
│       └── analyzer/
│           ├── base.html
│           ├── analyze.html    # 플레이리스트 선택 페이지
│           └── result.html     # 분석 결과 페이지
├── .env                  # 환경변수 (git 제외)
├── .gitignore
├── requirements.txt
└── manage.py
```

---

## 주요 기능

### 1. Spotify OAuth2 로그인
- `/login/` → Spotify 인증 페이지 리다이렉트
- `/callback/` → 토큰 수신 후 세션 저장
- 다중 유저 토큰 충돌 방지를 위한 `DjangoSessionCacheHandler` 구현
- 토큰 만료 시 자동 갱신

### 2. 플레이리스트 분석
- 사용자의 플레이리스트 목록 조회
- 선택한 플레이리스트의 전체 트랙 Audio Features 수집 (100개 배치 처리)
- 5가지 지표 평균값 계산: `valence`, `energy`, `danceability`, `tempo`, `acousticness`

### 3. 심리 리포트 생성
10가지 조건 케이스로 개성 있는 리포트 텍스트 생성

| 조건 | 리포트 |
|------|--------|
| valence < 0.3 AND energy < 0.4 | 번아웃 직전 |
| valence > 0.7 AND energy > 0.7 | 인생 최전성기 |
| valence < 0.4 AND energy > 0.6 | 화나서 운동하는 타입 |
| valence > 0.6 AND energy < 0.4 | 여유로운 평화 |
| danceability > 0.7 | 댄스 중독 |
| tempo > 140 | 빠른 비트 중독자 |
| acousticness > 0.6 | 감성 카페 |
| tempo < 80 AND acousticness > 0.4 | 느리고 감성적 |
| energy > 0.7 AND danceability < 0.4 | 혼자만의 에너지 |
| default | 복잡한 내면 |

### 4. 결과 페이지 (다크모드)
- 플레이리스트 커버 이미지 + 이름
- 심리 리포트 텍스트 (Spotify 그린 강조)
- Chart.js 레이더 차트 (tempo는 0~250 BPM → 0~1 정규화)
- 5가지 지표 수치 바

### 5. 공유 기능
- 분석 결과 DB 저장 (`AnalysisResult` 모델, UUID share_id)
- `/result/<share_id>/` 로 비로그인 상태에서도 접근 가능
- 클립보드 복사 버튼

---

## URL 구조

| URL | 기능 |
|-----|------|
| `/` | `/login/`으로 리다이렉트 |
| `/login/` | Spotify 로그인 시작 |
| `/callback/` | OAuth 콜백 (토큰 수신) |
| `/analyze/` | 플레이리스트 선택 + 분석 실행 |
| `/result/<share_id>/` | 분석 결과 공유 페이지 |
| `/logout/` | 로그아웃 |

---

## 설치 및 실행

### 1. 패키지 설치

```bash
pip install -r requirements.txt
```

### 2. 환경변수 설정

`.env` 파일 생성:

```
SPOTIFY_CLIENT_ID=your_client_id
SPOTIFY_CLIENT_SECRET=your_client_secret
SPOTIFY_REDIRECT_URI=http://127.0.0.1:8000/callback/
DJANGO_SECRET_KEY=your_secret_key
DEBUG=True
```

### 3. Spotify Developer 설정

1. [Spotify Developer Dashboard](https://developer.spotify.com/dashboard) 에서 앱 생성
2. Redirect URI에 `http://127.0.0.1:8000/callback/` 등록
3. User Management에서 본인 계정 이메일 등록 (Development 모드)
4. **Spotify Premium 계정 필요** (Web API 사용 조건)

### 4. DB 마이그레이션

```bash
python manage.py migrate
```

### 5. 서버 실행

```bash
python manage.py runserver
```

접속 주소: `http://127.0.0.1:8000` (`localhost` 아닌 `127.0.0.1` 사용)

---

## 주의사항

- **Spotify Premium 필수**: 2024년 말부터 Web API 사용 시 앱 소유자 Premium 구독 필요
- **Redirect URI 정확히 일치**: `.env`와 Spotify 대시보드의 URI가 동일해야 함 (`127.0.0.1` vs `localhost` 구분)
- `.env` 파일은 절대 git에 올리지 않도록 `.gitignore`에 포함되어 있음

---

## 디자인 가이드

| 항목 | 값 |
|------|-----|
| 배경 | `#0f0f0f` |
| 강조색 | `#1DB954` (Spotify Green) |
| 텍스트 | `#ffffff` / `#b3b3b3` |
| 폰트 | Noto Sans KR |
