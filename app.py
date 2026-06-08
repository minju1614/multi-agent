import streamlit as st
import pandas as pd
from my_agent import calc_kpis, render_report, analyze, suggestions, sample_data

st.set_page_config(page_title="Marketing KPI Agent", layout="wide")

st.title("📊 Marketing KPI Agent")
st.write("CSV 파일을 업로드하거나 샘플 데이터를 불러와 KPI 계산과 시각화를 확인하세요.")

st.sidebar.header("데이터")
use_sample = st.sidebar.button("샘플 데이터 불러오기")
uploaded_file = st.sidebar.file_uploader("CSV 파일 업로드", type=["csv"])

df = None
if uploaded_file is not None:
    try:
        df = pd.read_csv(uploaded_file)
    except Exception as e:
        st.sidebar.error(f"CSV 읽기 오류: {e}")
elif use_sample:
    df = pd.DataFrame(sample_data())

if df is None:
    st.info("왼쪽 사이드바에서 CSV를 업로드하거나 '샘플 데이터 불러오기'를 눌러 시작하세요.")
else:
    st.subheader("원본 데이터")
    st.dataframe(df)

    results = []
    analyses = []
    sugs = []
    for _, row in df.iterrows():
        kpi = calc_kpis(row.to_dict())
        results.append(kpi)
        analyses.append(analyze(kpi))
        sugs.append(suggestions(kpi))

    result_df = pd.DataFrame(results)

    st.subheader("KPI 요약")
    col1, col2 = st.columns([2, 3])
    with col1:
        # helper: pick first available column name and coerce to numeric
        def pick_series(df, names):
            for n in names:
                if n in df.columns:
                    return pd.to_numeric(df[n], errors="coerce")
            return pd.Series([], dtype=float)

        ctr_s = pick_series(result_df, ["ctr", "CTR"])
        cr_s = pick_series(result_df, ["cr", "CR"])
        roas_s = pick_series(result_df, ["roas", "ROAS"])

        avg_ctr = float(ctr_s.mean()) if not ctr_s.dropna().empty else float("nan")
        avg_cr = float(cr_s.mean()) if not cr_s.dropna().empty else float("nan")
        avg_roas = float(roas_s.mean()) if not roas_s.dropna().empty else float("nan")

        # If metrics are missing or all zero/NaN, don't show misleading zeros
        if pd.isna(avg_ctr) and pd.isna(avg_cr) and pd.isna(avg_roas):
            st.info("요약 KPI 데이터가 없습니다. 원본 데이터 컬럼을 확인하세요.")
        else:
            if not pd.isna(avg_ctr):
                st.metric("평균 CTR", f"{avg_ctr:.2f}%")
            if not pd.isna(avg_cr):
                st.metric("평균 전환율", f"{avg_cr:.2f}%")
            if not pd.isna(avg_roas):
                st.metric("평균 ROAS", f"{avg_roas:.2f}")

            if not pd.isna(avg_ctr):
                if avg_ctr < 1:
                    st.warning("CTR이 낮습니다. 광고 소재나 카피 개선이 필요합니다.")
                else:
                    st.success("CTR이 양호합니다.")

            if not pd.isna(avg_roas):
                if avg_roas < 1:
                    st.warning("ROAS가 낮습니다. 광고비 대비 매출 효율이 부족합니다.")
                else:
                    st.success("ROAS가 양호합니다.")

    with col2:
        st.subheader("KPI 시각화")
        # build chart dataframe from available columns (case-insensitive)
        chart_cols = []
        for canonical in [("ctr", "CTR"), ("cr", "CR"), ("roas", "ROAS")]:
            for c in canonical:
                if c in result_df.columns:
                    chart_cols.append(c)
                    break

        if chart_cols:
            chart_df = result_df[chart_cols].apply(pd.to_numeric, errors="coerce")
            # normalize column names for display
            chart_df.columns = [c.lower() for c in chart_df.columns]
            st.bar_chart(chart_df)
        else:
            st.info("시각화할 KPI 컬럼(ctr, cr, roas)이 없습니다.")

    st.subheader("개별 분석 및 제안")
    for i, (kpi, an, sg) in enumerate(zip(results, analyses, sugs), start=1):
        with st.expander(f"Dataset {i} — KPIs"):
            st.write(kpi)
            st.write("**분석**")
            for note in an:
                st.write(f"- {note}")
            st.write("**제안**")
            for s in sg:
                st.write(f"- {s}")

    # Generate markdown report and offer download
    report_md = render_report(results, analyses, sugs)
    st.download_button("리포트 다운로드 (marketing_report.md)", data=report_md, file_name="marketing_report.md", mime="text/markdown")