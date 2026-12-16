# 제조 품질 현황 대시보드

AI 비전검사 PoC 준비를 위한 품질 데이터 모니터링용 Streamlit 샘플 프로젝트입니다.

## 주요 기능

- CSV 파일 업로드
- CSV 업로드가 없을 때 기본 샘플 데이터 자동 생성
- 전체 검사, 정상, 불량, 불량률 KPI 표시
- 날짜별 검사 건수 선그래프
- 불량 유형별 발생 건수 막대그래프
- 날짜, 제품 ID, OK/NG 결과 필터
- 전체 데이터 미리보기
- 최근 검사 결과 10건 표시

## 프로젝트 구조

```text
manufacturing-quality-dashboard/
├── app.py
├── requirements.txt
└── README.md
```

## 데이터 형식

CSV 파일에는 아래 5개 컬럼이 필요합니다.

| 컬럼명 | 설명 | 예시 |
|---|---|---|
| inspection_date | 검사 날짜 | 2026-10-01 |
| product_id | 제품 ID | P001 |
| result | 검사 결과 | OK 또는 NG |
| defect_type | 불량 유형 | Scratch 또는 None |
| confidence | 모델 신뢰도 | 0.98 |

예시 CSV:

```csv
inspection_date,product_id,result,defect_type,confidence
2026-10-01,P001,OK,None,0.98
2026-10-01,P002,NG,Scratch,0.91
2026-10-02,P003,OK,None,0.96
2026-10-02,P004,NG,Crack,0.88
```

- `result`는 `OK` 또는 `NG`를 사용합니다.
- `confidence`는 0~1 사이의 숫자를 권장합니다.
- 정상/불량 수량은 별도 수량 컬럼이 없으므로 검사 기록 건수로 계산합니다.
- 불량률은 `NG 검사 건수 / 전체 검사 건수 × 100`으로 계산합니다.

## 1. 로컬 실행 방법 (Windows 11)

### 사전 준비

- Python 설치
- VS Code 설치
- VS Code 터미널에서 프로젝트 폴더 열기

### 가상환경 생성

PowerShell 터미널에서 실행합니다.

```powershell
python -m venv .venv
```

가상환경 활성화:

```powershell
.\.venv\Scripts\Activate.ps1
```

PowerShell 실행 정책 오류가 발생하면 현재 터미널 세션에 한해 다음 명령을 실행한 뒤 다시 활성화합니다.

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### 라이브러리 설치

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 앱 실행

```powershell
streamlit run app.py
```

브라우저에서 아래 주소로 접속합니다.

http://localhost:8501

## 2. GitHub 업로드 방법

Git이 설치되어 있는지 확인합니다.

```powershell
git --version
```

GitHub에서 새 Repository를 만들고 저장소 이름을 `manufacturing-quality-dashboard`로 지정합니다.

프로젝트 폴더에서 다음 명령을 실행합니다. 아래 URL의 `YOUR_GITHUB_ID`는 본인의 GitHub 사용자 이름으로 바꿉니다.

```powershell
git init
git add app.py requirements.txt README.md
git commit -m "Create manufacturing quality dashboard"
git branch -M main
git remote add origin https://github.com/YOUR_GITHUB_ID/manufacturing-quality-dashboard.git
git push -u origin main
```

이미 `origin` 원격 저장소가 등록되어 있다면 `git remote add origin ...`은 다시 실행하지 않습니다.

## 3. Streamlit Community Cloud 배포

1. https://share.streamlit.io/ 에 접속합니다.
2. GitHub 계정으로 로그인합니다.
3. **Create app** 또는 **New app**을 선택합니다.
4. 방금 만든 GitHub Repository를 선택합니다.
5. Branch는 `main`으로 지정합니다.
6. Main file path는 `app.py`로 지정합니다.
7. Deploy를 누릅니다.

Community Cloud가 `requirements.txt`를 읽어 필요한 패키지를 설치하고 앱을 실행합니다.

## 4. 코드 수정 후 재배포

로컬에서 코드를 수정한 뒤 아래 명령으로 GitHub에 올립니다.

```powershell
git add .
git commit -m "Update dashboard"
git push
```

GitHub 변경사항이 감지되면 Streamlit Community Cloud 앱이 업데이트됩니다.

## 5. 오류가 발생할 때 확인할 사항

- `streamlit` 명령을 찾을 수 없으면 가상환경이 활성화되었는지 확인하고 `python -m pip install -r requirements.txt`를 실행합니다.
- CSV 컬럼 오류가 발생하면 컬럼 이름이 위의 필수 컬럼과 정확히 일치하는지 확인합니다.
- 날짜가 표시되지 않으면 `YYYY-MM-DD` 형식인지 확인합니다.
- 검사 결과는 `OK` 또는 `NG`인지 확인합니다. 대소문자는 자동으로 정리됩니다.
- Community Cloud 배포가 실패하면 앱의 로그에서 패키지 설치 및 Python 오류를 확인합니다.

## 6. 비전검사 PoC로 확장할 때

1. **실제 검사 결과 연결:** 샘플 데이터 생성 부분을 실제 비전검사 프로그램의 결과 CSV로 교체합니다.
2. **이미지 경로 및 판정 결과 추가:** 원본 이미지, 검사 이미지, 바운딩 박스 또는 세그멘테이션 결과 정보를 연결합니다.
3. **Confidence 분석:** 불량 유형별 confidence 분포와 판정 임계값을 분석합니다.
4. **검사 이력 저장:** 데이터베이스나 파일 저장소를 도입해 여러 번 실행해도 검사 이력이 유지되도록 합니다.
5. **품질 지표 확장:** 제품별 불량률, 시간대별 불량 추이, 오검출 및 미검출 평가 지표를 추가합니다.

---

이 프로젝트는 학습 및 PoC 준비용 예제이며, 실제 제조 품질 판정 시스템으로 사용하기 전에는 데이터 검증과 운영 환경에 대한 추가 검토가 필요합니다.
