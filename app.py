import streamlit as st
import pandas as pd
from datetime import datetime
from dataclasses import dataclass
from typing import List, Dict

st.set_page_config(
    page_title="ICU-Guard Agent | Smart Clinical Command",
    layout="wide",
    page_icon="🩺",
)

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Cairo', sans-serif;
    direction: rtl;
}

.stApp {
    background-color: #f1f5f9;
    color: #0f172a;
}

.top-banner {
    background: linear-gradient(90deg, #0b2559 0%, #103778 60%, #164b9e 100%);
    color: #ffffff;
    padding: 20px 28px;
    border-radius: 14px;
    margin-bottom: 14px;
    box-shadow: 0 8px 24px rgba(11, 37, 89, 0.18);
}

.panel-card {
    background: #ffffff;
    border: 1px solid #cbd5e1;
    border-radius: 14px;
    padding: 18px 22px;
    margin-bottom: 14px;
    box-shadow: 0 4px 14px rgba(15, 23, 42, 0.05);
}

.just-box {
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-right: 5px solid #0b2559;
    border-radius: 12px;
    padding: 14px 16px;
    margin-top: 8px;
    margin-bottom: 12px;
}

.just-crit { border-right-color: #dc2626; background: #fef2f2; }
.just-warn { border-right-color: #d97706; background: #fffbeb; }
.just-ok   { border-right-color: #059669; background: #ecfdf5; }

.rule-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 10px;
    padding: 8px 12px;
    margin-bottom: 7px;
    font-size: 13px;
}

.phone-shell {
    width: 100%;
    max-width: 370px;
    margin: 0 auto;
    background: #0f172a;
    border-radius: 38px;
    padding: 14px;
    border: 3px solid #334155;
    box-shadow: 0 20px 45px rgba(15, 23, 42, 0.25);
    box-sizing: border-box;
}

.phone-screen {
    background: #1e293b;
    color: #f8fafc;
    border-radius: 28px;
    padding: 14px;
    min-height: 480px;
}

.phone-status {
    display: flex;
    justify-content: space-between;
    font-size: 11px;
    color: #cbd5e1;
    margin-bottom: 10px;
    padding: 0 4px;
}

.phone-header {
    text-align: center;
    border-bottom: 1px solid rgba(148, 163, 184, 0.25);
    padding-bottom: 10px;
    margin-bottom: 10px;
}

.ring-pill {
    background: #0f172a;
    border: 1px solid #64748b;
    color: #f8fafc;
    border-radius: 999px;
    padding: 7px 12px;
    text-align: center;
    font-size: 12px;
    font-weight: 700;
    margin-bottom: 12px;
}

.phone-tile {
    background: rgba(15, 23, 42, 0.72);
    border: 1px solid rgba(148, 163, 184, 0.28);
    border-radius: 12px;
    padding: 10px 12px;
    margin-bottom: 9px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
}

.phone-reason-box {
    background: rgba(15, 23, 42, 0.88);
    border: 1px dashed rgba(148, 163, 184, 0.45);
    border-radius: 12px;
    padding: 10px 12px;
    margin-top: 4px;
    font-size: 11.5px;
    color: #e2e8f0;
    line-height: 1.55;
}

.phone-tile-title {
    font-size: 13px;
    font-weight: 700;
    color: #ffffff;
    margin-bottom: 2px;
}

.phone-tile-sub {
    font-size: 11px;
    color: #cbd5e1;
    line-height: 1.4;
}

.tile-badge {
    font-size: 11px;
    font-weight: 700;
    padding: 4px 8px;
    border-radius: 8px;
    white-space: nowrap;
}

.badge-crit { background: #dc2626; color: #fff; }
.badge-warn { background: #d97706; color: #fff; }
.badge-ok { background: #059669; color: #fff; }
</style>
""",
    unsafe_allow_html=True,
)


@dataclass
class VitalSigns:
    hr: int
    spo2: int
    signal_quality: float
    motion_detected: bool
    motion_index: int


@dataclass
class Decision:
    action: str
    ring_text: str
    spo2_note: str
    sensor_note: str
    motion_alert: str
    chain_note: str
    badge_class: str
    just_class: str
    rule_id: str
    justification: str
    premises: List[Dict[str, str]]
    counterfactual: str


class ICUGuardAgent:
    def evaluate(self, cur: VitalSigns, hist: List[VitalSigns]) -> Decision:
        hist_present = len(hist) > 0
        avg_prev_hr = (sum(v.hr for v in hist) / len(hist)) if hist_present else None
        hr_stable = (
            hist_present
            and abs(cur.hr - avg_prev_hr) <= 10
            and (55 <= cur.hr <= 115)
        )
        spo2_low = cur.spo2 < 90
        artifact_present = cur.motion_detected or (cur.signal_quality < 50)

        if not hist_present:
            premises = [
                {"الفرضية": "توفر السجل التاريخي للمريض", "الحالة": "غير متوفر (0 قراءات)"},
                {"الفرضية": "قاعدة الأمان القصوى (Fail-Safe)", "الحالة": "مفعّلة تلقائياً"},
                {"الفرضية": "قراءة SpO2 الحالية", "الحالة": f"{cur.spo2}%"},
            ]
            return Decision(
                action="ESCALATE",
                ring_text="رنين طوارئ — نقص بيانات (Fail-Safe)",
                spo2_note=f"SpO2: {cur.spo2}% • د. أحمد - وحدة العناية المركزة",
                sensor_note=f"النبض HR: {cur.hr} • جودة الإشارة {cur.signal_quality:.0f}%",
                motion_alert="تصعيد احترازي فوري",
                chain_note="غياب السجل التاريخي — سلسلة الإنذارات نشطة",
                badge_class="badge-crit",
                just_class="just-crit",
                rule_id="R-00 (Fail-Safe Protocol)",
                justification=(
                    "لم يُحجب الإنذار لأن السجل التاريخي للمريض غير متاح؛ وبموجب قاعدة الأمان "
                    "الصفرية (Zero False Negatives) يُفضّل التصعيد الفوري على احتمال فوات حالة حرجة."
                ),
                premises=premises,
                counterfactual="لو توفر سجل تاريخي يثبت استقرار النبض مع وجود حركة، لأمكن فحص قاعدة التصفية الفنية.",
            )

        if (
            cur.spo2 >= 92
            and 55 <= cur.hr <= 110
            and not cur.motion_detected
            and cur.signal_quality >= 70
        ):
            premises = [
                {"الفرضية": "تشبع الأكسجين (SpO2 >= 92%)", "الحالة": f"متحقق ({cur.spo2}%)"},
                {"الفرضية": "استقرار النبض (55-110)", "الحالة": f"متحقق ({cur.hr} bpm)"},
                {"الفرضية": "غياب الحركة وضعف الإشارة", "الحالة": f"متحقق (جودة {cur.signal_quality:.0f}%)"},
            ]
            return Decision(
                action="NORMAL",
                ring_text="وضع هادئ — متابعة صامتة",
                spo2_note=f"SpO2: {cur.spo2}% • حالة مستقرة",
                sensor_note=f"النبض HR: {cur.hr} • إشارة مستقرة ({cur.signal_quality:.0f}%)",
                motion_alert="لا يوجد أثر حركي",
                chain_note="سلسلة الإنذارات: 0 تنبيهات حرجة",
                badge_class="badge-ok",
                just_class="just-ok",
                rule_id="R-01 (Baseline Stability)",
                justification=(
                    "جميع المؤشرات الفسيولوجية ضمن النطاق الآمن مع جودة إشارة مرتفعة وغياب "
                    "للتشويش الحركي، ولذلك لا يوجد مبرر لإصدار إنذار صوتي أو إشغال الطبيب."
                ),
                premises=premises,
                counterfactual="لو هبط SpO2 دون 90% أو خرج النبض عن النطاق الطبيعي، سيتحول القرار إلى فحص أو تصعيد.",
            )

        if spo2_low and artifact_present and hr_stable:
            premises = [
                {"الفرضية": "هبوط SpO2 دون الحد (< 90%)", "الحالة": f"متحقق ({cur.spo2}%)"},
                {"الفرضية": "أثر حركي أو ضعف إشارة (< 50%)", "الحالة": f"متحقق (حركة={cur.motion_detected}، جودة={cur.signal_quality:.0f}%)"},
                {"الفرضية": "توافق النبض مع خط الأساس", "الحالة": f"متحقق (المتوسط {avg_prev_hr:.1f}، الحالي {cur.hr})"},
            ]
            return Decision(
                action="TECH",
                ring_text="تنبيه فني — تم حجب الإزعاج عن الطبيب",
                spo2_note=f"تشبع الأكسجين ({cur.spo2}%) • د. أحمد - العناية المركزة",
                sensor_note=f"مستوى المستشعر • جودة HR ({cur.signal_quality:.0f}%)",
                motion_alert="تحذير / أثر حركي (حركة مريض)",
                chain_note=f"مؤشر الحركة ({cur.motion_index}) • سلسلة الإنذارات مُصفّاة",
                badge_class="badge-warn",
                just_class="just-warn",
                rule_id="R-02 (Motion-Artifact Filtering)",
                justification=(
                    f"رُفض تصعيد الإنذار إلى هاتف الطبيب لأن هبوط SpO2 إلى {cur.spo2}% يقترن "
                    f"بأثر حركي/ضعف إشارة ({cur.signal_quality:.0f}%)، بينما بقي النبض ({cur.hr} bpm) "
                    f"متسقاً مع متوسط السجل السابق ({avg_prev_hr:.1f} bpm). وُجّه الإشعار للتمريض لفحص المستشعر."
                ),
                premises=premises,
                counterfactual="لو رافق هذا الهبوط انحراف حاد في النبض عن خط الأساس، لتم تصعيده فوراً كحالة حرجة.",
            )

        premises = [
            {"الفرضية": "تشبع الأكسجين (SpO2)", "الحالة": f"{cur.spo2}%"},
            {"الفرضية": "توافق النبض مع خط الأساس", "الحالة": "متحقق" if hr_stable else "غير متحقق / اضطراب"},
            {"الفرضية": "خلو القراءة من الشبهة السريرية", "الحالة": "غير متحقق — تصعيد واجب"},
        ]
        return Decision(
            action="ESCALATE",
            ring_text="رنين طوارئ — اضغط لتأكيد الاستلام",
            spo2_note=f"هبوط تشبع الأكسجين ({cur.spo2}%) • د. أحمد - العناية المركزة",
            sensor_note=f"النبض HR: {cur.hr} • تقييم سريري عاجل",
            motion_alert="حالة حرجة — تحقق فوري",
            chain_note=f"مؤشر الحركة ({cur.motion_index}) • تصعيد للطبيب",
            badge_class="badge-crit",
            just_class="just-crit",
            rule_id="R-03 (Clinical Escalation)",
            justification=(
                f"تم تصعيد الإنذار إلى هاتف الطبيب لعدم استيفاء شروط التصفية الآمنة: "
                f"SpO2={cur.spo2}%، HR={cur.hr} bpm، جودة الإشارة={cur.signal_quality:.0f}%، "
                f"ما يجعل احتمال التدهور الفسيولوجي الحقيقي قائماً."
            ),
            premises=premises,
            counterfactual="لو كانت جودة الإشارة ضعيفة مع بقاء النبض متسقاً تماماً مع السجل، لصُنّف كتنبيه فني.",
        )


def build_report_text(cur: VitalSigns, dec: Decision, ack: bool, ack_time: str) -> str:
    now_full = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ack_status = f"تم الاستلام الساعة {ack_time}" if ack else "بانتظار تأكيد الطبيب"
    premises_lines = "\n".join(
        f"  * {p['الفرضية']}: {p['الحالة']}" for p in dec.premises
    )
    return (
        "========================================\n"
        "تقرير حالة المريض — حارس العناية الذكي (ICU-Guard Agent)\n"
        "========================================\n"
        f"تاريخ ووقت التقرير: {now_full}\n"
        "السرير: ICU-04\n"
        "الطبيب المناوب: د. أحمد — وحدة العناية المركزة\n"
        "----------------------------------------\n"
        "القراءات الحيوية الحالية:\n"
        f"- تشبع الأكسجين (SpO2): {cur.spo2}%\n"
        f"- معدل ضربات القلب (HR): {cur.hr} نبضة/دقيقة\n"
        f"- جودة إشارة المستشعر: {cur.signal_quality:.0f}%\n"
        f"- رصد حركة المريض: {'نعم' if cur.motion_detected else 'لا'}\n"
        f"- مؤشر الحركة: {cur.motion_index}\n"
        "----------------------------------------\n"
        f"قرار الوكيل الذكي: {dec.action} ({dec.rule_id})\n"
        f"حالة التنبيه: {dec.ring_text}\n"
        f"التصنيف: {dec.motion_alert}\n"
        f"التبرير المنطقي:\n{dec.justification}\n"
        f"سلسلة الفرضيات:\n{premises_lines}\n"
        f"اختبار البديل المضاد (Counterfactual): {dec.counterfactual}\n"
        "----------------------------------------\n"
        f"حالة استلام الطبيب: {ack_status}\n"
        "========================================\n"
        "إعداد: هبة ممدوح مختار محمد\n"
        "مدرس مساعد — قسم الفلسفة، كلية البنات للآداب والعلوم والتربية، جامعة عين شمس\n"
    )


defaults = {
    "spo2": 88,
    "hr": 82,
    "threshold": 88,
    "sq": 35.0,
    "motion": True,
    "motion_s": True,
    "no_hist": False,
    "ack": False,
    "ack_time": "",
    "event_log": [],
}
for k, v in defaults.items():
    st.session_state.setdefault(k, v)


def record_log(label: str, status: str):
    now_t = datetime.now().strftime("%H:%M:%S")
    st.session_state.event_log.insert(0, {"الوقت": now_t, "الحدث": label, "الحالة": status})
    st.session_state.event_log = st.session_state.event_log[:5]


def apply_mode(mode: str):
    st.session_state.no_hist = False
    st.session_state.ack = False
    st.session_state.ack_time = ""
    if mode == "normal":
        st.session_state.update(spo2=98, hr=76, threshold=90, sq=95.0, motion=False, motion_s=False)
        record_log("حالة مستقرة / طبيعية", "متابعة صامتة")
    elif mode == "motion":
        st.session_state.update(spo2=88, hr=82, threshold=88, sq=35.0, motion=True, motion_s=True)
        record_log("تحذير / أثر حركي", "تصفية إنذار كاذب")
    elif mode == "mild_crit":
        st.session_state.update(spo2=85, hr=122, threshold=90, sq=88.0, motion=False, motion_s=False)
        record_log("حالة حرجة", "تصعيد لهاتف الطبيب")
    elif mode == "fail_safe":
        st.session_state.update(spo2=86, hr=84, threshold=88, sq=90.0, motion=False, motion_s=False, no_hist=True)
        record_log("اختبار الأمان (نقص بيانات)", "Fail-Safe نشط")


st.markdown(
    '<div class="top-banner">'
    '<h2 style="margin:0;font-weight:800;">🩺 حارس العناية الذكي | ICU-Guard Agent</h2>'
    '<div style="font-size:13px;opacity:0.92;margin-top:4px;">'
    'منظومة ذكية للتدقيق السريري وتبرير القرارات المنطقية وإدارة الإنذارات في غرف العناية المركزة'
    '</div>'
    '</div>',
    unsafe_allow_html=True,
)

p1, p2, p3, p4 = st.columns(4)
if p1.button("🛡️ اختبار الأمان (نقص بيانات)", use_container_width=True):
    apply_mode("fail_safe")
if p2.button("⚠️ حالة حرجة", use_container_width=True):
    apply_mode("mild_crit")
if p3.button("🟡 تحذير / أثر حركي (حركة مريض)", use_container_width=True):
    apply_mode("motion")
if p4.button("✅ حالة مستقرة / طبيعية", use_container_width=True):
    apply_mode("normal")

col_phone, col_station = st.columns([1.05, 1.8])

with col_station:
    st.markdown('<div class="panel-card">', unsafe_allow_html=True)
    st.subheader("🖥️ محطة مراقبة المريض (سرير ICU-04)")

    r1, r2 = st.columns(2)
    with r1:
        st.session_state.threshold = st.slider(
            "الحد المستهدف لتشبع الأكسجين (%)", 75, 98, st.session_state.threshold
        )
        st.session_state.sq = st.slider(
            "جودة إشارة المستشعر (%)", 0.0, 100.0, st.session_state.sq, step=1.0
        )
    with r2:
        st.session_state.spo2 = st.slider(
            "تشبع الأكسجين SpO2 (%)", 60, 100, st.session_state.spo2
        )
        st.session_state.hr = st.slider(
            "معدل ضربات القلب (HR)", 30, 160, st.session_state.hr
        )

    c_left, c_right = st.columns(2)
    with c_left:
        st.session_state.motion_s = st.checkbox(
            "سعة حد التحول الحركي (Motion-S)", value=st.session_state.motion_s
        )
        st.session_state.no_hist = st.checkbox(
            "محاكاة غياب السجل التاريخي", value=st.session_state.no_hist
        )
    with c_right:
        st.session_state.motion = st.checkbox(
            "رصد حركة المريض / اضطراب حركي", value=st.session_state.motion
        )
    st.markdown("</div>", unsafe_allow_html=True)

    motion_idx = 75 if st.session_state.motion else (48 if st.session_state.motion_s else 15)
    hist = (
        []
        if st.session_state.no_hist
        else [
            VitalSigns(hr=76, spo2=97, signal_quality=94.0, motion_detected=False, motion_index=18),
            VitalSigns(hr=78, spo2=96, signal_quality=92.0, motion_detected=False, motion_index=22),
        ]
    )
    cur = VitalSigns(
        hr=st.session_state.hr,
        spo2=st.session_state.spo2,
        signal_quality=st.session_state.sq,
        motion_detected=st.session_state.motion,
        motion_index=motion_idx,
    )
    dec = ICUGuardAgent().evaluate(cur, hist)

    # شاشة مبررات القرار (Explainable Justification Panel)
    st.markdown('<div class="panel-card">', unsafe_allow_html=True)
    st.subheader("🧠 شاشة مبررات القرار المنطقي (Explainable Justification)")
    st.caption(f"القاعدة المطبّقة: {dec.rule_id}  |  الإجراء: {dec.action}")

    st.markdown(
        f'<div class="just-box {dec.just_class}">'
        f'<div style="font-weight:800;margin-bottom:4px;">الخلاصة التبريرية للقرار:</div>'
        f'<div style="font-size:13.5px;line-height:1.65;">{dec.justification}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )

    for p in dec.premises:
        st.markdown(
            f'<div class="rule-row">'
            f'<span><strong>{p["الفرضية"]}</strong></span>'
            f'<span>{p["الحالة"]}</span>'
            f'</div>',
            unsafe_allow_html=True,
        )

    st.info(f"**اختبار البديل المضاد (Counterfactual):** {dec.counterfactual}")
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown('<div class="panel-card">', unsafe_allow_html=True)
    st.subheader("📈 التحليل الزمني وترابط المؤشرات الحيوية")
    pts = hist + [cur]
    df = pd.DataFrame(
        {
            "تشبع الأكسجين (SpO2)": [p.spo2 for p in pts],
            "معدل النبض (HR)": [p.hr for p in pts],
            "مؤشر الحركة": [p.motion_index for p in pts],
        },
        index=[f"t-{len(hist) - i}" for i in range(len(hist))] + ["الآن"],
    )
    st.line_chart(df, height=230)
    st.markdown("</div>", unsafe_allow_html=True)

    if st.session_state.event_log:
        st.markdown('<div class="panel-card">', unsafe_allow_html=True)
        st.subheader("🧾 سجل الأحداث والاستجابة")
        st.dataframe(
            pd.DataFrame(st.session_state.event_log),
            use_container_width=True,
            hide_index=True,
        )
        st.markdown("</div>", unsafe_allow_html=True)

with col_phone:
    now_label = datetime.now().strftime("%I:%M %p")
    ack_pill = (
        f"تم الاستلام ({st.session_state.ack_time})"
        if st.session_state.ack
        else dec.ring_text
    )

    phone_html = (
        '<div class="phone-shell">'
        '<div class="phone-screen">'
        f'<div class="phone-status"><span>{now_label}</span><span>5G • ICU-Net</span></div>'
        '<div class="phone-header">'
        '<div style="font-weight:800;font-size:15px;">📱 تطبيق الطبيب المناوب</div>'
        '<div style="font-size:11px;color:#cbd5e1;">د. أحمد - وحدة العناية المركزة (ICU)</div>'
        '</div>'
        f'<div class="ring-pill">{ack_pill}</div>'
        '<div class="phone-tile">'
        '<div><div class="phone-tile-title">تشبع المريض</div>'
        f'<div class="phone-tile-sub">{dec.spo2_note}</div></div>'
        f'<span class="tile-badge {dec.badge_class}">{cur.spo2}%</span>'
        '</div>'
        '<div class="phone-tile">'
        '<div><div class="phone-tile-title">مستوى المستشعر</div>'
        f'<div class="phone-tile-sub">{dec.sensor_note}</div></div>'
        f'<span class="tile-badge {dec.badge_class}">HR {cur.hr}</span>'
        '</div>'
        '<div class="phone-tile">'
        '<div><div class="phone-tile-title">تحذير / أثر حركي</div>'
        f'<div class="phone-tile-sub">{dec.motion_alert}</div></div>'
        f'<span class="tile-badge {dec.badge_class}">{dec.action}</span>'
        '</div>'
        '<div class="phone-tile">'
        '<div><div class="phone-tile-title">مؤشر الحركة</div>'
        f'<div class="phone-tile-sub">{dec.chain_note}</div></div>'
        f'<span class="tile-badge {dec.badge_class}">{cur.motion_index}</span>'
        '</div>'
        '<div class="phone-reason-box">'
        f'<strong>مبرر القرار ({dec.rule_id}):</strong><br/>{dec.justification}'
        '</div>'
        '</div>'
        '</div>'
    )
    st.markdown(phone_html, unsafe_allow_html=True)

    st.write("")
    if st.button("📲 تأكيد استلام الطبيب (Acknowledge)", use_container_width=True):
        st.session_state.ack = True
        st.session_state.ack_time = datetime.now().strftime("%H:%M:%S")
        record_log("تأكيد استلام الطبيب", f"د. أحمد استجاب ({dec.action})")
    if st.session_state.ack:
        st.success(
            f"✅ تم تسجيل استلام الطبيب في الساعة {st.session_state.ack_time} — سرير ICU-04."
        )

    report_content = build_report_text(
        cur, dec, st.session_state.ack, st.session_state.ack_time
    )
    report_filename = f"ICU-Guard_Report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    st.download_button(
        label="📥 تحميل تقرير الحالة من هاتف الطبيب",
        data=report_content.encode("utf-8"),
        file_name=report_filename,
        mime="text/plain",
        use_container_width=True,
    )
