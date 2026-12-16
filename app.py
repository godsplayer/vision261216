import random
from datetime import date, timedelta

import pandas as pd
import streamlit as st


# ---------------------------------------------
# 1. 페이지 설정
# ---------------------------------------------
st.set_page_config(
    page_title="제조 품질 현황 대시보드",
    page_icon="🏭",
    layout="wide",
)

st.title("🏭 제조 품질 현황 대시보드")
st.caption("AI 비전검사 PoC 준비를 위한 품질 데이터 모니터링")


# ---------------------------------------------
# 2. 기본 샘플 데이터 생성
# ---------------------------------------------
def create_sample_data():
    """CSV 업로드 없이도 대시보드를 확인할 수 있는 샘플 데이터를 만든다."""
    random.seed(42)

    defect_types = ["Scratch", "Crack", "Dent", "Contamination"]
    rows = []

    # 예시 데이터와 동일한 2026년 10월 기간을 사용한다.
    start_date = date(2026, 10, 1)

    for i in range(120):
        inspection_date = start_date + timedelta(days=i % 30)
        result = random.choices(["OK", "NG"], weights=[90, 10])[0]

        if result == "NG":
            defect_type = random.choice(defect_types)
            confidence = round(random.uniform(0.80, 0.99), 2)
        else:
            defect_type = "None"
            confidence = round(random.uniform(0.90, 0.999), 2)

        rows.append(
            {
                "inspection_date": inspection_date,
                "product_id": f"P{(i % 12) + 1:03d}",
                "result": result,
                "defect_type": defect_type,
                "confidence": confidence,
            }
        )

    return pd.DataFrame(rows)


# ---------------------------------------------
# 3. CSV 업로드 및 데이터 불러오기
# ---------------------------------------------
REQUIRED_COLUMNS = [
    "inspection_date",
    "product_id",
    "result",
    "defect_type",
    "confidence",
]

st.sidebar.header("🔎 데이터 및 필터")

uploaded_file = st.sidebar.file_uploader(
    "CSV 파일 업로드",
    type=["csv"],
    help="필수 컬럼: inspection_date, product_id, result, defect_type, confidence",
)

if uploaded_file is not None:
    try:
        try:
            source_df = pd.read_csv(uploaded_file, encoding="utf-8-sig")
        except UnicodeDecodeError:
            uploaded_file.seek(0)
            source_df = pd.read_csv(uploaded_file, encoding="cp949")
        st.sidebar.success("CSV 파일을 불러왔습니다.")
    except Exception as error:
        st.error(f"CSV 파일을 읽는 중 오류가 발생했습니다: {error}")
        st.stop()
else:
    source_df = create_sample_data()
    st.sidebar.info("기본 샘플 데이터를 사용하고 있습니다.")

# 필수 컬럼 확인
missing_columns = [
    column for column in REQUIRED_COLUMNS if column not in source_df.columns
]

if missing_columns:
    st.error(
        "CSV 파일에 필수 컬럼이 없습니다: "
        + ", ".join(missing_columns)
    )
    st.info("필수 컬럼: " + ", ".join(REQUIRED_COLUMNS))
    st.stop()

# 필요한 컬럼만 사용하고 데이터 형식을 정리한다.
df = source_df[REQUIRED_COLUMNS].copy()

df["inspection_date"] = pd.to_datetime(
    df["inspection_date"], errors="coerce"
)
df["product_id"] = df["product_id"].astype("string").str.strip()
df["result"] = (
    df["result"].astype("string").str.strip().str.upper()
)
df["defect_type"] = df["defect_type"].astype("string").str.strip()
df["confidence"] = pd.to_numeric(df["confidence"], errors="coerce")

# 날짜, 제품 ID, 결과가 유효하지 않은 행은 분석에서 제외한다.
df = df.dropna(subset=["inspection_date", "product_id", "result"])
df = df[df["product_id"] != ""]
df = df[df["result"].isin(["OK", "NG"])].copy()

if df.empty:
    st.error("분석할 수 있는 데이터가 없습니다. CSV 내용을 확인해 주세요.")
    st.stop()

# 불량 유형이 비어 있으면 표시용 기본값을 넣는다.
df["defect_type"] = df["defect_type"].fillna("미분류")
df.loc[df["defect_type"] == "", "defect_type"] = "미분류"
df.loc[df["result"] == "OK", "defect_type"] = "None"

# 날짜만 필터링하고 표시하기 쉽게 별도 컬럼을 만든다.
df["inspection_day"] = df["inspection_date"].dt.date


# ---------------------------------------------
# 4. 사이드바 필터
# ---------------------------------------------
st.sidebar.subheader("날짜 필터")

min_date = df["inspection_day"].min()
max_date = df["inspection_day"].max()

date_range = st.sidebar.date_input(
    "검사 기간",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
)

st.sidebar.subheader("제품 필터")
product_options = sorted(df["product_id"].dropna().unique().tolist())
selected_products = st.sidebar.multiselect(
    "제품 ID",
    options=product_options,
    default=product_options,
)

st.sidebar.subheader("검사 결과 필터")
selected_results = st.sidebar.multiselect(
    "검사 결과",
    options=["OK", "NG"],
    default=["OK", "NG"],
)

# 날짜 선택은 시작일과 종료일을 모두 선택한 경우에 적용한다.
if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date = end_date = date_range

filtered_df = df[
    (df["inspection_day"] >= start_date)
    & (df["inspection_day"] <= end_date)
    & (df["product_id"].isin(selected_products))
    & (df["result"].isin(selected_results))
].copy()


# ---------------------------------------------
# 5. KPI 계산 및 표시
# ---------------------------------------------
st.subheader("핵심 품질 지표")

total_count = len(filtered_df)
ok_count = int((filtered_df["result"] == "OK").sum())
ng_count = int((filtered_df["result"] == "NG").sum())

defect_rate = (
    ng_count / total_count * 100
    if total_count > 0
    else 0
)

kpi1, kpi2, kpi3, kpi4 = st.columns(4)

kpi1.metric("전체 검사", f"{total_count:,}건")
kpi2.metric("정상", f"{ok_count:,}건")
kpi3.metric("불량", f"{ng_count:,}건")
kpi4.metric("불량률", f"{defect_rate:.2f}%")


# ---------------------------------------------
# 6. 날짜별 검사 현황 및 불량 유형 그래프
# ---------------------------------------------
st.subheader("검사 현황 분석")

chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    st.markdown("**날짜별 검사 건수**")

    if not filtered_df.empty:
        daily_counts = (
            filtered_df.groupby("inspection_day")
            .size()
            .rename("검사 건수")
            .sort_index()
        )
        st.line_chart(daily_counts)
    else:
        st.info("선택한 조건에 해당하는 검사 데이터가 없습니다.")

with chart_col2:
    st.markdown("**불량 유형별 발생 건수**")

    defect_df = filtered_df[filtered_df["result"] == "NG"]

    if not defect_df.empty:
        defect_counts = (
            defect_df.groupby("defect_type")
            .size()
            .rename("불량 건수")
            .sort_values(ascending=False)
        )
        st.bar_chart(defect_counts)
    else:
        st.info("선택한 조건에 해당하는 불량 데이터가 없습니다.")


# ---------------------------------------------
# 7. 데이터 미리보기
# ---------------------------------------------
with st.expander("전체 데이터 미리보기", expanded=False):
    preview_df = filtered_df.sort_values(
        "inspection_date", ascending=False
    ).copy()
    preview_df["inspection_date"] = preview_df[
        "inspection_date"
    ].dt.strftime("%Y-%m-%d")
    preview_df = preview_df[
        ["inspection_date", "product_id", "result", "defect_type", "confidence"]
    ]
    st.dataframe(preview_df, use_container_width=True, hide_index=True)


# ---------------------------------------------
# 8. 최근 검사 결과 10건
# ---------------------------------------------
st.subheader("최근 검사 데이터")

recent_df = filtered_df.sort_values(
    "inspection_date", ascending=False
).head(10).copy()

recent_df["inspection_date"] = recent_df[
    "inspection_date"
].dt.strftime("%Y-%m-%d")

recent_df = recent_df[
    ["inspection_date", "product_id", "result", "defect_type", "confidence"]
]

if recent_df.empty:
    st.info("표시할 검사 데이터가 없습니다.")
else:
    st.dataframe(
        recent_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "inspection_date": st.column_config.TextColumn("검사 날짜"),
            "product_id": st.column_config.TextColumn("제품 ID"),
            "result": st.column_config.TextColumn("검사 결과"),
            "defect_type": st.column_config.TextColumn("불량 유형"),
            "confidence": st.column_config.NumberColumn(
                "Confidence",
                format="%.2f",
            ),
        },
    )

st.caption(
    "※ 정상/불량 수량은 별도 수량 컬럼이 없는 샘플 프로젝트이므로 검사 기록 건수로 계산합니다."
)
