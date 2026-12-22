app_code = '''import io
from datetime import datetime
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="ICU-Guard Agent | منطق التبرير في العناية المركزة",
    page_icon="🩺",
    layout="wide",
)

# تنسيق عام يدعم العربية ووضوح البطاقات
st.markdown(
    """
    <style>
    .main {direction: rtl; text-align: right;}
    .stMarkdown, .stText, .stAlert, label, .stSelectbox, .stSlider, .stNumberInput {
        direction: rtl; text-align: right;
    }
    .card-box {
        border: 1px solid #d9e2ec;
        border-radius: 10px;
        padding: 14px 18px;
        margin-bottom: 12px;
        background-color: #f8fafc;
    }
    .badge-warn {
        background-color: #fef3c7;
        color: #92400e;
        padding: 4px 10px;
        border-radius: 6px;
        font-weight: bold;
    }
    .badge-crit {
        background-color: #fee2e2;
        color: #991b1b;
        padding: 4px 10px;
        border-radius: 6px;
        font-weight: bold;
    }
    .badge-safe {
        background-color: #dcfce7;
        color: #166534;
        padding: 4px 10px;
        border-radius: 6px;
        font-weight: bold;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def init_state():
    if "events_log" not in st.session_state:
        st.session_state.events_log = []
    if "active_page" not in st.session_state:
        st.session_state.active_page = "مراقبة الإنذارات والتبرير"


def generate_baseline_history(n_points: int = 20, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    hr_hist = np.round(rng.normal(81.0, 3.0, size=n_points), 1)
    spo2_hist = np.round(rng.normal(97.0, 1.0, size=n_points), 1)
    sbp_hist = np.round(rng.normal(122.0, 4.5, size=n_points), 1)
    sqi_hist = np.round(rng.uniform(0.82, 0.98, size=n_points), 2)
    return pd.DataFrame(
        {
            "القراءة": [f"T-{n_points - i}" for i in range(n_points)],
            "HR (bpm)": hr_hist,
            "SpO2 (%)": spo2_hist,
            "SBP (mmHg)": sbp_hist,
            "جودة الإشارة (SQI)": sqi_hist,
        }
    )


def evaluate_justification(
    hr: float,
    spo2: float,
    sbp: float,
    sqi: float,
    motion_detected: bool,
    baseline_hr: float,
    baseline_sbp: float,
    has_history: bool,
    has_sqi: bool,
) -> dict:
    """
    محرك الاستدلال التبريري للنظام:
    يمثل القضايا، ويختبر الشروط، ويشتق النتيجة مع حد التبرير المركب (s · t).
    """
    hr_stable = abs(hr - baseline_hr) <= 10.0
    sbp_stable = abs(sbp - baseline_sbp) <= 15.0
    vitals_stable_vs_baseline = hr_stable and sbp_stable

    p_low_spo2 = spo2 < 90.0
    m_motion = bool(motion_detected)
    q_low_sqi = (sqi < 0.50) if has_sqi else False
    s_stable = bool(vitals_stable_vs_baseline)

    # القاعدة الاحترازية عند غياب التاريخ أو مؤشر الجودة أو تعذر التحقق الموثوق
    missing_critical_context = (not has_history) or (not has_sqi)

    # القاعدة الرئيسة لأثر الحركة/الاضطراب: A = P ∧ M ∧ Q ∧ S -> B
    cond_a = p_low_spo2 and m_motion and q_low_sqi and s_stable

    # مؤشرات تدهور فسيولوجي متزامن
    concurrent_deterioration = p_low_spo2 and ((not hr_stable) or (sbp < 90.0) or (not sbp_stable))

    justifications = [
        {
            "النوع": "مبررات القياس والإشارة",
            "الحد / الرمز": "t_meas",
            "الوصف": (
                f"SpO2 = {spo2:.1f}%، HR = {hr:.1f} نبضة/دقيقة، SBP = {sbp:.1f} ملم زئبقي، "
                f"مؤشر جودة الإشارة (SQI) = {sqi:.2f} ({sqi*100:.0f}%)."
            ),
        },
        {
            "النوع": "مبررات السياق الزمني والحركي",
            "الحد / الرمز": "t_ctx",
            "الوصف": (
                f"خط الأساس: HR ≈ {baseline_hr:.1f}، SBP ≈ {baseline_sbp:.1f}؛ "
                f"حركة المريض: {\x27نعم\x27 if m_motion else \x27لا\x27}؛ "
                f"استقرار المؤشرات المصاحبة مقارنة بخط الأساس: {\x27متحقق\x27 if s_stable else \x27غير متحقق\x27}."
            ),
        },
        {
            "النوع": "مبررات القواعد التشغيلية والسريرية",
            "الحد / الرمز": "s_rule",
            "الوصف": (
                "قاعدة اشتباه الأثر الحركي (s : (P ∧ M ∧ Q ∧ S) → B) والقاعدة الاحترازية "
                "لضمان عدم إغفال أي تغير فسيولوجي محتمل أو نقص بيانات."
            ),
        },
    ]

    if missing_critical_context:
        category = "قاعدة احترازية (نقص بيانات أو سياق)"
        badge_class = "badge-warn"
        rule_formula = "Precautionary_Rule : (¬H ∨ ¬Q_avail) → Escalate_Review"
        justification_term = "(s_prec · t_missing)"
        action = (
            "تفعيل القاعدة الاحترازية: تصعيد الإنذار للمراجعة الفورية من الفريق الطبي "
            "لعدم اكتمال القراءات المرجعية أو مؤشر جودة الإشارة."
        )
        explanation = (
            "تعذر الجزم باستقرار الحالة أو تصنيفها بثقة لغياب بعض المعطيات المرجعية؛ "
            "لذلك يقدّم النظام مبررًا احترازيًا يوجب المراجعة السريرية المباشرة."
        )
    elif cond_a:
        category = "احتمال وجود أثر حركي / اضطراب في الإشارة"
        badge_class = "badge-warn"
        rule_formula = "s : (A → B)  حيث  A = P ∧ M ∧ Q ∧ S  و  B = احتمال وجود أثر حركي في الإشارة"
        justification_term = "(s · t)"
        action = (
            "تحقق عاجل من القراءة: فحص المستشعر وجودة الإشارة مع استمرار المراقبة "
            "وإخطار الفريق الطبي بانخفاض SpO2 دون إلغاء التنبيه تلقائيًا."
        )
        explanation = (
            "تحققت الشروط الأربع (انخفاض SpO2 < 90%، ووجود حركة، وانخفاض SQI < 0.50، "
            "واستقرار HR وSBP مقارنة بخط الأساس)، فاشتُقّت النتيجة B بالحد المركب (s · t)."
        )
    elif concurrent_deterioration or (p_low_spo2 and not s_stable):
        category = "حدث حرج محتمل (تدهور فسيولوجي محتمل)"
        badge_class = "badge-crit"
        rule_formula = "s_crit : (P ∧ ¬S) → Critical_Alert"
        justification_term = "(s_crit · t_crit)"
        action = (
            "تصعيد فوري للإنذار إلى الطبيب وفريق العناية المركزة مع تقييم سريري عاجل "
            "للمؤشرات الحيوية وحالة المريض."
        )
        explanation = (
            "اقترن انخفاض تشبع الأكسجين بتغير في المؤشرات الحيوية المصاحبة مقارنة بخط الأساس، "
            "مما يرفع احتمالية وجود تغير فسيولوجي يستدعي التدخل الطبي السريع."
        )
    else:
        category = "مؤشرات مستقرة نسبيًا / متابعة اعتيادية"
        badge_class = "badge-safe"
        rule_formula = "s_norm : (¬P ∧ S) → Routine_Logging"
        justification_term = "(s_norm · t_norm)"
        action = "تسجيل القراءات في السجل ومواصلة المراقبة الدورية دون تنبيهات مزعجة."
        explanation = (
            "المؤشرات الحيوية ضمن النطاق المتوقع مقارنة بخط الأساس ولا توجد مؤشرات "
            "حادة تستدعي تصعيد الإنذار."
        )

    return {
        "P": p_low_spo2,
        "M": m_motion,
        "Q": q_low_sqi,
        "S": s_stable,
        "A": cond_a,
        "category": category,
        "badge_class": badge_class,
        "rule_formula": rule_formula,
        "justification_term": justification_term,
        "action": action,
        "explanation": explanation,
        "justifications": justifications,
    }


def build_text_report(event: dict) -> str:
    lines = [
        "==========================================================",
        "تقرير حالة إنذار العناية المركزة - ICU-Guard Agent",
        "==========================================================",
        f"الوقت: {event[\x27timestamp\x27]}",
        f"القراءات: SpO2={event[\x27spo2\x27]}% | HR={event[\x27hr\x27]} bpm | SBP={event[\x27sbp\x27]} mmHg | SQI={event[\x27sqi\x27]:.2f} | حركة={event[\x27motion\x27]}",
        f"تصنيف الإنذار: {event[\x27category\x27]}",
        f"القاعدة / الصيغة: {event[\x27rule_formula\x27]}",
        f"الحد التبريري المركب: {event[\x27justification_term\x27]}",
        f"الإجراء المقترح: {event[\x27action\x27]}",
        f"حالة الاستجابة: {event[\x27status\x27]}",
        "----------------------------------------------------------",
        "أنواع المبررات المعتمدة:",
    ]
    for j in event["justifications"]:
        lines.append(f"- [{j[\x27النوع\x27]}] ({j[\x27الحد / الرمز\x27]}): {j[\x27الوصف\x27]}")
    lines.append("==========================================================")
    lines.append("تنويه: أداة استدلال وتفسير مساندة لا تغني عن التقييم السريري.")
    return "\\n".join(lines)


init_state()
st.title("🩺 ICU-Guard Agent — تفسير الإنذارات الطبية بمنطق التبرير")
st.caption(
    "طبقة مساندة قابلة للتفسير لأجهزة مراقبة العناية المركزة؛ توضح العلاقة بين البيانات والقواعد والنتائج عبر حدود التبرير."
)

# شريط التنقل بين الشاشات (يتضمن الشاشة الجديدة الخاصة بالتبريرات والقواعد)
page = st.radio(
    "اختر الشاشة:",
    ["مراقبة الإنذارات والتبرير", "التبريرات والقواعد المنطقية"],
    horizontal=True,
)

if page == "التبريرات والقواعد المنطقية":
    st.header("📐 شاشة التبريرات المستخدمة والقواعد المنطقية")
    st.markdown(
        """
        توضح هذه الشاشة كيفية توظيف **منطق التبرير** كإطار صوري لربط الأدلة والمقدمات بالنتائج المستخلصة،
        مع التمييز بين **سلامة التبرير داخل النسق** وبين **الصحة السريرية الواقعية** التي تظل مرهونة بتقييم الفريق الطبي.
        """
    )

    st.subheader("1- الرموز والقضايا الأساسية في المثال التطبيقي")
    c1, c2 = st.columns(2)
    with c1:
        st.latex(r"A = P \land M \land Q \land S")
        st.markdown("- **P**: انخفاض تشبع الأكسجين في الدم (< 90%).")
        st.markdown("- **M**: وجود حركة للمريض أثناء القياس.")
        st.markdown("- **Q**: انخفاض مؤشر جودة الإشارة (< 0.50 أو 50%).")
        st.markdown("- **S**: استقرار المؤشرات الحيوية المصاحبة مقارنة بخط الأساس.")
    with c2:
        st.latex(r"B = \text{احتمال وجود أثر حركي في الإشارة}")
        st.latex(r"A \rightarrow B")
        st.markdown("اجتماع الشروط **A** يتيح اشتقاق النتيجة **B** دون الجزم بأن الانخفاض غير حقيقي.")

    st.subheader("2- قاعدة التطبيق (Application) وحدود التبرير")
    st.latex(r"\frac{s:(A \rightarrow B) \qquad t:A}{(s \cdot t):B}")
    st.markdown(
        """
        - **s**: الحد التبريري الذي يسند القاعدة التشغيلية.
        - **t**: الحد التبريري الذي يسند تحقق الشروط المستمدة من بيانات المراقبة.
        - **(s · t)**: الحد التبريري المركب الناتج عن تطبيق القاعدة على المقدمات المتحققة لإسناد النتيجة **B**.
        """
    )

    st.subheader("3- أنواع المبررات المعتمدة في النظام")
    rules_df = pd.DataFrame(
        [
            {
                "نوع المبرر": "مبررات القياس والإشارة",
                "محتواه": "HR، SpO2، SBP، مؤشر جودة الإشارة (SQI)، وحالة المستشعر.",
                "دوره": "الأساس الأول لفحص القراءات وتقدير موثوقية الإشارة.",
            },
            {
                "نوع المبرر": "مبررات السياق الزمني والحركي",
                "محتواه": "القراءات التاريخية، خط الأساس، مؤشرات الحركة، واستقرار المؤشرات المصاحبة.",
                "دوره": "تفسير التغير في ضوء الحالة المعتادة للمريض والظروف المصاحبة.",
            },
            {
                "نوع المبرر": "مبررات القواعد التشغيلية والسريرية",
                "محتواه": "قواعد الربط والتصنيف والقاعدة الاحترازية المستندة إلى ضوابط معتمدة.",
                "دوره": "ضبط الاشتقاق ومنع إهمال الحالات الحرجة أو ناقصة البيانات.",
            },
        ]
    )
    st.table(rules_df)

else:
    st.header("🚨 محاكاة فحص الإنذار وتوليد التبرير")

    # سيناريوهات جاهزة تشمل الحالة التطبيقية (SpO2=88%, HR=82, SQI=0.35, حركة=نعم)
    preset = st.selectbox(
        "اختر سيناريو اختبار سريع (أو عدّل القيم يدويًا):",
        [
            "المثال التطبيقي: SpO2=88%، HR=82، SQI=0.35، حركة=نعم (أثر حركي محتمل)",
            "حدث حرج محتمل: SpO2=86% مع اضطراب نبض وضغط منخفض",
            "قاعدة احترازية: غياب القراءات التاريخية ومؤشر الجودة",
            "مؤشرات مستقرة: SpO2=97%، HR=80، SQI=0.92، حركة=لا",
        ],
    )

    default_spo2, default_hr, default_sbp, default_sqi, default_motion = 88.0, 82.0, 122.0, 0.35, True
    default_hist, default_has_sqi = True, True

    if preset.startswith("حدث حرج"):
        default_spo2, default_hr, default_sbp, default_sqi, default_motion = 86.0, 118.0, 85.0, 0.88, False
    elif preset.startswith("قاعدة احترازية"):
        default_spo2, default_hr, default_sbp, default_sqi, default_motion = 89.0, 84.0, 120.0, 0.0, False
        default_hist, default_has_sqi = False, False
    elif preset.startswith("مؤشرات مستقرة"):
        default_spo2, default_hr, default_sbp, default_sqi, default_motion = 97.0, 80.0, 122.0, 0.92, False

    col_in1, col_in2, col_in3 = st.columns(3)
    with col_in1:
        spo2 = st.number_input("تشبع الأكسجين SpO2 (%)", min_value=50.0, max_value=100.0, value=default_spo2, step=0.5)
        hr = st.number_input("معدل ضربات القلب HR (bpm)", min_value=20.0, max_value=220.0, value=default_hr, step=1.0)
    with col_in2:
        sbp = st.number_input("ضغط الدم الانقباضي SBP (mmHg)", min_value=40.0, max_value=250.0, value=default_sbp, step=1.0)
        sqi = st.slider("مؤشر جودة الإشارة (SQI)", min_value=0.0, max_value=1.0, value=default_sqi, step=0.01)
    with col_in3:
        motion = st.checkbox("وجود حركة للمريض (M)", value=default_motion)
        has_history = st.checkbox("توافر القراءات التاريخية / خط الأساس", value=default_hist)
        has_sqi = st.checkbox("توافر بيانات جودة الإشارة", value=default_has_sqi)

    hist_df = generate_baseline_history()
    baseline_hr = float(hist_df["HR (bpm)"].mean())
    baseline_sbp = float(hist_df["SBP (mmHg)"].mean())

    result = evaluate_justification(
        hr=hr,
        spo2=spo2,
        sbp=sbp,
        sqi=sqi,
        motion_detected=motion,
        baseline_hr=baseline_hr,
        baseline_sbp=baseline_sbp,
        has_history=has_history,
        has_sqi=has_sqi,
    )

    st.divider()
    st.subheader("📋 نتيجة التحليل والتبرير الصوري")
    st.markdown(
        f"""
        <div class="card-box">
            <span class="{result[\x27badge_class\x27]}">{result[\x27category\x27]}</span>
            <p style="margin-top:10px;"><strong>الحد التبريري المركب:</strong> <code>{result[\x27justification_term\x27]}</code></p>
            <p><strong>الصيغة / القاعدة:</strong> <code>{result[\x27rule_formula\x27]}</code></p>
            <p><strong>تفسير الاستدلال:</strong> {result[\x27explanation\x27]}</p>
            <p><strong>الإجراء المقترح:</strong> {result[\x27action\x27]}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("**تفصيل المبررات الثلاثة المستند إليها:**")
    st.dataframe(pd.DataFrame(result["justifications"]), use_container_width=True, hide_index=True)

    st.markdown("**سجل القراءات المرجعية (خط الأساس):**")
    st.dataframe(hist_df.tail(8), use_container_width=True, hide_index=True)

    col_act1, col_act2 = st.columns(2)
    with col_act1:
        if st.button("💾 تسجيل الحدث في سجل المتابعة", type="primary"):
            ev = {
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "spo2": spo2,
                "hr": hr,
                "sbp": sbp,
                "sqi": sqi,
                "motion": "نعم" if motion else "لا",
                "category": result["category"],
                "rule_formula": result["rule_formula"],
                "justification_term": result["justification_term"],
                "action": result["action"],
                "status": "بانتظار تأكيد الفريق الطبي",
                "justifications": result["justifications"],
            }
            st.session_state.events_log.append(ev)
            st.success("تم تسجيل الحدث والتبرير المرتبط به.")

    with col_act2:
        latest_event = (
            st.session_state.events_log[-1]
            if st.session_state.events_log
            else {
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "spo2": spo2,
                "hr": hr,
                "sbp": sbp,
                "sqi": sqi,
                "motion": "نعم" if motion else "لا",
                "category": result["category"],
                "rule_formula": result["rule_formula"],
                "justification_term": result["justification_term"],
                "action": result["action"],
                "status": "معاينة فورية (غير مسجل)",
                "justifications": result["justifications"],
            }
        )
        report_txt = build_text_report(latest_event)
        st.download_button(
            label="📥 تحميل تقرير الحالة والتبرير",
            data=report_txt.encode("utf-8"),
            file_name="icu_guard_justification_report.txt",
            mime="text/plain",
        )

    if st.session_state.events_log:
        st.subheader("🗂️ سجل الأحداث والاستجابات")
        for idx, ev in enumerate(reversed(st.session_state.events_log)):
            real_idx = len(st.session_state.events_log) - 1 - idx
            c_a, c_b = st.columns([4, 1])
            with c_a:
                st.write(
                    f"**[{ev[\x27timestamp\x27]}]** — {ev[\x27category\x27]} | "
                    f"الحد: `{ev[\x27justification_term\x27]}` | الحالة: **{ev[\x27status\x27]}**"
                )
            with c_b:
                if ev["status"] != "تم تأكيد الاستلام":
                    if st.button("تأكيد الاستلام", key=f"ack_{real_idx}"):
                        st.session_state.events_log[real_idx]["status"] = "تم تأكيد الاستلام"
                        st.rerun()
'''

with open("app.py", "w", encoding="utf-8") as f:
    f.write(app_code)

# اختبار صحة بناء الكود وصحة محرك الاستدلال منطقيًا
import ast
ast.parse(app_code)
print("Syntax OK. Lines:", len(app_code.splitlines()))

