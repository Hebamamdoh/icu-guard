from datetime import datetime
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="حارس العناية الذكي | ICU-Guard Agent",
    page_icon="🩺",
    layout="wide",
)

st.markdown(
    """
    <style>
    .main {direction: rtl; text-align: right;}
    .stMarkdown, .stText, .stAlert, label, .stSelectbox, .stSlider, .stNumberInput, .stRadio {
        direction: rtl; text-align: right;
    }
    .panel-card {
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 16px 20px;
        margin-bottom: 14px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    }
    .phone-frame {
        background: linear-gradient(180deg, #111827 0%, #1f2937 100%);
        color: #f9fafb;
        border-radius: 26px;
        padding: 18px 14px;
        border: 3px solid #374151;
        box-shadow: 0 8px 20px rgba(0,0,0,0.14);
        max-width: 340px;
        margin: 0 auto;
    }
    .phone-notch {
        width: 90px;
        height: 14px;
        background-color: #030712;
        border-radius: 10px;
        margin: 0 auto 14px auto;
    }
    .phone-item {
        background-color: #27303f;
        border-right: 4px solid #f59e0b;
        border-radius: 8px;
        padding: 8px 10px;
        margin-bottom: 8px;
        font-size: 0.85rem;
    }
    .phone-item-crit {
        background-color: #3b191d;
        border-right: 4px solid #ef4444;
        border-radius: 8px;
        padding: 8px 10px;
        margin-bottom: 8px;
        font-size: 0.85rem;
    }
    .phone-item-ok {
        background-color: #163026;
        border-right: 4px solid #10b981;
        border-radius: 8px;
        padding: 8px 10px;
        margin-bottom: 8px;
        font-size: 0.85rem;
    }
    .just-box {
        background-color: #f8fafc;
        border: 1px solid #cbd5e1;
        border-right: 5px solid #2563eb;
        border-radius: 10px;
        padding: 14px 18px;
        margin-top: 10px;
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
        phone_style = "phone-item"
        formula = "Precautionary : (¬H ∨ ¬Q_avail) → Escalate_Review"
        term = "(s_prec · t_missing)"
        action = "تصعيد الإنذار للمراجعة السريرية الفورية لعدم اكتمال السياق أو مؤشر جودة الإشارة."
        reason = "تعذر التحقق الكامل من السياق أو جودة الإشارة؛ فُعّلت القاعدة الاحترازية دون افتراض الاستقرار."
    elif cond_a:
        status_label = "أثر حركي / اضطراب إشارة محتمل"
        phone_style = "phone-item"
        formula = "s : (A → B)   |   A = P ∧ M ∧ Q ∧ S"
        term = "(s · t)"
        action = "تحقق عاجل من القراءة وفحص المستشعر وجودة الإشارة مع استمرار المراقبة وإخطار الفريق الطبي."
        reason = (
            f"انخفض SpO2 إلى {spo2:.1f}% مع وجود حركة ({'نعم' if motion else 'لا'}) "
            f"وجودة إشارة ({sqi:.2f}) واستقرار HR ({hr:.0f}) وSBP ({sbp:.0f}) مقارنة بخط الأساس."
        )
    elif p_low_spo2 and (not s_stable or sbp < 90.0):
        status_label = "حدث حرج محتمل — تصعيد فوري"
        phone_style = "phone-item-crit"
        formula = "s_crit : (P ∧ ¬S) → Critical_Alert"
        term = "(s_crit · t_crit)"
        action = "تصعيد فوري للإنذار إلى الطبيب وفريق العناية المركزة لتقييم الحالة سريريًا."
        reason = "اقترن انخفاض تشبع الأكسجين بتغير في المؤشرات الحيوية المصاحبة مقارنة بخط الأساس."
    else:
        status_label = "مؤشرات مستقرة نسبيًا"
        phone_style = "phone-item-ok"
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
        "phone_style": phone_style,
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

st.markdown("## 🩺 حارس العناية الذكي | ICU-Guard Agent")
st.caption("مراقبة العناية المركزة (سرير 04 - ICU) وتفسير الإنذارات بمنطق التبرير (Explainable Justification)")

view = st.radio(
    "اختر العرض:",
    ["لوحة المراقبة والتبرير (مع شاشة الهاتف)", "شاشة التبريرات والقواعد المنطقية"],
    horizontal=True,
)

if view == "شاشة التبريرات والقواعد المنطقية":
    st.markdown("### 📐 التبريرات المستخدمة والقواعد المنطقية في النظام")
    st.markdown(
        "يُستخدم **منطق التبرير** لربط الأدلة والمقدمات بالنتائج المستخلصة مع إتاحة مراجعة خطوات الاستدلال، "
        "مع بقاء التقييم السريري المرجع النهائي في غرفة العناية المركزة."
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
        st.markdown(
            "يمثّل **s** مبرر القاعدة، و**t** مبرر تحقق الشروط، و**(s · t)** الحد التبريري المركب للنتيجة **B**."
        )

    st.markdown("#### 3- تصنيف أنواع المبررات الثلاثة")
    df_types = pd.DataFrame(
        [
            {
                "النوع": "مبررات القياس والإشارة",
                "العناصر": "SpO2، HR، SBP، مؤشر جودة الإشارة (SQI)، حالة المستشعر",
                "الوظيفة": "تقدير القراءات الفورية وموثوقية الإشارة",
            },
            {
                "النوع": "مبررات السياق الزمني والحركي",
                "العناصر": "القراءات التاريخية، خط الأساس، حركة المريض، استقرار المؤشرات",
                "الوظيفة": "مقارنة الحالة الحالية بالسياق المعتاد للمريض",
            },
            {
                "النوع": "مبررات القواعد التشغيلية والسريرية",
                "العناصر": "قواعد الربط، القاعدة الاحترازية، بروتوكولات التصعيد",
                "الوظيفة": "ضبط الاستدلال ومنع إغفال نقص البيانات أو الحالات الحرجة",
            },
        ]
    )
    st.table(df_types)

else:
    preset = st.selectbox(
        "سيناريو سريع:",
        [
            "المثال التطبيقي: SpO2=88%، HR=82، SBP=122، SQI=0.35، حركة=نعم",
            "حدث حرج محتمل: SpO2=86%، HR=118، SBP=85، SQI=0.88",
            "قاعدة احترازية: غياب السياق التاريخي وجودة الإشارة",
            "استقرار طبيعي: SpO2=97%، HR=80، SBP=122، SQI=0.92",
        ],
    )

    d_spo2, d_hr, d_sbp, d_sqi, d_motion = 88.0, 82.0, 122.0, 0.35, True
    d_hist, d_has_sqi = True, True
    if preset.startswith("حدث حرج"):
        d_spo2, d_hr, d_sbp, d_sqi, d_motion = 86.0, 118.0, 85.0, 0.88, False
    elif preset.startswith("قاعدة احترازية"):
        d_spo2, d_hr, d_sbp, d_sqi, d_motion = 89.0, 84.0, 120.0, 0.0, False
        d_hist, d_has_sqi = False, False
    elif preset.startswith("استقرار طبيعي"):
        d_spo2, d_hr, d_sbp, d_sqi, d_motion = 97.0, 80.0, 122.0, 0.92, False

    col_left, col_phone = st.columns([2.2, 1.0])

    with col_left:
        st.markdown("#### 🖥️ محطة مراقبة المريض (سرير 04 - ICU)")
        s1, s2 = st.columns(2)
        with s1:
            spo2 = st.slider("تشبع الأكسجين SpO2 (%)", 50.0, 100.0, d_spo2, 0.5)
            hr = st.slider("معدل النبض HR (bpm)", 30.0, 200.0, d_hr, 1.0)
            sbp = st.slider("ضغط الدم الانقباضي SBP (mmHg)", 50.0, 240.0, d_sbp, 1.0)
        with s2:
            sqi = st.slider("مؤشر جودة الإشارة (SQI)", 0.0, 1.0, d_sqi, 0.01)
            motion = st.checkbox("وجود حركة للمريض (اضطراب حركي)", value=d_motion)
            has_history = st.checkbox("توافر خط الأساس / القراءات السابقة", value=d_hist)
            has_sqi = st.checkbox("توافر مؤشر جودة الإشارة", value=d_has_sqi)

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
        st.markdown("#### 📱 تطبيق تنبيه الفريق الطبي")
        st.markdown(
            f"""
            <div class="phone-frame">
                <div class="phone-notch"></div>
                <div style="text-align:center; font-weight:bold; margin-bottom:10px; font-size:0.95rem;">
                    ICU-Guard Mobile Alert
                </div>
                <div class="{res['phone_style']}">
                    <div><strong>الحالة:</strong> {res['status_label']}</div>
                    <div><strong>SpO2:</strong> {spo2:.1f}% | <strong>HR:</strong> {hr:.0f} | <strong>SBP:</strong> {sbp:.0f}</div>
                    <div><strong>SQI:</strong> {sqi:.2f} | <strong>حركة:</strong> {'نعم' if motion else 'لا'}</div>
                </div>
                <div class="phone-item" style="border-right-color:#60a5fa;">
                    <div><strong>الحد التبريري:</strong> {res['term']}</div>
                    <div style="margin-top:4px;">{res['action']}</div>
                </div>
                <div style="text-align:center; font-size:0.75rem; color:#9ca3af; margin-top:8px;">
                    سرير 04 • {datetime.now().strftime("%H:%M")}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("### 🧠 شاشة مبررات القرار المنطقي (Explainable Justification)")
    st.markdown(
        f"""
        <div class="just-box">
            <div><strong>التصنيف:</strong> {res['status_label']}</div>
            <div style="margin-top:6px;"><strong>القاعدة والصيغة:</strong> <code>{res['formula']}</code> — <strong>الحد المركب:</strong> <code>{res['term']}</code></div>
            <div style="margin-top:6px;"><strong>تفسير المبرر:</strong> {res['reason']}</div>
            <div style="margin-top:6px;"><strong>الإجراء المقترح:</strong> {res['action']}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("**المبررات الثلاثة المستند إليها:**")
    st.dataframe(pd.DataFrame(res["justifications"]), use_container_width=True, hide_index=True)

    st.markdown("### 📈 التحليل الزمني وترابط المؤشرات الحيوية")
    st.line_chart(
        hist_df.set_index("اللحظة")[["تشبع الأكسجين SpO2 (%)", "معدل النبض HR (bpm)"]],
        height=220,
    )

    c_btn1, c_btn2 = st.columns(2)
    with c_btn1:
        if st.button("💾 حفظ الحالة في سجل الأحداث", type="primary"):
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
            st.success("تم حفظ الحالة والمبرر في السجل.")

    with c_btn2:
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
        )

    if st.session_state.events_log:
        st.markdown("### 🗂️ سجل الأحداث والاستجابات")
        for i, ev in enumerate(reversed(st.session_state.events_log)):
            real_i = len(st.session_state.events_log) - 1 - i
            col_a, col_b = st.columns([4, 1])
            with col_a:
                st.write(
                    f"**[{ev['time']}]** {ev['status_label']} | الحد: `{ev['term']}` | الحالة: **{ev['ack']}**"
                )
            with col_b:
                if ev["ack"] != "تم التأكيد":
                    if st.button("تأكيد الاستلام", key=f"confirm_{real_i}"):
                        st.session_state.events_log[real_i]["ack"] = "تم التأكيد"
                        st.rerun()
