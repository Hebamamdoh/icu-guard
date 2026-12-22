from datetime import datetime
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="حارس العناية الذكي | ICU-Guard Agent",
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
        padding-top: 1rem;
        padding-bottom: 2.5rem;
        max-width: 1400px;
    }

    div[data-testid="stSlider"] > div {
        direction: ltr;
    }
    div[data-testid="stSlider"] label {
        direction: rtl;
        text-align: right;
        width: 100%;
        font-weight: 700;
        color: #1e293b;
        font-size: 0.92rem;
    }

    .top-navy-bar {
        background: linear-gradient(90deg, #0b2559 0%, #133b8a 60%, #1d4ed8 100%);
        color: #ffffff !important;
        border-radius: 10px;
        padding: 16px 22px;
        margin-bottom: 12px;
        box-shadow: 0 4px 12px rgba(11, 37, 89, 0.16);
    }
    .top-navy-title {
        font-size: 1.5rem;
        font-weight: 800;
        color: #ffffff !important;
        margin: 0 0 4px 0;
    }
    .top-navy-sub {
        font-size: 0.88rem;
        color: #dbeafe !important;
        margin: 0;
    }

    .status-strip {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 10px;
        padding: 8px 14px;
        margin-bottom: 14px;
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
    }
    .chip-item {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background: #f8fafc;
        border: 1px solid #cbd5e1;
        border-radius: 999px;
        padding: 4px 12px;
        font-size: 0.82rem;
        font-weight: 700;
        color: #1e293b;
    }

    .ui-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 16px 20px;
        margin-bottom: 14px;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
    }
    .ui-card-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 12px;
        padding-bottom: 8px;
        border-bottom: 1px solid #f1f5f9;
    }
    .ui-card-title {
        font-size: 1.05rem;
        font-weight: 800;
        color: #0f172a;
    }

    .summary-green-box {
        background: #f0fdf4;
        border: 1px solid #86efac;
        border-right: 5px solid #16a34a;
        border-radius: 8px;
        padding: 12px 14px;
        margin-bottom: 12px;
        font-size: 0.88rem;
        line-height: 1.65;
        color: #0f172a;
    }
    .summary-green-title {
        font-weight: 800;
        color: #15803d;
        margin-bottom: 4px;
    }

    .ev-row {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        padding: 9px 12px;
        margin-bottom: 8px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 10px;
        font-size: 0.84rem;
    }
    .ev-badge-ok {
        background: #dcfce7;
        color: #166534;
        border-radius: 6px;
        padding: 2px 8px;
        font-weight: 700;
        font-size: 0.76rem;
        white-space: nowrap;
    }
    .ev-badge-warn {
        background: #fef3c7;
        color: #92400e;
        border-radius: 6px;
        padding: 2px 8px;
        font-weight: 700;
        font-size: 0.76rem;
        white-space: nowrap;
    }

    .phone-outer {
        background: #0f172a;
        border: 4px solid #334155;
        border-radius: 26px;
        padding: 14px 12px;
        box-shadow: 0 12px 28px rgba(15, 23, 42, 0.22);
        color: #f8fafc !important;
    }
    .phone-outer * {
        color: #f8fafc !important;
    }
    .phone-title-box {
        text-align: center;
        padding-bottom: 8px;
        margin-bottom: 10px;
        border-bottom: 1px solid rgba(148, 163, 184, 0.25);
    }
    .phone-pill-dark {
        background: #1e293b;
        border: 1px solid #475569;
        border-radius: 8px;
        padding: 6px 10px;
        text-align: center;
        font-size: 0.78rem;
        font-weight: 700;
        margin-bottom: 10px;
    }
    .phone-metric-card {
        background: #1e293b;
        border-right: 4px solid #f59e0b;
        border-radius: 8px;
        padding: 8px 10px;
        margin-bottom: 8px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 8px;
        font-size: 0.78rem;
    }
    .phone-metric-card.crit {
        border-right-color: #ef4444;
    }
    .phone-metric-card.ok {
        border-right-color: #10b981;
    }
    .phone-val-tag {
        background: #334155;
        border-radius: 6px;
        padding: 2px 7px;
        font-weight: 800;
        font-size: 0.74rem;
        white-space: nowrap;
    }
    .phone-just-summary {
        background: #172033;
        border: 1px solid #334155;
        border-radius: 10px;
        padding: 9px 10px;
        margin-top: 8px;
        font-size: 0.75rem;
        line-height: 1.55;
    }
    .status-pill-amber {
        background: #fef3c7;
        color: #92400e;
        border: 1px solid #fcd34d;
        border-radius: 999px;
        padding: 3px 12px;
        font-size: 0.78rem;
        font-weight: 800;
    }
    .status-pill-red {
        background: #fee2e2;
        color: #991b1b;
        border: 1px solid #fca5a5;
        border-radius: 999px;
        padding: 3px 12px;
        font-size: 0.78rem;
        font-weight: 800;
    }
    .status-pill-green {
        background: #dcfce7;
        color: #166534;
        border: 1px solid #86efac;
        border-radius: 999px;
        padding: 3px 12px;
        font-size: 0.78rem;
        font-weight: 800;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def init_state():
    if "events_log" not in st.session_state:
        st.session_state.events_log = []
    if "ack_text" not in st.session_state:
        st.session_state.ack_text = "بانتظار تأكيد استلام الطبيب المناوب"
    if "last_sync" not in st.session_state:
        st.session_state.last_sync = datetime.now().strftime("%H:%M:%S")


def generate_history(n_points: int = 24, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    steps = [f"T-{n_points - i}" for i in range(n_points)]
    hr = np.round(rng.normal(81.0, 2.2, size=n_points), 1)
    spo2 = np.round(rng.normal(97.0, 0.7, size=n_points), 1)
    sbp = np.round(rng.normal(122.0, 3.0, size=n_points), 1)
    sqi = np.round(rng.uniform(0.85, 0.98, size=n_points), 2)
    return pd.DataFrame(
        {
            "اللحظة": steps,
            "تشبع الأكسجين SpO2 (%)": spo2,
            "معدل النبض HR": hr,
            "ضغط الدم الانقباضي SBP": sbp,
            "جودة الإشارة SQI": sqi,
        }
    )


def evaluate_case(
    spo2: float,
    target_spo2: float,
    hr: float,
    sbp: float,
    sqi: float,
    motion: bool,
    base_hr: float,
    base_sbp: float,
) -> dict:
    p_low = spo2 < target_spo2
    m_motion = bool(motion)
    q_low = sqi < 0.50
    hr_ok = abs(hr - base_hr) <= 12.0
    sbp_ok = abs(sbp - base_sbp) <= 18.0
    s_stable = hr_ok and sbp_ok

    cond_motion_artifact = p_low and m_motion and q_low and s_stable
    cond_critical = p_low and ((not s_stable) or (sbp < 90.0))

    if cond_motion_artifact:
        category = "أثر حركي / اضطراب إشارة محتمل"
        pill_cls = "status-pill-amber"
        card_cls = ""
        formula = "s : (A → B)   |   A = P ∧ M ∧ Q ∧ S"
        term = "(s · t)"
        summary = (
            f"يُرجّح مسار الإنذار في هاتف الطبيب أن هبوط SpO2 إلى {spo2:.1f}% يترافق مع حركة المريض "
            f"وضعف جودة الإشارة (SQI={sqi:.2f})، بينما بقيت المؤشرات المصاحبة (HR={hr:.0f}، SBP={sbp:.0f}) "
            f"متوافقة مع خط الأساس. وعليه يوصى بالتحقق السريع من المستشعر وإعادة التقييم دون إغفال المتابعة."
        )
        counterfactual = (
            "الاختيار البديل المضاد (Counterfactual): لو لم يظهر أثر حركي أو ضعف في جودة الإشارة مع استمرار "
            "انخفاض SpO2، لانتقل التقييم فورًا نحو حالة حرجة تستدعي تصعيدًا أعلى."
        )
        action = "تحقق عاجل من المستشعر وجودة الإشارة مع استمرار المراقبة وإخطار الفريق الطبي."
    elif cond_critical:
        category = "حالة حرجة محتملة — تصعيد فوري"
        pill_cls = "status-pill-red"
        card_cls = "crit"
        formula = "s_crit : (P ∧ ¬S) → Critical_Alert"
        term = "(s_crit · t_crit)"
        summary = (
            f"رُصد انخفاض في تشبع الأكسجين ({spo2:.1f}%) مقترنًا بتغير في المؤشرات الحيوية المصاحبة "
            f"(HR={hr:.0f}، SBP={sbp:.0f}) مقارنة بخط الأساس؛ مما يستدعي تصعيدًا عاجلًا وتقييمًا طبيًا مباشرًا."
        )
        counterfactual = (
            "الاختيار البديل المضاد (Counterfactual): لو ظلت المؤشرات الحيوية المصاحبة مستقرة مع وجود "
            "حركة واضحة وضعف جودة الإشارة، لتم تصنيف الحالة ضمن اشتباه الأثر الحركي أولًا."
        )
        action = "تصعيد فوري للإنذار إلى الطبيب المناوب وفريق العناية المركزة للتقييم السريري."
    else:
        category = "مؤشرات مستقرة / متابعة اعتيادية"
        pill_cls = "status-pill-green"
        card_cls = "ok"
        formula = "s_norm : (¬P ∧ S) → Routine_Monitoring"
        term = "(s_norm · t_norm)"
        summary = (
            f"المؤشرات الحيوية مستقرة نسبيًا (SpO2={spo2:.1f}%، HR={hr:.0f}، SBP={sbp:.0f}، SQI={sqi:.2f}) "
            f"ولا توجد مؤشرات حادة تستدعي تصعيد الإنذار."
        )
        counterfactual = (
            "الاختيار البديل المضاد (Counterfactual): في حال هبوط SpO2 دون الحد المستهدف أو تغير "
            "المؤشرات المصاحبة، يُعاد تقييم الحالة وفق قواعد الأثر الحركي أو التصعيد الحرج."
        )
        action = "تسجيل القراءة ومواصلة المراقبة الدورية."

    evidences = [
        {
            "title": f"هبوط SpO2 دون الحد (< {target_spo2:.0f}%)",
            "sub": f"القيمة الحالية: {spo2:.1f}%",
            "ok": p_low,
            "badge": "متحقق" if p_low else "غير متحقق",
        },
        {
            "title": "أثر حركي أو ضعف إشارة (SQI < 0.50)",
            "sub": f"حركة: {'نعم' if motion else 'لا'} | جودة الإشارة: {sqi:.2f}",
            "ok": m_motion or q_low,
            "badge": "مؤشر قائم" if (m_motion or q_low) else "طبيعي",
        },
        {
            "title": "توافق النبض والضغط مع خط الأساس",
            "sub": f"HR: {hr:.0f} (أساس ≈ {base_hr:.0f}) | SBP: {sbp:.0f} (أساس ≈ {base_sbp:.0f})",
            "ok": s_stable,
            "badge": "متوافق" if s_stable else "متغير",
        },
    ]

    return {
        "category": category,
        "pill_cls": pill_cls,
        "card_cls": card_cls,
        "formula": formula,
        "term": term,
        "summary": summary,
        "counterfactual": counterfactual,
        "action": action,
        "evidences": evidences,
    }


def make_report_text(doctor: str, spo2: float, hr: float, sbp: float, sqi: float, motion: bool, res: dict, ack: str) -> str:
    lines = [
        "==========================================================",
        "تقرير حالة وملخص التبرير — ICU-Guard Agent (سرير 04)",
        "==========================================================",
        f"التوقيت: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"الطبيب المناوب: {doctor}",
        f"القراءات: SpO2={spo2:.1f}% | HR={hr:.0f} bpm | SBP={sbp:.0f} mmHg | SQI={sqi:.2f} | حركة={'نعم' if motion else 'لا'}",
        f"التصنيف: {res['category']}",
        f"القاعدة: {res['formula']}",
        f"الحد التبريري المركب: {res['term']}",
        f"الخلاصة التبريرية: {res['summary']}",
        f"البديل المضاد: {res['counterfactual']}",
        f"الإجراء المقترح: {res['action']}",
        f"حالة الاستجابة: {ack}",
        "==========================================================",
    ]
    return "\n".join(lines)


init_state()

st.markdown(
    """
    <div class="top-navy-bar">
        <div class="top-navy-title">🩺 حارس العناية الذكي | ICU-Guard Agent</div>
        <div class="top-navy-sub">
            منظومة ذكية لتفسير الإنذار السريري وتبرير القرارات الطبية وتقليل الإنذارات الكاذبة في غرف العناية المركزة
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="status-strip">
        <div style="display:flex; flex-wrap:wrap; gap:8px; align-items:center;">
            <span class="chip-item">🟢 مؤشرات مستقرة / طبيعية</span>
            <span class="chip-item">🟡 اشتباه أثر حركي / حركة مريض</span>
            <span class="chip-item">🔴 حالة حرجة</span>
        </div>
        <div style="font-size:0.8rem; color:#475569; font-weight:700;">
            وحدة العناية المركزة • سرير 04 - ICU
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

col_nav, col_sync, col_save = st.columns([2.4, 1.0, 1.0])
with col_nav:
    screen = st.radio(
        "اختر الشاشة:",
        ["لوحة المراقبة والتنبيه", "شاشة التبريرات والقواعد المنطقية"],
        horizontal=True,
        label_visibility="collapsed",
    )
with col_sync:
    if st.button("🔄 تحديث / إرسال بيانات", use_container_width=True):
        st.session_state.last_sync = datetime.now().strftime("%H:%M:%S")
        st.toast(f"تم تحديث البيانات في {st.session_state.last_sync}")
with col_save:
    save_clicked = st.button("💾 حفظ الأحداث (تصدير بيانات)", use_container_width=True)

if screen == "شاشة التبريرات والقواعد المنطقية":
    st.markdown('<div class="ui-card">', unsafe_allow_html=True)
    st.markdown('<div class="ui-card-title">📐 التبريرات المستخدمة والقواعد المنطقية في النظام</div>', unsafe_allow_html=True)
    st.markdown(
        "يُوظَّف **منطق التبرير** لربط المعطيات والبيانات والقواعد التشغيلية بحدود تبرير قابلة للمراجعة، "
        "مع التمييز بين سلامة الاستدلال داخل النسق وبين التقييم السريري النهائي."
    )
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### 1- الشروط والقضايا الأساسية")
        st.latex(r"A = P \land M \land Q \land S")
        st.markdown("- **P**: انخفاض تشبع الأكسجين دون الحد المستهدف.")
        st.markdown("- **M**: وجود حركة للمريض أثناء تسجيل القراءة.")
        st.markdown("- **Q**: انخفاض مؤشر جودة الإشارة (< 0.50).")
        st.markdown("- **S**: استقرار المؤشرات الحيوية المصاحبة مقارنة بخط الأساس.")
    with c2:
        st.markdown("#### 2- القاعدة وقاعدة التطبيق (Application)")
        st.latex(r"A \rightarrow B")
        st.latex(r"\frac{s:(A \rightarrow B) \qquad t:A}{(s \cdot t):B}")
        st.markdown("يمثّل **s** الحد التبريري للقاعدة، و**t** حد تحقق الشروط، و**(s · t)** الحد التبريري المركب للنتيجة **B**.")
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="ui-card">', unsafe_allow_html=True)
    st.markdown('<div class="ui-card-title">🧩 أنواع المبررات الثلاثة المعتمدة</div>', unsafe_allow_html=True)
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
    col_main, col_phone = st.columns([2.15, 1.05], gap="medium")

    with col_main:
        st.markdown('<div class="ui-card">', unsafe_allow_html=True)
        st.markdown('<div class="ui-card-title">🖥️ محطة مراقبة المريض (سرير 04 - ICU)</div>', unsafe_allow_html=True)

        doctor_name = st.text_input("الطبيب المناوب:", value="د. أحمد منصور — أخصائي العناية المركزة")

        r1, r2 = st.columns(2)
        with r1:
            spo2 = st.slider("تشبع الأكسجين SpO2 (%)", 50.0, 100.0, 88.0, 0.5)
            hr = st.slider("معدل النبض HR (نبضة/دقيقة)", 30.0, 200.0, 82.0, 1.0)
            sqi = st.slider("مؤشر جودة الإشارة (SQI)", 0.0, 1.0, 0.35, 0.01)
        with r2:
            target_spo2 = st.slider("الحد المستهدف لتشبع الأكسجين (%)", 80.0, 98.0, 90.0, 1.0)
            sbp = st.slider("ضغط الدم الانقباضي SBP (ملم زئبقي)", 50.0, 240.0, 122.0, 1.0)
            motion = st.checkbox("رصد حركة المريض / اضطراب حركي", value=True)
            st.caption("محاكاة حركة المريض أو اضطراب الإشارة أثناء القياس")

        st.markdown('</div>', unsafe_allow_html=True)

        hist_df = generate_history()
        base_hr = float(hist_df["معدل النبض HR"].mean())
        base_sbp = float(hist_df["ضغط الدم الانقباضي SBP"].mean())
        res = evaluate_case(spo2, target_spo2, hr, sbp, sqi, motion, base_hr, base_sbp)

        if save_clicked:
            st.session_state.events_log.append(
                {
                    "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "doctor": doctor_name,
                    "spo2": spo2,
                    "hr": hr,
                    "sbp": sbp,
                    "sqi": sqi,
                    "motion": motion,
                    "category": res["category"],
                    "term": res["term"],
                    "ack": st.session_state.ack_text,
                }
            )
            st.success("تم حفظ الحالة والمبرر في سجل الأحداث.")

        st.markdown('<div class="ui-card">', unsafe_allow_html=True)
        st.markdown(
            f"""
            <div class="ui-card-header">
                <span class="ui-card-title">🧠 شاشة مبررات القرار المنطقي (Explainable Justification)</span>
                <span class="{res['pill_cls']}">تصنيف الحالة: {res['category']}</span>
            </div>
            <div class="summary-green-box">
                <div class="summary-green-title">الخلاصة التبريرية للقرار:</div>
                <div>{res['summary']}</div>
                <div style="margin-top:6px; font-size:0.82rem; color:#1e293b;">
                    <b>القاعدة:</b> <code>{res['formula']}</code> &nbsp;|&nbsp; <b>الحد التبريري المركب:</b> <code>{res['term']}</code>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        for ev in res["evidences"]:
            badge_cls = "ev-badge-warn" if ev["ok"] else "ev-badge-ok"
            st.markdown(
                f"""
                <div class="ev-row">
                    <div>
                        <div style="font-weight:700; color:#0f172a;">{ev['title']}</div>
                        <div style="font-size:0.78rem; color:#64748b;">{ev['sub']}</div>
                    </div>
                    <span class="{badge_cls}">{ev['badge']}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown(
            f"""
            <div class="ev-row" style="background:#eff6ff; border-color:#bfdbfe;">
                <div style="font-size:0.82rem; color:#1e3a8a; font-weight:600;">
                    {res['counterfactual']}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown('</div>', unsafe_allow_html=True)

    with col_phone:
        st.markdown(
            f"""
            <div class="phone-outer">
                <div class="phone-title-box">
                    <div style="font-weight:800; font-size:0.95rem;">📱 تطبيق الطبيب المناوب</div>
                    <div style="font-size:0.75rem; color:#cbd5e1 !important;">تنبيهات وحدة العناية المركزة (سرير 04)</div>
                    <div style="font-size:0.74rem; color:#93c5fd !important; margin-top:2px;">{doctor_name}</div>
                </div>
                <div class="phone-pill-dark">
                    🔔 تنبيه فوري — {res['category']}
                </div>
                <div class="phone-metric-card {res['card_cls']}">
                    <div>
                        <div style="font-weight:700;">تشبع الأكسجين</div>
                        <div style="font-size:0.72rem; color:#cbd5e1 !important;">الحد المستهدف {target_spo2:.0f}%</div>
                    </div>
                    <span class="phone-val-tag">{spo2:.1f}%</span>
                </div>
                <div class="phone-metric-card {res['card_cls']}">
                    <div>
                        <div style="font-weight:700;">مستوى المستشعر</div>
                        <div style="font-size:0.72rem; color:#cbd5e1 !important;">مؤشر جودة الإشارة (SQI)</div>
                    </div>
                    <span class="phone-val-tag">{sqi:.2f}</span>
                </div>
                <div class="phone-metric-card {res['card_cls']}">
                    <div>
                        <div style="font-weight:700;">تحليل أثر حركي</div>
                        <div style="font-size:0.72rem; color:#cbd5e1 !important;">النبض {hr:.0f} • الضغط {sbp:.0f}</div>
                    </div>
                    <span class="phone-val-tag">{res['term']}</span>
                </div>
                <div class="phone-metric-card {res['card_cls']}">
                    <div>
                        <div style="font-weight:700;">مؤشر الحركة</div>
                        <div style="font-size:0.72rem; color:#cbd5e1 !important;">رصد حركة المريض أثناء القياس</div>
                    </div>
                    <span class="phone-val-tag">{'نعم' if motion else 'لا'}</span>
                </div>
                <div class="phone-just-summary">
                    <div style="font-weight:800; color:#93c5fd !important; margin-bottom:4px;">
                        مقتطف التبرير (Justification Summary)
                    </div>
                    <div>{res['summary']}</div>
                    <div style="margin-top:6px; padding-top:6px; border-top:1px solid rgba(148,163,184,0.2); font-size:0.73rem; color:#fde68a !important;">
                        📌 {st.session_state.ack_text}
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
        if st.button("✓ تأكيد استلام التنبيه (Acknowledge)", use_container_width=True, type="primary"):
            st.session_state.ack_text = f"تم تأكيد الاستلام ({datetime.now().strftime('%H:%M:%S')})"
            st.rerun()

        report_payload = make_report_text(
            doctor_name, spo2, hr, sbp, sqi, motion, res, st.session_state.ack_text
        )
        st.download_button(
            label="📥 تحميل تقرير الحالة والقرار",
            data=report_payload.encode("utf-8"),
            file_name="icu_guard_case_report.txt",
            mime="text/plain",
            use_container_width=True,
        )

    st.markdown('<div class="ui-card">', unsafe_allow_html=True)
    st.markdown('<div class="ui-card-title">📈 التحليل الزمني وترابط المؤشرات الحيوية</div>', unsafe_allow_html=True)
    st.line_chart(
        hist_df.set_index("اللحظة")[["تشبع الأكسجين SpO2 (%)", "معدل النبض HR"]],
        height=210,
    )
    st.markdown('</div>', unsafe_allow_html=True)

    if st.session_state.events_log:
        st.markdown('<div class="ui-card">', unsafe_allow_html=True)
        st.markdown('<div class="ui-card-title">🗂️ سجل الأحداث المحفوظة</div>', unsafe_allow_html=True)
        st.dataframe(pd.DataFrame(st.session_state.events_log), use_container_width=True, hide_index=True)
        st.markdown('</div>', unsafe_allow_html=True)
