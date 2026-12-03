import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="مقياس PHQ-9 للصحة النفسية",
    page_icon="🧠",
    layout="wide",
)

st.markdown(
    """
    <style>
        /* تفعيل اتجاه الكتابة من اليمين لليسار */
        .stApp {
            direction: rtl;
            text-align: right;
            font-family: 'Cairo', 'Segoe UI', Tahoma, sans-serif;
        }

        /* تنسيق حاويات الأسئلة كبطاقات */
        div[data-testid="stRadio"] {
            background-color: #f8fafc;
            padding: 16px 20px;
            border-radius: 12px;
            border-right: 4px solid #3b82f6;
            margin-bottom: 12px;
            box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
        }

        /* تنسيق بطاقات الإحصائيات */
        div[data-testid="stMetric"] {
            background-color: #ffffff;
            padding: 15px;
            border-radius: 12px;
            border: 1px solid #e2e8f0;
            box-shadow: 0 2px 4px rgba(0, 0, 0, 0.03);
            text-align: center;
        }

        /* تحسين شكل التبويبات */
        button[data-baseweb="tab"] {
            font-size: 16px;
            font-weight: bold;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

RENAME_MAP = {
    "SEQN": "respondent_id",
    "DPQ010": "anhedonia",
    "DPQ020": "depressed_mood",
    "DPQ030": "sleep_issues",
    "DPQ040": "fatigue",
    "DPQ050": "appetite_issues",
    "DPQ060": "worthlessness",
    "DPQ070": "concentration_issues",
    "DPQ080": "psychomotor_changes",
    "DPQ090": "suicidal_ideation",
    "DPQ100": "functional_impairment",
}

SYMPTOM_COLS = [
    "anhedonia",
    "depressed_mood",
    "sleep_issues",
    "fatigue",
    "appetite_issues",
    "worthlessness",
    "concentration_issues",
    "psychomotor_changes",
    "suicidal_ideation",
]

QUESTIONS = [
    ("anhedonia", "قلة الاهتمام أو الاستمتاع بفعل الأشياء"),
    ("depressed_mood", "الشعور بالحزن أو الاكتئاب أو اليأس"),
    ("sleep_issues", "صعوبة النوم أو النوم لفترات طويلة جدًا"),
    ("fatigue", "الشعور بالتعب أو قلة الطاقة"),
    ("appetite_issues", "ضعف الشهية أو الإفراط في الأكل"),
    ("worthlessness", "الشعور بالسوء تجاه النفس أو الفشل"),
    ("concentration_issues", "صعوبة التركيز في الأشياء"),
    ("psychomotor_changes", "بطء الحركة أو الكلام أو التململ وكثرة الحركة"),
    ("suicidal_ideation", "أفكار بأن يكون من الأفضل لو كنت ميتًا أو إيذاء النفس"),
]

OPTIONS = {
    0: "0 - أبدًا (Not at all)",
    1: "1 - عدة أيام (Several days)",
    2: "2 - أكثر من نصف الأيام (More than half the days)",
    3: "3 - تقريبًا كل يوم (Nearly every day)",
}

SEVERITY_ORDER = [
    "طبيعي / لا يوجد (0-4)",
    "بسيط (5-9)",
    "متوسط (10-14)",
    "متوسط الشدة (15-19)",
    "شديد (20-27)",
]


# 3. الدوال المساعدة
def get_severity(score: int) -> str:
    if score < 5:
        return "طبيعي / لا يوجد (0-4)"
    if score < 10:
        return "بسيط (5-9)"
    if score < 15:
        return "متوسط (10-14)"
    if score < 20:
        return "متوسط الشدة (15-19)"
    return "شديد (20-27)"


@st.cache_data
def load_and_clean_data(csv_path: str = "DPQ_L.csv") -> pd.DataFrame:
    df = pd.read_csv(csv_path)
    df = df.rename(columns=RENAME_MAP)

    available_cols = [col for col in SYMPTOM_COLS if col in df.columns]
    if not available_cols:
        raise ValueError("لم يتم العثور على أعمدة الأعراض المطلوبة في ملف البيانات.")

    for col in available_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")
        df.loc[~df[col].isin([0, 1, 2, 3]), col] = np.nan

    df = df.dropna(subset=available_cols).copy()
    for col in available_cols:
        df[col] = df[col].astype(int)

    df["phq9_score"] = df[available_cols].sum(axis=1)
    df["severity"] = df["phq9_score"].apply(get_severity)
    return df


# 4. العنوان الرئيسي وتحميل البيانات
st.title("🧠 مقياس PHQ-9 لتقييم أعراض الاكتئاب")
st.caption(
    "أداة استرشادية لفحص الأعراض خلال الأسبوعين الماضيين ومقارنتها ببيانات NHANES لا تُعد تشخيصًا طبيًا."
)

try:
    df = load_and_clean_data()
except FileNotFoundError:
    st.error("تعذر العثور على ملف البيانات `nhanes_phq9.csv` في نفس مجلد المشروع.")
    st.stop()
except Exception as exc:
    st.error(f"حدث خطأ أثناء تجهيز البيانات: {exc}")
    st.stop()

# 5. التبويبات
tab1, tab2 = st.tabs(["📝 الاختبار والنتيجة", "📈 تحليلات العينة (NHANES)"])

# التبويب الأول: الاختبار وحساب النتيجة
with tab1:
    st.subheader("أجب عن الأسئلة التالية بناءً على حالتك خلال الأسبوعين الماضيين")
    answers = {}

    for key, label in QUESTIONS:
        answers[key] = st.radio(
            label=label,
            options=list(OPTIONS.keys()),
            format_func=lambda x: OPTIONS[x],
            horizontal=True,
            key=f"q_{key}",
        )

    if st.button("احسب النتيجة", type="primary", use_container_width=True):
        user_score = int(sum(answers.values()))
        user_severity = get_severity(user_score)
        sample_mean = float(df["phq9_score"].mean())

        with st.container(border=True):
            st.markdown("### 📊 ملخص نتيجتك")
            st.progress(min(max(user_score / 27.0, 0.0), 1.0))

            c1, c2, c3 = st.columns(3)
            c1.metric("درجتك في مقياس PHQ-9", f"{user_score} / 27")
            c2.metric("مستوى الشدة", user_severity)
            c3.metric("متوسط العينة (NHANES)", f"{sample_mean:.2f}")

            if user_score >= 15:
                st.error(
                    "النتيجة تشير إلى أعراض مرتفعة؛ يُنصح بشدة بالتواصل مع مختص نفسي أو جهة رعاية صحية."
                )
            elif user_score >= 10:
                st.warning(
                    "النتيجة تشير إلى أعراض متوسطة؛ يُفضل استشارة مختص للمتابعة والتقييم."
                )
            else:
                st.success("النتيجة في النطاق البسيط أو الطبيعي.")

# التبويب الثاني: الرسوم البيانية والإحصائيات
with tab2:
    st.subheader("توزيع درجات PHQ-9 ومستويات الشدة في العينة")

    m1, m2, m3 = st.columns(3)
    m1.metric("عدد المشاركين في العينة", f"{len(df):,}")
    m2.metric("المتوسط العام للدرجة", f"{df['phq9_score'].mean():.2f}")
    m3.metric("الوسيط (Median)", f"{df['phq9_score'].median():.1f}")

    fig_hist = px.histogram(
        df,
        x="phq9_score",
        nbins=28,
        title="توزيع درجات مقياس PHQ-9 في العينة",
        labels={"phq9_score": "الدرجة الكلية (0 - 27)", "count": "عدد الأفراد"},
    )
    fig_hist.update_layout(
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        title_x=0.5,
    )

    severity_counts = (
        df["severity"]
        .value_counts()
        .reindex(SEVERITY_ORDER, fill_value=0)
        .reset_index()
    )
    severity_counts.columns = ["مستوى الشدة", "عدد الأفراد"]

    fig_bar = px.bar(
        severity_counts,
        x="مستوى الشدة",
        y="عدد الأفراد",
        title="عدد الأفراد حسب مستوى الشدة",
    )
    fig_bar.update_traces(marker_color="#3b82f6")
    fig_bar.update_layout(
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        title_x=0.5,
    )

    col_chart1, col_chart2 = st.columns(2)
    with col_chart1:
        st.plotly_chart(fig_hist, use_container_width=True)
    with col_chart2:
        st.plotly_chart(fig_bar, use_container_width=True)