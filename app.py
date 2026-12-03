import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="مقياس PHQ-9 للصحة النفسية",
    page_icon="🧠",
    layout="wide",
)

FONT = "Cairo, 'Segoe UI', Tahoma, sans-serif"

st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800&display=swap');

        :root {
            --accent: #0d9488;
            --accent-soft: rgba(13, 148, 136, 0.12);
            --card-bg: rgba(128, 128, 128, 0.07);
            --card-border: rgba(128, 128, 128, 0.25);
        }

        /* الخط */
        html, body, .stApp, .stApp p, .stApp label, .stApp button,
        .stApp h1, .stApp h2, .stApp h3, .stApp h4 {
            font-family: 'Cairo', 'Segoe UI', Tahoma, sans-serif;
        }

        /* اتجاه RTL على محتوى الصفحة فقط (بدون قلب شريط Streamlit العلوي) */
        .block-container, [data-testid="stMainBlockContainer"] {
            direction: rtl;
            text-align: right;
            max-width: 1100px;
            padding-top: 2rem;
        }
        footer { visibility: hidden; }

        /* الرسوم البيانية تبقى LTR حتى لا ينقلب ترتيب المحاور */
        div[data-testid="stPlotlyChart"] { direction: ltr; }

        /* رأس الصفحة */
        .app-header {
            padding: 4px 0 18px;
            margin-bottom: 18px;
            border-bottom: 1px solid var(--card-border);
        }
        .app-title { font-size: 2rem; font-weight: 800; line-height: 1.4; }
        .app-sub { opacity: .8; line-height: 1.9; margin-top: 4px; }
        .app-note {
            display: inline-block; margin-top: 10px; padding: 4px 14px;
            border-radius: 999px; background: var(--accent-soft);
            color: var(--accent); font-size: .85rem; font-weight: 700;
        }

        /* التبويبات */
        div[data-baseweb="tab-list"] { gap: 8px; }
        div[data-baseweb="tab-highlight"], div[data-baseweb="tab-border"] { display: none; }
        button[data-baseweb="tab"] {
            border-radius: 999px; padding: 6px 20px;
            border: 1px solid var(--card-border); background: var(--card-bg);
        }
        button[data-baseweb="tab"] p { font-size: 1rem; font-weight: 700; }
        button[data-baseweb="tab"][aria-selected="true"] {
            background: var(--accent); border-color: var(--accent);
        }
        button[data-baseweb="tab"][aria-selected="true"] * { color: #fff !important; }

        /* تلميح مقياس الإجابة */
        .hint {
            padding: 10px 16px; margin-bottom: 14px; border-radius: 12px;
            background: var(--accent-soft); line-height: 1.9; font-size: .95rem;
        }

        /* النموذج بدون إطار إضافي */
        div[data-testid="stForm"] { border: none; padding: 0; }

        /* بطاقة السؤال */
        div[data-testid="stRadio"] {
            background: var(--card-bg);
            padding: 14px 20px 16px;
            border-radius: 14px;
            border: 1px solid var(--card-border);
            border-right: 4px solid var(--accent);
            margin-bottom: 6px;
        }
        div[data-testid="stRadio"] [data-testid="stWidgetLabel"] p {
            font-weight: 700; font-size: 1.05rem;
        }
        div[data-testid="stRadio"] div[role="radiogroup"] { gap: 8px; }
        div[data-testid="stRadio"] div[role="radiogroup"] > label {
            margin: 0; padding: 6px 14px; border-radius: 999px;
            border: 1px solid var(--card-border); cursor: pointer;
            transition: border-color .15s, background-color .15s;
        }
        div[data-testid="stRadio"] div[role="radiogroup"] > label:hover {
            border-color: var(--accent);
        }
        div[data-testid="stRadio"] div[role="radiogroup"] > label:has(input:checked) {
            border-color: var(--accent); background: var(--accent-soft); font-weight: 700;
        }

        /* بطاقات الأرقام */
        .stat {
            background: var(--card-bg); border: 1px solid var(--card-border);
            border-radius: 14px; padding: 16px 12px; text-align: center;
        }
        .stat .lbl { font-size: .9rem; opacity: .75; margin-bottom: 4px; }
        .stat .val { font-size: 1.8rem; font-weight: 800; line-height: 1.5; }
        .stat .val.sm { font-size: 1.15rem; padding: 7px 0; }
        .stat .val small { font-size: 1rem; opacity: .6; font-weight: 600; }

        /* مؤشر الشدة */
        .gauge-wrap { position: relative; margin: 26px 4px 6px; }
        .gauge { display: flex; height: 14px; border-radius: 999px; overflow: hidden; }
        .gauge i { display: block; height: 100%; }
        .marker {
            position: absolute; top: 50%; width: 22px; height: 22px;
            border-radius: 50%; background: #fff; border: 5px solid;
            transform: translate(50%, -50%);
            box-shadow: 0 1px 4px rgba(0, 0, 0, .35);
        }
        .ends { display: flex; justify-content: space-between; margin: 0 4px; font-size: .8rem; opacity: .7; }
        .legend { display: flex; flex-wrap: wrap; gap: 6px 18px; margin-top: 10px; font-size: .82rem; opacity: .85; }
        .legend b { display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-inline-end: 6px; }

        @media (max-width: 640px) {
            .app-title { font-size: 1.5rem; }
            .stat .val { font-size: 1.5rem; }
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
    0: "0 - أبدًا",
    1: "1 - عدة أيام",
    2: "2 - أكثر من نصف الأيام",
    3: "3 - تقريبًا كل يوم",
}

SEVERITY_ORDER = [
    "طبيعي / لا يوجد (0-4)",
    "بسيط (5-9)",
    "متوسط (10-14)",
    "متوسط الشدة (15-19)",
    "شديد (20-27)",
]

SEVERITY_COLORS = dict(
    zip(SEVERITY_ORDER, ["#16a34a", "#ca8a04", "#ea580c", "#dc2626", "#991b1b"])
)
SCORE_BANDS = [5, 5, 5, 5, 8]  # عدد الدرجات في كل مستوى (المجموع 28 قيمة من 0 إلى 27)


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


# --- دوال العرض (واجهة فقط) ---
def html(block: str) -> None:
    """يعرض HTML بعد إزالة المسافات البادئة (وإلا يتحول لـ code block في Markdown)."""
    cleaned = "\n".join(line.strip() for line in block.strip().splitlines() if line.strip())
    st.markdown(cleaned, unsafe_allow_html=True)


def stat_card(label, value, color=None, suffix="", small=False) -> str:
    style = f' style="color:{color}"' if color else ""
    size = " sm" if small else ""
    return (
        f'<div class="stat"><div class="lbl">{label}</div>'
        f'<div class="val{size}"{style}>{value}<small>{suffix}</small></div></div>'
    )


def gauge_html(score: int, color: str) -> str:
    total = sum(SCORE_BANDS)
    bands = "".join(
        f'<i style="width:{w / total * 100:.2f}%;background:{SEVERITY_COLORS[n]}"></i>'
        for n, w in zip(SEVERITY_ORDER, SCORE_BANDS)
    )
    pos = (score + 0.5) / total * 100
    legend = "".join(
        f'<span><b style="background:{SEVERITY_COLORS[n]}"></b>{n}</span>'
        for n in SEVERITY_ORDER
    )
    return (
        f'<div class="gauge-wrap"><div class="gauge">{bands}</div>'
        f'<div class="marker" style="inset-inline-start:{pos:.2f}%;border-color:{color}"></div></div>'
        f'<div class="ends"><span>0</span><span>27</span></div>'
        f'<div class="legend">{legend}</div>'
    )


def style_fig(fig):
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        title_x=0.5,
        font=dict(family=FONT),
        margin=dict(t=70, b=10, l=10, r=10),
    )
    return fig


# 4. العنوان الرئيسي وتحميل البيانات
html(
    """
    <div class="app-header">
        <div class="app-title">🧠 مقياس PHQ-9 لتقييم أعراض الاكتئاب</div>
        <div class="app-sub">فحص أولي للأعراض خلال الأسبوعين الماضيين، مع مقارنة نتيجتك ببيانات NHANES.</div>
        <span class="app-note">أداة استرشادية وليست تشخيصًا طبيًا</span>
    </div>
    """
)

try:
    df = load_and_clean_data()
except FileNotFoundError:
    st.error("تعذر العثور على ملف البيانات `DPQ_L.csv` في نفس مجلد المشروع.")
    st.stop()
except Exception as exc:
    st.error(f"حدث خطأ أثناء تجهيز البيانات: {exc}")
    st.stop()

# 5. التبويبات
tab1, tab2 = st.tabs(["📝 الاختبار والنتيجة", "📈 تحليلات العينة (NHANES)"])

# التبويب الأول: الاختبار وحساب النتيجة
with tab1:
    st.subheader("أجب عن الأسئلة التالية بناءً على حالتك خلال الأسبوعين الماضيين")
    html(
        """
        <div class="hint">خلال الأسبوعين الماضيين، كم مرة أزعجتك هذه المشكلات؟
        اختر إجابة واحدة لكل سؤال، ثم اضغط «احسب النتيجة» في الأسفل.</div>
        """
    )

    answers = {}

    # النموذج يمنع إعادة تحميل الصفحة مع كل اختيار، وتبقى النتيجة ظاهرة حتى الضغط من جديد
    with st.form("phq9_form"):
        for i, (key, label) in enumerate(QUESTIONS, start=1):
            answers[key] = st.radio(
                label=f"{i}. {label}",
                options=list(OPTIONS.keys()),
                format_func=lambda x: OPTIONS[x],
                horizontal=True,
                key=f"q_{key}",
            )
        submitted = st.form_submit_button(
            "احسب النتيجة", type="primary", use_container_width=True
        )

    if submitted:
        user_score = int(sum(answers.values()))
        user_severity = get_severity(user_score)
        sample_mean = float(df["phq9_score"].mean())
        color = SEVERITY_COLORS[user_severity]

        with st.container(border=True):
            st.markdown("### 📊 ملخص نتيجتك")

            c1, c2, c3 = st.columns(3)
            c1.markdown(
                stat_card("درجتك في مقياس PHQ-9", user_score, color, " / 27"),
                unsafe_allow_html=True,
            )
            c2.markdown(
                stat_card("مستوى الشدة", user_severity, color, small=True),
                unsafe_allow_html=True,
            )
            c3.markdown(
                stat_card("متوسط العينة (NHANES)", f"{sample_mean:.2f}"),
                unsafe_allow_html=True,
            )

            html(gauge_html(user_score, color))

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

            if answers["suicidal_ideation"] > 0:
                st.info(
                    "أشرت إلى أفكار بإيذاء النفس أو بأنك أفضل حالًا لو لم تكن موجودًا. "
                    "هذه الأفكار تستحق اهتمامًا مهما كانت درجتك الكلية، فتحدّث اليوم مع شخص تثق به أو مع مختص. "
                    "وإذا شعرت بخطر فوري على حياتك فاتصل بالإسعاف أو توجّه لأقرب طوارئ."
                )

# التبويب الثاني: الرسوم البيانية والإحصائيات
with tab2:
    st.subheader("توزيع درجات PHQ-9 ومستويات الشدة في العينة")

    mean_score = float(df["phq9_score"].mean())
    median_score = float(df["phq9_score"].median())

    m1, m2, m3 = st.columns(3)
    m1.markdown(stat_card("عدد المشاركين في العينة", f"{len(df):,}"), unsafe_allow_html=True)
    m2.markdown(stat_card("المتوسط العام للدرجة", f"{mean_score:.2f}"), unsafe_allow_html=True)
    m3.markdown(stat_card("الوسيط (Median)", f"{median_score:.1f}"), unsafe_allow_html=True)

    st.write("")

    fig_hist = px.histogram(
        df,
        x="phq9_score",
        color="severity",
        category_orders={"severity": SEVERITY_ORDER},
        color_discrete_map=SEVERITY_COLORS,
        title="توزيع درجات مقياس PHQ-9 في العينة",
        labels={"phq9_score": "الدرجة الكلية (0 - 27)", "severity": "مستوى الشدة"},
    )
    # عمود لكل درجة صحيحة (0..27) بدل التقسيم التلقائي
    fig_hist.update_traces(xbins=dict(start=-0.5, end=27.5, size=1))
    fig_hist.update_xaxes(range=[-0.5, 27.5], tickmode="linear", tick0=0, dtick=3)
    fig_hist.update_yaxes(title_text="عدد الأفراد")
    fig_hist.add_vline(
        x=mean_score,
        line_dash="dash",
        annotation_text=f"المتوسط {mean_score:.2f}",
        annotation_position="top",
    )
    style_fig(fig_hist)
    fig_hist.update_layout(
        legend=dict(orientation="h", y=-0.28, x=0.5, xanchor="center", title_text="")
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
        x="عدد الأفراد",
        y="مستوى الشدة",
        orientation="h",
        color="مستوى الشدة",
        color_discrete_map=SEVERITY_COLORS,
        category_orders={"مستوى الشدة": SEVERITY_ORDER},
        text_auto=True,
        title="عدد الأفراد حسب مستوى الشدة",
    )
    fig_bar.update_yaxes(autorange="reversed", title_text="")
    fig_bar.update_layout(showlegend=False)
    style_fig(fig_bar)

    col_chart1, col_chart2 = st.columns(2)
    with col_chart1:
        st.plotly_chart(fig_hist, use_container_width=True)
    with col_chart2:
        st.plotly_chart(fig_bar, use_container_width=True)
