from datetime import datetime
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="ICU-Guard Agent | حارس العناية الذكي",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800&display=swap');

    html, body, .stApp {
        font-family: 'Cairo', sans-serif;
        direction: rtl;
        text-align: right;
        background-color: #f1f5f9;
        color: #0f172a;
    }

    .block-container {
        padding-top: 1.2rem;
        padding-bottom: 2.5rem;
        max-width: 1380px;
    }

    /* إصلاح اتجاه سلايدرات ستريملت حتى لا تتداخل الأرقام مع التسميات */
    div[data-testid="stSlider"] > div {
        direction: ltr;
    }
    div[data-testid="stSlider"] label {
        direction: rtl;
        text-align: right;
        width: 100%;
        font-weight: 700;
        color: #1e293b;
        font-size: 0.95rem;
    }

    .hero-banner {
        background: linear-gradient(125deg, #0f172a 0%, #1e3a8a 58%, #0369a1 100%);
        color: #ffffff !important;
        border-radius: 18px;
        padding: 22px 26px;
        margin-bottom: 16px;
        box-shadow: 0 10px 24px rgba(15, 23, 42, 0.14);
    }
    .hero-badge {
        display: inline-block;
        background: rgba(255, 255, 255, 0.16);
        color: #f0f9ff !important;
        padding: 4px 12px;
        border-radius: 999px;
        font-size: 0.82rem;
        font-weight: 700;
        margin-bottom: 8px;
    }
    .hero-title {
        font-size: 1.75rem;
        font-weight: 800;
        color: #ffffff !important;
        margin: 0 0 6px 0;
    }
    .hero-desc {
        font-size: 0.96rem;
        color: #e2e8f0 !important;
        margin: 0;
        line-height: 1.6;
    }

    .card-surface {
        background: #ffffff;
        border: 1px solid #cbd5e1;
        border-radius: 16px;
        padding: 18px 20px;
        margin-bottom: 14px;
        box-shadow: 0 4px 12px rgba(15, 23, 42, 0.04);
    }
    .card-title {
        font-size: 1.1rem;
        font-weight: 800;
        color: #0f172a;
        margin-bottom: 12px;
        border-bottom: 2px solid #e2e8f0;
        padding-bottom: 8px;
    }

    .metric-box {
        background: #ffffff;
        border: 1px solid #cbd5e1;
        border-radius: 14px;
        padding: 14px 16px;
        text-align: right;
    }
    .metric-lbl {
        font-size: 0.84rem;
        font-weight: 700;
        color: #475569;
    }
    .metric-num {
        font-size: 1.55rem;
        font-weight: 800;
        color: #0f172a;
        margin: 4px 0;
    }
    .metric-sub {
        font-size: 0.8rem;
        color: #64748b;
    }

    /* تصميم هاتف ذكي واضح ومنظم */
    .smart-phone {
        background: #0b1120;
        border: 4px solid #334155;
        border-radius: 32px;
        padding: 14px;
        max-width: 370px;
        margin: 0 auto;
        box-shadow: 0 16px 32px rgba(15, 23, 42, 0.22);
        color: #f8fafc !important;
    }
    .phone-top {
        display: flex;
        justify-content: space-between;
        align-items: center;
        background: #1e293b;
        color: #e2e8f0 !important;
        padding: 7px 12px;
        border-radius: 18px;
        font-size: 0.78rem;
        font-weight: 700;
        margin-bottom: 12px;
    }
    .phone-section {
        background: #1e293b;
        border-radius: 14px;
        padding: 11px 12px;
        margin-bottom: 10px;
        color: #f8fafc !important;
        font-size: 0.86rem;
        line-height: 1.55;
    }
    .phone-section * {
        color: #f8fafc !important;
    }
    .phone-warn {
        border-right: 5px solid #f59e0b;
        background: #292111;
    }
    .phone-crit {
        border-right: 5px solid #ef4444;
        background: #2f1417;
    }
    .phone-ok {
        border-right: 5px solid #10b981;
        background: #112921;
    }
    .phone-doc {
        border-right: 5px solid #38bdf8;
        background: #112238;
    }
    .phone-ack {
        border-right: 5px solid #a78bfa;
        background: #1f1733;
    }

    .just-panel {
        background: #f8fafc;
        border: 1px solid #93c5fd;
        border-right: 6px solid #1d4ed8;
        border-radius: 14px;
        padding: 16px 18px;
        margin-bottom: 12px;
        line-height: 1.65;
    }
    .pill-warn { background: #fef3c7; color: #92400e; padding: 4px 12px; border-radius: 999px; font-weight: 800; font-size: 0.84rem; display: inline-block; margin-bottom: 6px; }
    .pill-crit { background: #fee2e2; color: #991b1b; padding: 4px 12px; border-radius: 999px; font-weight: 800; font-size: 0.84rem; display: inline-block; margin-bottom: 6px; }
    .pill-ok   { background: #dcfce7; color: #166534; padding: 4px 12px; border-radius: 999px; font-weight: 800; font-size: 0.84rem; display: inline-block; margin-bottom: 6px; }
    </style>
    """,
    unsafe_allow_html=True,
)


def init_state():
    if "events_log" not in st.session_state:
        st.session_state.events_log = []
    if "doctor_ack" not in st.session_state:
        st.session_state.doctor_ack = "بانتظار استجابة الطبيب"


def generate_history(n_points: int = 24, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    steps = [f"T-{n_points - i}" for i in range(n_points)]
    hr = np.round(rng.normal(81.0, 2.5, size=n_points), 1)
    spo2 = np.round(rng.normal(97.0, 0.8, size=n_points), 1)
    sbp = np.round(rng.normal(122.0, 3.5, size=n_points), 1)
    sqi = np.round(rng.uniform(0.84, 0.98, size=n_points), 2)
    return pd.DataFrame(
        {
            "اللحظة": steps,
            "تشبع الأكسجين SpO2 (%)": spo2,
            "معدل النبض HR (bpm)": hr,
            "ضغط الدم الانقباضي SBP (mmHg)": sbp,
            "جودة الإشارة SQI": sqi,
        }
    )


def analyze_alert(
    spo2: float,
    hr: float,
    sbp: float,
    sqi: float,
    motion: bool,
    base_hr: float,
    base_sbp: float,
    has_history: bool,
    has_sqi: bool,
) -> dict:
    hr_stable = abs(hr - base_hr) <= 10.0
    sbp_stable = abs(sbp - base_sbp) <= 15.0
    s_stable = hr_stable and sbp_stable

    p_low_spo2 = spo2 < 90.0
    m_motion = bool(motion)
    q_low_sqi = (sqi < 0.50) if has_sqi else False
    cond_a = p_low_spo2 and m_motion and q_low_sqi and s_stable

    if (not has_history) or (not has_sqi):
        status_label = "قاعدة احترازية — مراجعة عاجلة"
        pill_class = "pill-warn"
        phone_class = "phone-warn"
        formula = "Precautionary : (¬H ∨ ¬Q_avail) → Escalate_Review"
        term = "(s_prec · t_missing)"
        details = "نقص في القراءات المرجعية أو مؤشر جودة الإشارة؛ يتطلب فحصًا مباشرًا."
        action = "تصعيد الإنذار للمراجعة السريرية الفورية دون افتراض الاستقرار."
        reason = "تعذر التحقق الكامل من السياق أو جودة الإشارة؛ فُعّلت القاعدة الاحترازية."
    elif cond_a:
        status_label = "أثر حركي / اضطراب إشارة محتمل"
        pill_class = "pill-warn"
        phone_class = "phone-warn"
        formula = "s : (A → B)   |   A = P ∧ M ∧ Q ∧ S"
        term = "(s · t)"
        details = (
            f"انخفاض SpO2 إلى {spo2:.1f}% مع حركة ({'نعم' if motion else 'لا'}) "
            f"وجودة إشارة ({sqi:.2f}) واستقرار HR ({hr:.0f}) وSBP ({sbp:.0f})."
        )
        action = "تحقق عاجل من القراءة وفحص المستشعر مع استمرار المراقبة وإخطار الفريق الطبي."
        reason = "تحققت الشروط الأربعة (P ∧ M ∧ Q ∧ S) فاشتُقّت النتيجة B بالحد المركب (s · t) دون إلغاء التنبيه تلقائيًا."
    elif p_low_spo2 and (not s_stable or sbp < 90.0):
        status_label = "حدث حرج محتمل — تصعيد فوري"
        pill_class = "pill-crit"
        phone_class = "phone-crit"
        formula = "s_crit : (P ∧ ¬S) → Critical_Alert"
        term = "(s_crit · t_crit)"
        details = f"انخفاض SpO2 ({spo2:.1f}%) مصحوب بتغير في النبض ({hr:.0f}) أو الضغط الانقباضي ({sbp:.0f})."
        action = "تصعيد فوري للإنذار إلى الطبيب المناوب وفريق العناية المركزة لتقييم الحالة."
        reason = "اقترن انخفاض تشبع الأكسجين بتغير في المؤشرات الحيوية مقارنة بخط الأساس."
    else:
        status_label = "مؤشرات مستقرة نسبيًا"
        pill_class = "pill-ok"
        phone_class = "phone-ok"
        formula = "s_norm : (¬P ∧ S) → Routine_Monitoring"
        term = "(s_norm · t_norm)"
        details = f"SpO2 ({spo2:.1f}%) ضمن النطاق المرجعي وHR ({hr:.0f}) وSBP ({sbp:.0f}) مستقرة."
        action = "تسجيل القراءة في السجل ومواصلة المراقبة الدورية."
        reason = "المؤشرات الحيوية ضمن نطاق خط الأساس ولا توجد شروط إنذار حرج أو اضطراب."

    justifications = [
        {
            "نوع المبرر": "مبررات القياس والإشارة",
            "الحد": "t_meas",
            "التفاصيل": f"SpO2={spo2:.1f}%، HR={hr:.1f} bpm، SBP={sbp:.1f} mmHg، SQI={sqi:.2f}",
        },
        {
            "نوع المبرر": "مبررات السياق الزمني والحركي",
            "الحد": "t_ctx",
            "التفاصيل": f"خط الأساس (HR≈{base_hr:.1f}, SBP≈{base_sbp:.1f})، حركة={'نعم' if motion else 'لا'}، استقرار={'نعم' if s_stable else 'لا'}",
        },
        {
            "نوع المبرر": "مبررات القواعد التشغيلية والسريرية",
            "الحد": "s_rule",
            "التفاصيل": f"القاعدة: {formula} | الحد المركب: {term}",
        },
    ]

    return {
        "status_label": status_label,
        "pill_class": pill_class,
        "phone_class": phone_class,
        "formula": formula,
        "term": term,
        "details": details,
        "action": action,
        "reason": reason,
        "justifications": justifications,
    }


def build_report(event: dict) -> str:
    lines = [
        "تقرير حالة إنذار العناية المركزة — ICU-Guard Agent",
        f"الوقت: {event['time']}",
        f"الطبيب المناوب: {event['doctor']}",
        f"القراءات: SpO2={event['spo2']}% | HR={event['hr']} bpm | SBP={event['sbp']} mmHg | SQI={event['sqi']:.2f} | حركة={event['motion']}",
        f"الحالة: {event['status_label']}",
        f"التفاصيل: {event['details']}",
        f"القاعدة: {event['formula']}",
        f"الحد التبريري المركب: {event['term']}",
        f"الإجراء: {event['action']}",
        f"السبب المنطقي: {event['reason']}",
        f"الاستجابة: {event['ack']}",
    ]
    return "\n".join(lines)


init_state()

st.markdown(
    """
    <div class="hero-banner">
        <div class="hero-badge">وحدة العناية المركزة • سرير 04 • منطق التبرير القابل للتفسير</div>
        <div class="hero-title">🩺 حارس العناية الذكي | ICU-Guard Agent</div>
        <div class="hero-desc">
            نظام مساند لتفسير الإنذارات الطبية وربط القراءات والمؤشرات بقواعد منطق التبرير وحدود التبرير، مع إبقاء التقييم السريري المرجع النهائي.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

view = st.radio(
    "اختر الشاشة:",
    ["لوحة المراقبة والتنبيه (مع الهاتف)", "التبريرات المستخدمة والقواعد المنطقية"],
    horizontal=True,
)

if view == "التبريرات المستخدمة والقواعد المنطقية":
    st.markdown('<div class="card-surface">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">📐 التبريرات المستخدمة والقواعد المنطقية</div>', unsafe_allow_html=True)
    st.markdown(
        "يُستخدم **منطق التبرير** لتوضيح كيف اشتقّ النظام النتيجة من المقدمات والبيانات والقواعد، "
        "مع التمييز بين سلامة التبرير داخل النسق وبين ثبوت الحالة طبيًا."
    )
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### 1- الشروط والقضايا الأساسية")
        st.latex(r"A = P \land M \land Q \land S")
        st.markdown("- **P**: انخفاض تشبع الأكسجين (< 90%).")
        st.markdown("- **M**: وجود حركة للمريض أثناء القراءة.")
        st.markdown("- **Q**: انخفاض مؤشر جودة الإشارة (< 0.50).")
        st.markdown("- **S**: استقرار المؤشرات المصاحبة مقارنة بخط الأساس.")
    with c2:
        st.markdown("#### 2- قاعدة التطبيق (Application)")
        st.latex(r"A \rightarrow B")
        st.latex(r"\frac{s:(A \rightarrow B) \qquad t:A}{(s \cdot t):B}")
        st.markdown("يمثّل **s** مبرر القاعدة، و**t** مبرر تحقق الشروط، و**(s · t)** الحد التبريري المركب للنتيجة **B**.")
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="card-surface">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">🧩 أنواع المبررات الثلاثة المعتمدة</div>', unsafe_allow_html=True)
    df_types = pd.DataFrame(
        [
            {
                "نوع المبرر": "مبررات القياس والإشارة",
                "العناصر": "SpO2، HR، SBP، مؤشر جودة الإشارة (SQI)، حالة المستشعر",
                "الوظيفة": "تقدير القراءات الفورية وموثوقية الإشارة",
            },
            {
                "نوع المبرر": "مبررات السياق الزمني والحركي",
                "العناصر": "القراءات التاريخية، خط الأساس، حركة المريض، استقرار المؤشرات",
                "الوظيفة": "مقارنة الحالة الحالية بالسياق المعتاد للمريض",
            },
            {
                "نوع المبرر": "مبررات القواعد التشغيلية والسريرية",
                "العناصر": "قواعد الربط، القاعدة الاحترازية، ضوابط التصعيد السريري",
                "الوظيفة": "ضبط الاستدلال ومنع إهمال نقص البيانات أو الحالات الحرجة",
            },
        ]
    )
    st.dataframe(df_types, use_container_width=True, hide_index=True)
    st.markdown('</div>', unsafe_allow_html=True)

else:
    st.markdown('<div class="card-surface">', unsafe_allow_html=True)
    p_col, d_col = st.columns([2.2, 1.0])
    with p_col:
        preset = st.selectbox(
            "سيناريو محاكاة جاهز:",
            [
                "المثال التطبيقي: SpO2=88%، HR=82، SBP=122، SQI=0.35، حركة=نعم",
                "حدث حرج محتمل: SpO2=86%، HR=118، SBP=85، SQI=0.88",
                "قاعدة احترازية: غياب السياق التاريخي وجودة الإشارة",
                "استقرار طبيعي: SpO2=97%، HR=80، SBP=122، SQI=0.92",
            ],
        )
    with d_col:
        doctor_name = st.text_input("اسم الطبيب المناوب:", value="د. أحمد منصور — أخصائي ICU")
    st.markdown('</div>', unsafe_allow_html=True)

    d_spo2, d_hr, d_sbp, d_sqi, d_motion = 88.0, 82.0, 122.0, 0.35, True
    d_hist, d_has_sqi = True, True
    if preset.startswith("حدث حرج"):
        d_spo2, d_hr, d_sbp, d_sqi, d_motion = 86.0, 118.0, 85.0, 0.88, False
    elif preset.startswith("قاعدة احترازية"):
        d_spo2, d_hr, d_sbp, d_sqi, d_motion = 89.0, 84.0, 120.0, 0.0, False
        d_hist, d_has_sqi = False, False
    elif preset.startswith("استقرار طبيعي"):
        d_spo2, d_hr, d_sbp, d_sqi, d_motion = 97.0, 80.0, 122.0, 0.92, False

    col_ctrl, col_phone = st.columns([2.15, 1.1], gap="large")

    with col_ctrl:
        st.markdown('<div class="card-surface">', unsafe_allow_html=True)
        st.markdown('<div class="card-title">🖥️ محطة مراقبة المريض (سرير 04 - ICU)</div>', unsafe_allow_html=True)
        s1, s2 = st.columns(2)
        with s1:
            spo2 = st.slider("تشبع الأكسجين SpO2 (%)", 50.0, 100.0, d_spo2, 0.5)
            hr = st.slider("معدل النبض HR (bpm)", 30.0, 200.0, d_hr, 1.0)
            sbp = st.slider("ضغط الدم الانقباضي SBP (mmHg)", 50.0, 240.0, d_sbp, 1.0)
        with s2:
            sqi = st.slider("مؤشر جودة الإشارة (SQI)", 0.0, 1.0, d_sqi, 0.01)
            motion = st.checkbox("وجود حركة للمريض (M)", value=d_motion)
            has_history = st.checkbox("توافر خط الأساس / القراءات السابقة", value=d_hist)
            has_sqi = st.checkbox("توافر مؤشر جودة الإشارة", value=d_has_sqi)
        st.markdown('</div>', unsafe_allow_html=True)

    hist_df = generate_history()
    base_hr = float(hist_df["معدل النبض HR (bpm)"].mean())
    base_sbp = float(hist_df["ضغط الدم الانقباضي SBP (mmHg)"].mean())

    res = analyze_alert(
        spo2=spo2,
        hr=hr,
        sbp=sbp,
        sqi=sqi,
        motion=motion,
        base_hr=base_hr,
        base_sbp=base_sbp,
        has_history=has_history,
        has_sqi=has_sqi,
    )

    with col_phone:
        st.markdown(
            f"""
            <div class="smart-phone">
                <div class="phone-top">
                    <span>📱 ICU-Guard Alert</span>
                    <span>{datetime.now().strftime("%H:%M")}</span>
                </div>
                <div class="phone-section phone-doc">
                    <div><strong>👨‍⚕️ الطبيب:</strong> {doctor_name}</div>
                    <div><strong>🛏️ الموقع:</strong> العناية المركزة — سرير 04</div>
                </div>
                <div class="phone-section {res['phone_class']}">
                    <div><strong>🚨 الحالة:</strong> {res['status_label']}</div>
                    <div style="margin-top:4px;">{res['details']}</div>
                    <div style="margin-top:6px; font-size:0.8rem;">
                        SpO2: <strong>{spo2:.1f}%</strong> | HR: <strong>{hr:.0f}</strong> | SBP: <strong>{sbp:.0f}</strong> | SQI: <strong>{sqi:.2f}</strong>
                    </div>
                </div>
                <div class="phone-section phone-ack">
                    <div><strong>⚡ الإجراء المقترح:</strong> {res['action']}</div>
                    <div style="margin-top:6px;"><strong>📌 الاستجابة:</strong> {st.session_state.doctor_ack}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
        a_col1, a_col2 = st.columns(2)
        with a_col1:
            if st.button("✅ تأكيد الاستلام", use_container_width=True):
                st.session_state.doctor_ack = f"تم الاستلام بواسطة {doctor_name} ({datetime.now().strftime('%H:%M')})"
                st.rerun()
        with a_col2:
            if st.button("🩺 فحص سريري فوري", use_container_width=True):
                st.session_state.doctor_ack = f"قيد الفحص السريري — {doctor_name} ({datetime.now().strftime('%H:%M')})"
                st.rerun()

    st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(
            f"""<div class="metric-box"><div class="metric-lbl">تشبع الأكسجين (SpO2)</div>
            <div class="metric-num">{spo2:.1f}%</div><div class="metric-sub">الحد المرجعي: ≥ 90%</div></div>""",
            unsafe_allow_html=True,
        )
    with k2:
        st.markdown(
            f"""<div class="metric-box"><div class="metric-lbl">معدل النبض (HR)</div>
            <div class="metric-num">{hr:.0f} bpm</div><div class="metric-sub">خط الأساس: ≈ {base_hr:.1f}</div></div>""",
            unsafe_allow_html=True,
        )
    with k3:
        st.markdown(
            f"""<div class="metric-box"><div class="metric-lbl">ضغط الدم الانقباضي (SBP)</div>
            <div class="metric-num">{sbp:.0f} mmHg</div><div class="metric-sub">خط الأساس: ≈ {base_sbp:.1f}</div></div>""",
            unsafe_allow_html=True,
        )
    with k4:
        st.markdown(
            f"""<div class="metric-box"><div class="metric-lbl">جودة الإشارة (SQI)</div>
            <div class="metric-num">{sqi:.2f}</div><div class="metric-sub">حركة المريض: {'نعم' if motion else 'لا'}</div></div>""",
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)

    st.markdown('<div class="card-surface">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">🧠 مبررات القرار المنطقي (Explainable Justification)</div>', unsafe_allow_html=True)
    st.markdown(
        f"""
        <div class="just-panel">
            <span class="{res['pill_class']}">{res['status_label']}</span>
            <div><strong>القاعدة المعتمدة:</strong> <code>{res['formula']}</code> &nbsp;|&nbsp; <strong>الحد التبريري المركب:</strong> <code>{res['term']}</code></div>
            <div style="margin-top:6px;"><strong>التفاصيل:</strong> {res['details']}</div>
            <div style="margin-top:6px;"><strong>تفسير المبرر:</strong> {res['reason']}</div>
            <div style="margin-top:6px;"><strong>الإجراء المقترح:</strong> {res['action']}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.dataframe(pd.DataFrame(res["justifications"]), use_container_width=True, hide_index=True)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="card-surface">', unsafe_allow_html=True)
    st.markdown('<div class="card-title">📈 التحليل الزمني للمؤشرات الحيوية</div>', unsafe_allow_html=True)
    st.line_chart(
        hist_df.set_index("اللحظة")[["تشبع الأكسجين SpO2 (%)", "معدل النبض HR (bpm)"]],
        height=220,
    )

    b1, b2 = st.columns(2)
    with b1:
        if st.button("💾 تسجيل الحالة في سجل الأحداث", type="primary", use_container_width=True):
            st.session_state.events_log.append(
                {
                    "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "doctor": doctor_name,
                    "spo2": spo2,
                    "hr": hr,
                    "sbp": sbp,
                    "sqi": sqi,
                    "motion": "نعم" if motion else "لا",
                    "status_label": res["status_label"],
                    "details": res["details"],
                    "formula": res["formula"],
                    "term": res["term"],
                    "action": res["action"],
                    "reason": res["reason"],
                    "ack": st.session_state.doctor_ack,
                }
            )
            st.success("تم تسجيل الحالة والمبرر والاستجابة في السجل.")
    with b2:
        latest = (
            st.session_state.events_log[-1]
            if st.session_state.events_log
            else {
                "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "doctor": doctor_name,
                "spo2": spo2,
                "hr": hr,
                "sbp": sbp,
                "sqi": sqi,
                "motion": "نعم" if motion else "لا",
                "status_label": res["status_label"],
                "details": res["details"],
                "formula": res["formula"],
                "term": res["term"],
                "action": res["action"],
                "reason": res["reason"],
                "ack": st.session_state.doctor_ack,
            }
        )
        st.download_button(
            label="📥 تحميل تقرير الحالة والتبرير",
            data=build_report(latest).encode("utf-8"),
            file_name="icu_guard_report.txt",
            mime="text/plain",
            use_container_width=True,
        )
    st.markdown('</div>', unsafe_allow_html=True)

    if st.session_state.events_log:
        st.markdown('<div class="card-surface">', unsafe_allow_html=True)
        st.markdown('<div class="card-title">🗂️ سجل الأحداث والاستجابات</div>', unsafe_allow_html=True)
        for i, ev in enumerate(reversed(st.session_state.events_log)):
            real_i = len(st.session_state.events_log) - 1 - i
            ca, cb = st.columns([4, 1])
            with ca:
                st.write(
                    f"**[{ev['time']}]** — {ev['doctor']} | **{ev['status_label']}** | الحد: `{ev['term']}` | الاستجابة: **{ev['ack']}**"
                )
            with cb:
                if "تم الاستلام" not in ev["ack"]:
                    if st.button("تأكيد الاستلام", key=f"ack_{real_i}"):
                        st.session_state.events_log[real_i]["ack"] = f"تم الاستلام بواسطة {doctor_name}"
                        st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
