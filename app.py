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

    html, body, [class*="css"] {
        font-family: 'Cairo', sans-serif;
        direction: rtl;
        text-align: right;
    }

    .stApp {
        background: radial-gradient(circle at top right, #eff6ff 0%, #f8fafc 45%, #f1f5f9 100%);
    }

    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2.5rem;
        max-width: 1360px;
    }

    .hero-banner {
        background: linear-gradient(120deg, #0f172a 0%, #1e3a8a 55%, #0284c7 100%);
        color: #ffffff;
        border-radius: 20px;
        padding: 24px 28px;
        margin-bottom: 18px;
        box-shadow: 0 12px 28px rgba(15, 23, 42, 0.14);
        border: 1px solid rgba(255, 255, 255, 0.12);
    }

    .hero-pill {
        display: inline-block;
        background: rgba(255, 255, 255, 0.14);
        backdrop-filter: blur(6px);
        border: 1px solid rgba(255, 255, 255, 0.22);
        color: #e0f2fe;
        padding: 4px 12px;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 700;
        margin-bottom: 10px;
    }

    .hero-title {
        font-size: 1.85rem;
        font-weight: 800;
        margin: 0 0 6px 0;
        color: #ffffff;
    }

    .hero-sub {
        font-size: 0.98rem;
        color: #dbeafe;
        margin: 0;
    }

    .kpi-card {
        background: #ffffff;
        border-radius: 16px;
        padding: 16px 18px;
        border: 1px solid #e2e8f0;
        box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04);
    }

    .kpi-title {
        font-size: 0.85rem;
        color: #64748b;
        font-weight: 700;
        margin-bottom: 4px;
    }

    .kpi-val {
        font-size: 1.65rem;
        font-weight: 800;
        color: #0f172a;
        line-height: 1.2;
    }

    .kpi-note {
        font-size: 0.78rem;
        color: #475569;
        margin-top: 6px;
    }

    .glass-card {
        background: #ffffff;
        border-radius: 18px;
        padding: 20px 22px;
        border: 1px solid #e2e8f0;
        box-shadow: 0 6px 20px rgba(15, 23, 42, 0.05);
        margin-bottom: 16px;
    }

    .section-head {
        font-size: 1.15rem;
        font-weight: 800;
        color: #0f172a;
        margin-bottom: 12px;
        display: flex;
        align-items: center;
        gap: 8px;
    }

    .phone-shell {
        background: linear-gradient(165deg, #090d16 0%, #111827 50%, #1e293b 100%);
        border-radius: 34px;
        padding: 14px;
        border: 4px solid #334155;
        box-shadow: 0 18px 36px rgba(15, 23, 42, 0.24);
        max-width: 350px;
        margin: 0 auto;
        color: #f8fafc;
    }

    .phone-screen {
        background: #0f172a;
        border-radius: 24px;
        padding: 14px 13px 16px 13px;
        border: 1px solid rgba(148, 163, 184, 0.18);
    }

    .phone-island {
        width: 88px;
        height: 16px;
        background: #020617;
        border-radius: 999px;
        margin: 0 auto 12px auto;
        border: 1px solid rgba(255, 255, 255, 0.08);
    }

    .phone-header-bar {
        display: flex;
        justify-content: space-between;
        align-items: center;
        font-size: 0.76rem;
        color: #94a3b8;
        margin-bottom: 10px;
        padding-bottom: 6px;
        border-bottom: 1px solid rgba(148, 163, 184, 0.15);
    }

    .notif-card {
        background: rgba(30, 41, 59, 0.92);
        border-radius: 14px;
        padding: 11px 12px;
        margin-bottom: 10px;
        border-right: 4px solid #f59e0b;
    }

    .notif-card-crit {
        background: rgba(69, 10, 10, 0.85);
        border-radius: 14px;
        padding: 11px 12px;
        margin-bottom: 10px;
        border-right: 4px solid #ef4444;
    }

    .notif-card-ok {
        background: rgba(6, 78, 59, 0.72);
        border-radius: 14px;
        padding: 11px 12px;
        margin-bottom: 10px;
        border-right: 4px solid #10b981;
    }

    .notif-card-info {
        background: rgba(23, 37, 84, 0.85);
        border-radius: 14px;
        padding: 11px 12px;
        margin-bottom: 6px;
        border-right: 4px solid #38bdf8;
    }

    .just-banner {
        background: linear-gradient(90deg, #eff6ff 0%, #f8fafc 100%);
        border: 1px solid #bfdbfe;
        border-right: 6px solid #1d4ed8;
        border-radius: 16px;
        padding: 18px 20px;
        margin-bottom: 14px;
    }

    .tag-pill {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 999px;
        font-size: 0.82rem;
        font-weight: 800;
        margin-bottom: 8px;
    }

    .tag-warn { background: #fef3c7; color: #92400e; border: 1px solid #fcd34d; }
    .tag-crit { background: #fee2e2; color: #991b1b; border: 1px solid #fca5a5; }
    .tag-safe { background: #dcfce7; color: #166534; border: 1px solid #86efac; }

    div[data-testid="stRadio"] > div {
        background: #ffffff;
        padding: 6px 12px;
        border-radius: 14px;
        border: 1px solid #e2e8f0;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def init_state():
    if "events_log" not in st.session_state:
        st.session_state.events_log = []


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
        tag_class = "tag-warn"
        notif_class = "notif-card"
        formula = "Precautionary : (¬H ∨ ¬Q_avail) → Escalate_Review"
        term = "(s_prec · t_missing)"
        action = "تصعيد الإنذار للمراجعة السريرية الفورية لعدم اكتمال السياق أو مؤشر جودة الإشارة."
        reason = "تعذر التحقق الكامل من السياق أو جودة الإشارة؛ فُعّلت القاعدة الاحترازية دون افتراض الاستقرار."
    elif cond_a:
        status_label = "أثر حركي / اضطراب إشارة محتمل"
        tag_class = "tag-warn"
        notif_class = "notif-card"
        formula = "s : (A → B)   |   A = P ∧ M ∧ Q ∧ S"
        term = "(s · t)"
        action = "تحقق عاجل من القراءة وفحص المستشعر وجودة الإشارة مع استمرار المراقبة وإخطار الفريق الطبي."
        reason = (
            f"انخفض SpO2 إلى {spo2:.1f}% مع وجود حركة ({'نعم' if motion else 'لا'}) "
            f"وجودة إشارة ({sqi:.2f}) واستقرار HR ({hr:.0f}) وSBP ({sbp:.0f}) مقارنة بخط الأساس."
        )
    elif p_low_spo2 and (not s_stable or sbp < 90.0):
        status_label = "حدث حرج محتمل — تصعيد فوري"
        tag_class = "tag-crit"
        notif_class = "notif-card-crit"
        formula = "s_crit : (P ∧ ¬S) → Critical_Alert"
        term = "(s_crit · t_crit)"
        action = "تصعيد فوري للإنذار إلى الطبيب وفريق العناية المركزة لتقييم الحالة سريريًا."
        reason = "اقترن انخفاض تشبع الأكسجين بتغير في المؤشرات الحيوية المصاحبة مقارنة بخط الأساس."
    else:
        status_label = "مؤشرات مستقرة نسبيًا"
        tag_class = "tag-safe"
        notif_class = "notif-card-ok"
        formula = "s_norm : (¬P ∧ S) → Routine_Monitoring"
        term = "(s_norm · t_norm)"
        action = "تسجيل القراءة في السجل ومواصلة المراقبة الدورية دون إزعاج."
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
            "التفاصيل": f"خط الأساس (HR≈{base_hr:.1f}, SBP≈{base_sbp:.1f})، حركة={'نعم' if motion else 'لا'}، استقرار المؤشرات={'نعم' if s_stable else 'لا'}",
        },
        {
            "نوع المبرر": "مبررات القواعد التشغيلية والسريرية",
            "الحد": "s_rule",
            "التفاصيل": f"القاعدة: {formula} | الحد المركب: {term}",
        },
    ]

    return {
        "status_label": status_label,
        "tag_class": tag_class,
        "notif_class": notif_class,
        "formula": formula,
        "term": term,
        "action": action,
        "reason": reason,
        "justifications": justifications,
    }


def build_report(event: dict) -> str:
    lines = [
        "تقرير حالة إنذار العناية المركزة — ICU-Guard Agent",
        f"الوقت: {event['time']}",
        f"القراءات: SpO2={event['spo2']}% | HR={event['hr']} bpm | SBP={event['sbp']} mmHg | SQI={event['sqi']:.2f} | حركة={event['motion']}",
        f"التصنيف: {event['status_label']}",
        f"القاعدة: {event['formula']}",
        f"الحد التبريري المركب: {event['term']}",
        f"الإجراء: {event['action']}",
        f"السبب المنطقي: {event['reason']}",
    ]
    return "\n".join(lines)


init_state()

st.markdown(
    """
    <div class="hero-banner">
        <div class="hero-pill">منطق التبرير القابل للتفسير • وحدة العناية المركزة (سرير 04)</div>
        <div class="hero-title">🩺 حارس العناية الذكي | ICU-Guard Agent</div>
        <div class="hero-sub">
            منصة مساندة لتفسير الإنذارات الطبية وربط القراءات والمؤشرات بالقواعد المنطقية وحدود التبرير دون الإخلال بالتقييم السريري.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

view = st.radio(
    "التنقل بين الشاشات:",
    ["لوحة المراقبة والتنبيه (مع الهاتف)", "التبريرات المستخدمة والقواعد المنطقية"],
    horizontal=True,
)

if view == "التبريرات المستخدمة والقواعد المنطقية":
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-head">📐 التبريرات المستخدمة والقواعد المنطقية في النظام</div>', unsafe_allow_html=True)
    st.markdown(
        "يُوظَّف **منطق التبرير** كإطار صوري يبيّن الأساس الاستدلالي للنتيجة عبر ربط المقدمات والبيانات والقواعد "
        "بحدود تبرير قابلة للمراجعة، مع التمييز الواضح بين سلامة الاستدلال داخل النسق وبين التحقق السريري الفعلي."
    )

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### 1- الرموز والقضايا الشرطية")
        st.latex(r"A = P \land M \land Q \land S")
        st.markdown("- **P**: انخفاض تشبع الأكسجين (< 90%).")
        st.markdown("- **M**: وجود حركة للمريض أثناء تسجيل القراءة.")
        st.markdown("- **Q**: انخفاض مؤشر جودة الإشارة (< 0.50).")
        st.markdown("- **S**: استقرار المؤشرات الحيوية المصاحبة مقارنة بخط الأساس.")
    with c2:
        st.markdown("#### 2- القاعدة وقاعدة التطبيق (Application)")
        st.latex(r"A \rightarrow B")
        st.latex(r"\frac{s:(A \rightarrow B) \qquad t:A}{(s \cdot t):B}")
        st.markdown(
            "يمثّل **s** الحد التبريري للقاعدة، و**t** حد تحقق الشروط، و**(s · t)** الحد التبريري المركب المسند للنتيجة **B**."
        )
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-head">🧩 تصنيف أنواع المبررات الثلاثة</div>', unsafe_allow_html=True)
    df_types = pd.DataFrame(
        [
            {
                "نوع المبرر": "مبررات القياس والإشارة",
                "المكونات": "SpO2، HR، SBP، مؤشر جودة الإشارة (SQI)، حالة المستشعر",
                "الوظيفة المنطقية": "تحديد القراءات الفورية ومستوى موثوقية الإشارة",
            },
            {
                "نوع المبرر": "مبررات السياق الزمني والحركي",
                "المكونات": "القراءات السابقة، خط الأساس، مؤشرات الحركة، استقرار المؤشرات",
                "الوظيفة المنطقية": "تفسير التغيرات في ضوء المسار المعتاد للمريض",
            },
            {
                "نوع المبرر": "مبررات القواعد التشغيلية والسريرية",
                "المكونات": "قواعد الربط، القاعدة الاحترازية، ضوابط التصعيد السريري",
                "الوظيفة المنطقية": "ضبط الاشتقاق ومنع إهمال نقص البيانات أو الحالات الحرجة",
            },
        ]
    )
    st.dataframe(df_types, use_container_width=True, hide_index=True)
    st.markdown('</div>', unsafe_allow_html=True)

else:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    preset = st.selectbox(
        "اختر سيناريو محاكاة جاهزًا:",
        [
            "المثال التطبيقي: SpO2=88%، HR=82، SBP=122، SQI=0.35، حركة=نعم",
            "حدث حرج محتمل: SpO2=86%، HR=118، SBP=85، SQI=0.88",
            "قاعدة احترازية: غياب السياق التاريخي وجودة الإشارة",
            "استقرار طبيعي: SpO2=97%، HR=80، SBP=122، SQI=0.92",
        ],
    )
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

    col_main, col_side = st.columns([2.25, 1.05], gap="large")

    with col_main:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-head">🖥️ لوحة مراقبة المؤشرات الحيوية (سرير 04)</div>', unsafe_allow_html=True)
        s1, s2 = st.columns(2)
        with s1:
            spo2 = st.slider("تشبع الأكسجين SpO2 (%)", 50.0, 100.0, d_spo2, 0.5)
            hr = st.slider("معدل ضربات القلب HR (bpm)", 30.0, 200.0, d_hr, 1.0)
            sbp = st.slider("ضغط الدم الانقباضي SBP (mmHg)", 50.0, 240.0, d_sbp, 1.0)
        with s2:
            sqi = st.slider("مؤشر جودة الإشارة (SQI)", 0.0, 1.0, d_sqi, 0.01)
            motion = st.checkbox("وجود حركة للمريض (M)", value=d_motion)
            has_history = st.checkbox("توافر خط الأساس / القراءات التاريخية", value=d_hist)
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

    with col_side:
        st.markdown(
            f"""
            <div class="phone-shell">
                <div class="phone-screen">
                    <div class="phone-island"></div>
                    <div class="phone-header-bar">
                        <span>ICU-Guard Mobile</span>
                        <span>{datetime.now().strftime("%H:%M")}</span>
                    </div>
                    <div class="{res['notif_class']}">
                        <div style="font-weight:800; font-size:0.88rem; margin-bottom:4px;">
                            {res['status_label']}
                        </div>
                        <div style="font-size:0.8rem; color:#e2e8f0;">
                            SpO2: <b>{spo2:.1f}%</b> • HR: <b>{hr:.0f}</b> • SBP: <b>{sbp:.0f}</b>
                        </div>
                        <div style="font-size:0.78rem; color:#cbd5e1; margin-top:3px;">
                            SQI: <b>{sqi:.2f}</b> • حركة: <b>{'نعم' if motion else 'لا'}</b>
                        </div>
                    </div>
                    <div class="notif-card-info">
                        <div style="font-weight:700; font-size:0.78rem; color:#7dd3fc;">
                            الحد التبريري المركب: {res['term']}
                        </div>
                        <div style="font-size:0.8rem; color:#f1f5f9; margin-top:4px; line-height:1.45;">
                            {res['action']}
                        </div>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.markdown(
            f"""<div class="kpi-card"><div class="kpi-title">تشبع الأكسجين (SpO2)</div>
            <div class="kpi-val">{spo2:.1f}%</div><div class="kpi-note">الحد المرجعي: ≥ 90%</div></div>""",
            unsafe_allow_html=True,
        )
    with m2:
        st.markdown(
            f"""<div class="kpi-card"><div class="kpi-title">معدل النبض (HR)</div>
            <div class="kpi-val">{hr:.0f} <span style="font-size:0.95rem;">bpm</span></div>
            <div class="kpi-note">خط الأساس: ≈ {base_hr:.1f}</div></div>""",
            unsafe_allow_html=True,
        )
    with m3:
        st.markdown(
            f"""<div class="kpi-card"><div class="kpi-title">ضغط الدم الانقباضي (SBP)</div>
            <div class="kpi-val">{sbp:.0f} <span style="font-size:0.95rem;">mmHg</span></div>
            <div class="kpi-note">خط الأساس: ≈ {base_sbp:.1f}</div></div>""",
            unsafe_allow_html=True,
        )
    with m4:
        st.markdown(
            f"""<div class="kpi-card"><div class="kpi-title">جودة الإشارة (SQI)</div>
            <div class="kpi-val">{sqi:.2f}</div><div class="kpi-note">حركة المريض: {'نعم' if motion else 'لا'}</div></div>""",
            unsafe_allow_html=True,
        )

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-head">🧠 مبررات القرار المنطقي (Explainable Justification)</div>', unsafe_allow_html=True)
    st.markdown(
        f"""
        <div class="just-banner">
            <span class="tag-pill {res['tag_class']}">{res['status_label']}</span>
            <div style="margin-top:6px;"><b>القاعدة المعتمدة:</b> <code>{res['formula']}</code> &nbsp;|&nbsp; <b>الحد التبريري المركب:</b> <code>{res['term']}</code></div>
            <div style="margin-top:8px;"><b>المبرر والتفسير:</b> {res['reason']}</div>
            <div style="margin-top:6px;"><b>الإجراء المقترح:</b> {res['action']}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.dataframe(pd.DataFrame(res["justifications"]), use_container_width=True, hide_index=True)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-head">📈 التحليل الزمني وترابط المؤشرات الحيوية</div>', unsafe_allow_html=True)
    st.line_chart(
        hist_df.set_index("اللحظة")[["تشبع الأكسجين SpO2 (%)", "معدل النبض HR (bpm)"]],
        height=230,
    )

    b1, b2 = st.columns(2)
    with b1:
        if st.button("💾 تسجيل الحالة في سجل الأحداث", type="primary", use_container_width=True):
            st.session_state.events_log.append(
                {
                    "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "spo2": spo2,
                    "hr": hr,
                    "sbp": sbp,
                    "sqi": sqi,
                    "motion": "نعم" if motion else "لا",
                    "status_label": res["status_label"],
                    "formula": res["formula"],
                    "term": res["term"],
                    "action": res["action"],
                    "reason": res["reason"],
                    "ack": "بانتظار التأكيد",
                }
            )
            st.success("تم تسجيل الحالة والمبرر في السجل.")
    with b2:
        latest = (
            st.session_state.events_log[-1]
            if st.session_state.events_log
            else {
                "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "spo2": spo2,
                "hr": hr,
                "sbp": sbp,
                "sqi": sqi,
                "motion": "نعم" if motion else "لا",
                "status_label": res["status_label"],
                "formula": res["formula"],
                "term": res["term"],
                "action": res["action"],
                "reason": res["reason"],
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
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown('<div class="section-head">🗂️ سجل الأحداث والاستجابات</div>', unsafe_allow_html=True)
        for i, ev in enumerate(reversed(st.session_state.events_log)):
            real_i = len(st.session_state.events_log) - 1 - i
            ca, cb = st.columns([4, 1])
            with ca:
                st.write(
                    f"**[{ev['time']}]** {ev['status_label']} | الحد: `{ev['term']}` | الحالة: **{ev['ack']}**"
                )
            with cb:
                if ev["ack"] != "تم التأكيد":
                    if st.button("تأكيد الاستلام", key=f"ack_{real_i}"):
                        st.session_state.events_log[real_i]["ack"] = "تم التأكيد"
                        st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
