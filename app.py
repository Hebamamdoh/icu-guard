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
        background-color: #eef2f7;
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
    div[data-testid="stSlider"] label,
    div[data-testid="stSlider"] p,
    div[data-testid="stCheckbox"] label,
    div[data-testid="stCheckbox"] p,
    div[data-testid="stTextInput"] label,
    div[data-testid="stTextInput"] p,
    div[data-testid="stRadio"] label,
    div[data-testid="stRadio"] p {
        direction: rtl !important;
        text-align: right !important;
        color: #0f172a !important;
        font-weight: 700 !important;
    }

    div.stButton > button,
    div.stDownloadButton > button {
        background-color: #1e293b !important;
        color: #ffffff !important;
        border: 1.5px solid #475569 !important;
        border-radius: 10px !important;
        font-weight: 800 !important;
        font-family: 'Cairo', sans-serif !important;
    }
    div.stButton > button *,
    div.stDownloadButton > button * {
        color: #ffffff !important;
    }
    div.stButton > button:hover,
    div.stDownloadButton > button:hover {
        background-color: #0f172a !important;
        color: #ffffff !important;
        border-color: #94a3b8 !important;
    }

    .preset-btn-stable div.stButton > button {
        background-color: #15803d !important;
        border-color: #16a34a !important;
        color: #ffffff !important;
    }
    .preset-btn-motion div.stButton > button {
        background-color: #b45309 !important;
        border-color: #d97706 !important;
        color: #ffffff !important;
    }
    .preset-btn-crit div.stButton > button {
        background-color: #b91c1c !important;
        border-color: #dc2626 !important;
        color: #ffffff !important;
    }

    .icu-header {
        background: linear-gradient(95deg, #0b2559 0%, #143d8d 55%, #1d4ed8 100%);
        color: #ffffff;
        border-radius: 12px;
        padding: 18px 24px;
        margin-bottom: 12px;
        box-shadow: 0 4px 14px rgba(11, 37, 89, 0.16);
    }
    .icu-header h1 {
        color: #ffffff;
        font-size: 1.55rem;
        font-weight: 800;
        margin: 0 0 4px 0;
    }
    .icu-header p {
        color: #e2e8f0;
        font-size: 0.9rem;
        margin: 0;
    }

    .preset-bar {
        background-color: #ffffff;
        border: 1px solid #cbd5e1;
        border-radius: 12px;
        padding: 10px 14px;
        margin-bottom: 12px;
    }

    .sec-card {
        background-color: #ffffff;
        border: 1px solid #cbd5e1;
        border-radius: 12px;
        padding: 16px 20px;
        margin-bottom: 14px;
        color: #0f172a;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
    }
    .sec-title {
        font-size: 1.05rem;
        font-weight: 800;
        color: #0f172a;
        margin-bottom: 12px;
        padding-bottom: 8px;
        border-bottom: 1px solid #e2e8f0;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 8px;
    }

    .icon-badge-light {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        background-color: #ffffff;
        color: #0f172a;
        border: 1.5px solid #cbd5e1;
        border-radius: 10px;
        padding: 4px 10px;
        font-size: 0.86rem;
        font-weight: 800;
        box-shadow: 0 1px 3px rgba(15, 23, 42, 0.08);
    }
    .icon-white-on-dark {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        background-color: #1e293b;
        color: #ffffff !important;
        border: 1.5px solid #64748b;
        border-radius: 8px;
        padding: 3px 10px;
        font-size: 0.8rem;
        font-weight: 800;
    }

    .summary-box {
        background-color: #f0fdf4;
        border: 1px solid #86efac;
        border-right: 5px solid #16a34a;
        border-radius: 10px;
        padding: 12px 14px;
        margin-bottom: 12px;
        color: #0f172a;
        font-size: 0.9rem;
        line-height: 1.7;
    }
    .summary-box .s-head {
        color: #15803d;
        font-weight: 800;
        margin-bottom: 4px;
    }

    .item-row {
        background-color: #f8fafc;
        border: 1px solid #cbd5e1;
        border-radius: 10px;
        padding: 10px 12px;
        margin-bottom: 8px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 10px;
        color: #0f172a;
        font-size: 0.86rem;
    }
    .item-row .i-title {
        font-weight: 800;
        color: #0f172a;
    }
    .item-row .i-sub {
        color: #334155;
        font-size: 0.8rem;
        margin-top: 2px;
    }

    .badge-amber {
        background-color: #b45309;
        color: #ffffff !important;
        border: 1px solid #d97706;
        border-radius: 999px;
        padding: 4px 12px;
        font-size: 0.78rem;
        font-weight: 800;
        white-space: nowrap;
    }
    .badge-red {
        background-color: #b91c1c;
        color: #ffffff !important;
        border: 1px solid #dc2626;
        border-radius: 999px;
        padding: 4px 12px;
        font-size: 0.78rem;
        font-weight: 800;
        white-space: nowrap;
    }
    .badge-green {
        background-color: #15803d;
        color: #ffffff !important;
        border: 1px solid #16a34a;
        border-radius: 999px;
        padding: 4px 12px;
        font-size: 0.78rem;
        font-weight: 800;
        white-space: nowrap;
    }

    .phone-box {
        background-color: #1e293b;
        border: 4px solid #e2e8f0;
        border-radius: 26px;
        padding: 14px 12px;
        color: #ffffff;
        box-shadow: 0 12px 28px rgba(15, 23, 42, 0.22);
    }
    .phone-top-bar {
        text-align: center;
        padding-bottom: 8px;
        margin-bottom: 10px;
        border-bottom: 1px solid #475569;
    }
    .phone-top-bar .p-app {
        color: #ffffff;
        font-weight: 800;
        font-size: 0.96rem;
    }
    .phone-top-bar .p-sub {
        color: #e2e8f0;
        font-size: 0.76rem;
        margin-top: 2px;
    }
    .phone-top-bar .p-doc {
        color: #bae6fd;
        font-size: 0.8rem;
        font-weight: 700;
        margin-top: 3px;
    }
    .phone-alert-banner {
        background-color: #0f172a;
        border: 1.5px solid #94a3b8;
        color: #ffffff !important;
        border-radius: 8px;
        padding: 8px 10px;
        text-align: center;
        font-size: 0.82rem;
        font-weight: 800;
        margin-bottom: 10px;
    }
    .phone-row {
        background-color: #f8fafc;
        border-right: 5px solid #f59e0b;
        border-radius: 8px;
        padding: 8px 10px;
        margin-bottom: 8px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 8px;
        color: #0f172a;
        font-size: 0.8rem;
    }
    .phone-row.crit {
        border-right-color: #ef4444;
    }
    .phone-row.ok {
        border-right-color: #16a34a;
    }
    .phone-row .r-label {
        color: #0f172a;
        font-weight: 800;
    }
    .phone-row .r-desc {
        color: #334155;
        font-size: 0.74rem;
    }
    .phone-row .r-val {
        background-color: #1e293b;
        color: #ffffff !important;
        border: 1px solid #475569;
        border-radius: 6px;
        padding: 2px 8px;
        font-weight: 800;
        font-size: 0.76rem;
        white-space: nowrap;
    }
    .phone-note-box {
        background-color: #ffffff;
        border: 1px solid #cbd5e1;
        border-radius: 10px;
        padding: 10px;
        margin-top: 8px;
        color: #0f172a;
        font-size: 0.78rem;
        line-height: 1.6;
    }
    .phone-note-box .n-title {
        color: #0b2559;
        font-weight: 800;
        margin-bottom: 4px;
    }
    .phone-note-box .n-ack {
        color: #ffffff !important;
        background-color: #15803d;
        border: 1px solid #16a34a;
        border-radius: 6px;
        padding: 6px 8px;
        font-weight: 800;
        margin-top: 6px;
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
    if "sim_spo2" not in st.session_state:
        st.session_state.sim_spo2 = 88.0
    if "sim_hr" not in st.session_state:
        st.session_state.sim_hr = 82.0
    if "sim_sbp" not in st.session_state:
        st.session_state.sim_sbp = 122.0
    if "sim_sqi" not in st.session_state:
        st.session_state.sim_sqi = 0.35
    if "sim_motion" not in st.session_state:
        st.session_state.sim_motion = True
    if "selected_preset" not in st.session_state:
        st.session_state.selected_preset = "motion"


def apply_preset(mode: str):
    st.session_state.selected_preset = mode
    if mode == "stable":
        st.session_state.sim_spo2 = 97.0
        st.session_state.sim_hr = 80.0
        st.session_state.sim_sbp = 122.0
        st.session_state.sim_sqi = 0.94
        st.session_state.sim_motion = False
    elif mode == "motion":
        st.session_state.sim_spo2 = 88.0
        st.session_state.sim_hr = 82.0
        st.session_state.sim_sbp = 122.0
        st.session_state.sim_sqi = 0.35
        st.session_state.sim_motion = True
    elif mode == "critical":
        st.session_state.sim_spo2 = 85.0
        st.session_state.sim_hr = 122.0
        st.session_state.sim_sbp = 84.0
        st.session_state.sim_sqi = 0.90
        st.session_state.sim_motion = False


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
        category = "اشتباه أثر حركي/ حركة مريض"
        pill_cls = "badge-amber"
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
        category = "حالة حرجة"
        pill_cls = "badge-red"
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
        pill_cls = "badge-green"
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
            "sub": f"مؤشر الحركة: {'نعم' if motion else 'لا'} | جودة الإشارة: {sqi:.2f}",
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
        f"القراءات: SpO2={spo2:.1f}% | HR={hr:.0f} bpm | SBP={sbp:.0f} mmHg | SQI={sqi:.2f} | مؤشر الحركة={'نعم' if motion else 'لا'}",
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
    <div class="icu-header">
        <h1><span class="icon-badge-light">🩺</span> حارس العناية الذكي | ICU-Guard Agent</h1>
        <p>منظومة ذكية لتفسير الإنذار السريري وتبرير القرارات الطبية وتقليل الإنذارات الكاذبة في غرف العناية المركزة</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown('<div class="preset-bar">', unsafe_allow_html=True)
p_c1, p_c2, p_c3, p_c4 = st.columns([1.15, 1.5, 1.05, 1.3])
with p_c1:
    st.markdown('<div class="preset-btn-stable">', unsafe_allow_html=True)
    if st.button("مؤشرات مستقرة", use_container_width=True, key="preset_stable_btn"):
        apply_preset("stable")
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)
with p_c2:
    st.markdown('<div class="preset-btn-motion">', unsafe_allow_html=True)
    if st.button("اشتباه أثر حركي/ حركة مريض", use_container_width=True, key="preset_motion_btn"):
        apply_preset("motion")
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)
with p_c3:
    st.markdown('<div class="preset-btn-crit">', unsafe_allow_html=True)
    if st.button("حالة حرجة", use_container_width=True, key="preset_crit_btn"):
        apply_preset("critical")
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)
with p_c4:
    st.markdown(
        "<div style='text-align:left; font-size:0.84rem; color:#0f172a; font-weight:800; padding-top:6px;'>"
        "<span class='icon-white-on-dark'>ICU</span> وحدة العناية المركزة • سرير 04</div>",
        unsafe_allow_html=True,
    )
st.markdown('</div>', unsafe_allow_html=True)

col_nav, col_sync, col_save = st.columns([2.2, 1.1, 1.2])
with col_nav:
    screen = st.radio(
        "اختر الشاشة:",
        ["لوحة المراقبة والتنبيه", "شاشة التبريرات والقواعد المنطقية", "دليل الرموز والمؤشرات"],
        horizontal=True,
        label_visibility="collapsed",
    )
with col_sync:
    if st.button("تحديث بيانات", use_container_width=True):
        st.session_state.last_sync = datetime.now().strftime("%H:%M:%S")
        st.toast(f"تم تحديث بيانات في {st.session_state.last_sync}")
with col_save:
    save_clicked = st.button("حفظ الاستجابات", use_container_width=True)

if screen == "دليل الرموز والمؤشرات":
    st.markdown('<div class="sec-card">', unsafe_allow_html=True)
    st.markdown('<div class="sec-title"><span><span class="icon-white-on-dark">دليل</span> دليل الرموز والمؤشرات في النظام</span></div>', unsafe_allow_html=True)
    st.markdown(
        "يوضح الجدول الآتي معنى كل رمز أو مؤشر مستخدم في لوحة المراقبة وشاشة التبريرات وهاتف الطبيب:"
    )
    guide_df = pd.DataFrame(
        [
            {"الرمز / الحالة": "مؤشرات مستقرة", "الدلالة": "القراءات ضمن المعدل المرجعي وخط الأساس دون إنذار حرج."},
            {"الرمز / الحالة": "اشتباه أثر حركي/ حركة مريض", "الدلالة": "انخفاض SpO2 مع حركة المريض أو ضعف جودة الإشارة واستقرار المؤشرات المصاحبة."},
            {"الرمز / الحالة": "حالة حرجة", "الدلالة": "انخفاض تشبع الأكسجين مقترنًا بتغير في النبض أو الضغط يستدعي تصعيدًا عاجلًا."},
            {"الرمز / الحالة": "مؤشر الحركة", "الدلالة": "رصد حركة المريض أو اضطراب المستشعر أثناء تسجيل القراءة."},
            {"الرمز / الحالة": "SpO2", "الدلالة": "نسبة تشبع الأكسجين في الدم (%)، والحد المرجعي الافتراضي فيها 90%."},
            {"الرمز / الحالة": "HR", "الدلالة": "معدل ضربات القلب مقاسًا بالنبضة في الدقيقة (bpm)."},
            {"الرمز / الحالة": "SBP", "الدلالة": "ضغط الدم الانقباضي مقاسًا بالمليمتر الزئبقي (mmHg)."},
            {"الرمز / الحالة": "SQI", "الدلالة": "مؤشر جودة الإشارة (Signal Quality Index) من 0.00 إلى 1.00."},
        ]
    )
    st.dataframe(guide_df, use_container_width=True, hide_index=True)
    st.markdown('</div>', unsafe_allow_html=True)

elif screen == "شاشة التبريرات والقواعد المنطقية":
    st.markdown('<div class="sec-card">', unsafe_allow_html=True)
    st.markdown('<div class="sec-title"><span><span class="icon-white-on-dark">منطق</span> التبريرات المستخدمة والقواعد المنطقية في النظام</span></div>', unsafe_allow_html=True)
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

    st.markdown('<div class="sec-card">', unsafe_allow_html=True)
    st.markdown('<div class="sec-title"><span><span class="icon-white-on-dark">أنواع</span> أنواع المبررات الثلاثة المعتمدة</span></div>', unsafe_allow_html=True)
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
        st.markdown('<div class="sec-card">', unsafe_allow_html=True)
        st.markdown('<div class="sec-title"><span><span class="icon-white-on-dark">ICU-04</span> محطة مراقبة المريض (سرير 04 - ICU)</span></div>', unsafe_allow_html=True)

        doctor_name = st.text_input("الطبيب المناوب:", value="د. أحمد منصور — أخصائي العناية المركزة")

        r1, r2 = st.columns(2)
        with r1:
            spo2 = st.slider(
                "تشبع الأكسجين SpO2 (%)",
                50.0,
                100.0,
                float(st.session_state.sim_spo2),
                0.5,
                key="main_spo2",
            )
            hr = st.slider(
                "معدل النبض HR (نبضة/دقيقة)",
                30.0,
                200.0,
                float(st.session_state.sim_hr),
                1.0,
                key="main_hr",
            )
            sqi = st.slider(
                "مؤشر جودة الإشارة (SQI)",
                0.0,
                1.0,
                float(st.session_state.sim_sqi),
                0.01,
                key="main_sqi",
            )
        with r2:
            target_spo2 = st.slider("الحد المستهدف لتشبع الأكسجين (%)", 80.0, 98.0, 90.0, 1.0)
            sbp = st.slider(
                "ضغط الدم الانقباضي SBP (ملم زئبقي)",
                50.0,
                240.0,
                float(st.session_state.sim_sbp),
                1.0,
                key="main_sbp",
            )
            motion = st.checkbox(
                "مؤشر الحركة",
                value=bool(st.session_state.sim_motion),
                key="main_motion",
            )
            st.caption("مؤشر الحركة: محاكاة حركة المريض أو اضطراب المستشعر أثناء القياس")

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
                    "مؤشر الحركة": "نعم" if motion else "لا",
                    "category": res["category"],
                    "term": res["term"],
                    "ack": st.session_state.ack_text,
                }
            )
            st.success("تم حفظ الاستجابة والحالة والمبرر في سجل الأحداث.")

        st.markdown('<div class="sec-card">', unsafe_allow_html=True)
        st.markdown(
            f"""
            <div class="sec-title">
                <span><span class="icon-white-on-dark">تبرير</span> شاشة مبررات القرار المنطقي (Explainable Justification)</span>
                <span class="{res['pill_cls']}">{res['category']}</span>
            </div>
            <div class="summary-box">
                <div class="s-head">الخلاصة التبريرية للقرار:</div>
                <div>{res['summary']}</div>
                <div style="margin-top:6px; font-size:0.84rem; color:#0f172a;">
                    <b>القاعدة:</b> <code>{res['formula']}</code> &nbsp;|&nbsp; <b>الحد التبريري المركب:</b> <code>{res['term']}</code>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        for ev in res["evidences"]:
            badge_cls = "badge-amber" if ev["ok"] else "badge-green"
            st.markdown(
                f"""
                <div class="item-row">
                    <div>
                        <div class="i-title">{ev['title']}</div>
                        <div class="i-sub">{ev['sub']}</div>
                    </div>
                    <span class="{badge_cls}">{ev['badge']}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown(
            f"""
            <div class="item-row" style="background-color:#eff6ff; border-color:#93c5fd;">
                <div style="font-size:0.84rem; color:#1e3a8a; font-weight:700;">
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
            <div class="phone-box">
                <div class="phone-top-bar">
                    <div class="p-app"><span class="icon-white-on-dark">هاتف</span> تطبيق الطبيب المناوب</div>
                    <div class="p-sub">تنبيهات وحدة العناية المركزة (سرير 04)</div>
                    <div class="p-doc">{doctor_name}</div>
                </div>
                <div class="phone-alert-banner">
                    <span class="icon-white-on-dark">تنبيه</span> {res['category']}
                </div>
                <div class="phone-row {res['card_cls']}">
                    <div>
                        <div class="r-label">تشبع الأكسجين</div>
                        <div class="r-desc">الحد المستهدف {target_spo2:.0f}%</div>
                    </div>
                    <span class="r-val">{spo2:.1f}%</span>
                </div>
                <div class="phone-row {res['card_cls']}">
                    <div>
                        <div class="r-label">مستوى المستشعر</div>
                        <div class="r-desc">مؤشر جودة الإشارة (SQI)</div>
                    </div>
                    <span class="r-val">{sqi:.2f}</span>
                </div>
                <div class="phone-row {res['card_cls']}">
                    <div>
                        <div class="r-label">تحليل أثر حركي</div>
                        <div class="r-desc">النبض {hr:.0f} • الضغط {sbp:.0f}</div>
                    </div>
                    <span class="r-val">{res['term']}</span>
                </div>
                <div class="phone-row {res['card_cls']}">
                    <div>
                        <div class="r-label">مؤشر الحركة</div>
                        <div class="r-desc">رصد حركة المريض أثناء القياس</div>
                    </div>
                    <span class="r-val">{'نعم' if motion else 'لا'}</span>
                </div>
                <div class="phone-note-box">
                    <div class="n-title">مقتطف التبرير (Justification Summary)</div>
                    <div>{res['summary']}</div>
                    <div class="n-ack"><span class="icon-white-on-dark">الاستجابة</span> {st.session_state.ack_text}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
        if st.button("تأكيد استلام التنبيه (Acknowledge)", use_container_width=True, type="primary"):
            st.session_state.ack_text = f"تم تأكيد الاستلام ({datetime.now().strftime('%H:%M:%S')})"
            st.rerun()

        report_payload = make_report_text(
            doctor_name, spo2, hr, sbp, sqi, motion, res, st.session_state.ack_text
        )
        st.download_button(
            label="تحميل تقرير الحالة والقرار",
            data=report_payload.encode("utf-8"),
            file_name="icu_guard_case_report.txt",
            mime="text/plain",
            use_container_width=True,
        )

    st.markdown('<div class="sec-card">', unsafe_allow_html=True)
    st.markdown('<div class="sec-title"><span><span class="icon-white-on-dark">زمني</span> التحليل الزمني وترابط المؤشرات الحيوية</span></div>', unsafe_allow_html=True)
    st.line_chart(
        hist_df.set_index("اللحظة")[["تشبع الأكسجين SpO2 (%)", "معدل النبض HR"]],
        height=210,
    )
    st.markdown('</div>', unsafe_allow_html=True)

    if st.session_state.events_log:
        st.markdown('<div class="sec-card">', unsafe_allow_html=True)
        st.markdown('<div class="sec-title"><span><span class="icon-white-on-dark">سجل</span> الاستجابات والأحداث المحفوظة</span></div>', unsafe_allow_html=True)
        st.dataframe(pd.DataFrame(st.session_state.events_log), use_container_width=True, hide_index=True)
        st.markdown('</div>', unsafe_allow_html=True)
