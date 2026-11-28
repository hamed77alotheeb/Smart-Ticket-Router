# -*- coding: utf-8 -*-
import os
import re
import json
import joblib

MODEL_PATH = "models/ticket_classifier.joblib"
METRICS_PATH = "models/metrics.json"

# الحد الأدنى لثقة النموذج لاعتماد التصنيف (أقل من 45% يعني النموذج غير متأكد)
CONFIDENCE_THRESHOLD = 45.0


def clean_arabic_text(text: str) -> str:
    """
    تنظيف وتوحيد النص العربي (Arabic Normalization):
    توحيد الهمزات والتاء المربوطة والياء وإزالة التشكيل والرموز
    حتى يفهم النظام الكلمة بأي إملاء يكتبه العميل.
    """
    if not isinstance(text, str):
        return ""
    text = re.sub(r"[\u0617-\u061A\u064B-\u0652]", "", text)  # إزالة التشكيل
    text = re.sub(r"[إأآا]", "ا", text)                        # توحيد الألف
    text = re.sub(r"ى", "ي", text)                             # توحيد الياء
    text = re.sub(r"ة", "ه", text)                             # توحيد التاء المربوطة
    text = re.sub(r"[^\w\s]", " ", text)                       # إزالة علامات الترقيم
    text = re.sub(r"\s+", " ", text).strip()                   # توحيد المسافات
    return text


# خريطة الأقسام والردود الاحترافية لكل تصنيف
ROUTING_RULES = {
    "دعم فني": {
        "department": "قسم الدعم الفني والهندسة (Technical Support)",
        "reply": "وعليكم السلام، نأسف للعطل الفني الذي واجهته. تم تحويل بلاغك فوراً لفريق الدعم الفني المختص، وسيتواصل معك مهندس الدعم خلال 15 دقيقة لفحص الحساب وحل المشكلة بالكامل.",
    },
    "شكوى مالية": {
        "department": "القسم المالي والفوترة (Billing & Finance)",
        "reply": "نعتذر بشدة عن هذا الإشكال المالي، ونؤكد لك أن حقك محفوظ بالكامل. تم فتح تذكرة مراجعة عاجلة لدى قسم الحسابات لمطابقة العملية، وسيتم إشعارك بتأكيد التعديل أو الاسترداد خلال ساعتين كحد أقصى.",
    },
    "مبيعات واستفسار": {
        "department": "قسم المبيعات وعلاقات العملاء (Sales & Inquiries)",
        "reply": "أهلاً بك ويسعدنا اهتمامك بخدماتنا! تم تحويل استفسارك لمستشار المبيعات لتزويدك بكافة التفاصيل والأسعار وأحدث العروض المتاحة، وسنتواصل معك خلال دقائق.",
    },
    "شحن وتوصيل": {
        "department": "قسم اللوجستيات والشحن (Shipping & Delivery)",
        "reply": "نعتذر عن التأخير أو الإشكال في التوصيل. تم توجيه طلبك مباشرة لمشرف عمليات الشحن لمتابعة المندوب وتحديث حالة الشحنة فوراً، وسنوافيك بالموعد الدقيق للاستلام قريباً.",
    },
}

# كلمات مفتاحية عربية تدل على الاستعجال الشديد
URGENT_KEYWORDS = [
    "عاجل", "فورا", "مرتين", "خصم", "سحب", "متوقف", "مقطوع", "تقفل",
    "مكسور", "متضرر", "ضروري", "غاضب", "مشكله كبيره", "خاطئ", "استرداد", "استرجاع", "تأخير"
]

# طبقة حماية: كلمات الإساءة والشتائم أو الاتهامات الحادة (مكتوبة بالصيغة الموحّدة بعد التنظيف)
ABUSIVE_KEYWORDS = [
    "يلعن", "لعنه", "لعن", "كلب", "كلاب", "حمار", "حمير", "غبي", "اغبياء",
    "زباله", "حقير", "تافه", "تفو", "قذر", "وسخ", "نصاب", "نصابين",
    "حرامي", "حراميه", "كذابين", "محتالين", "خباله", "طز", "انقلع", "انقلعو",
    "لعن الله", "يخرب بيتكم", "زفت", "فاشلين"
]


class TicketRouterEngine:
    """كلاس يحمّل النموذج المدرّب ويطبّق طبقات الحماية (Guardrails) قبل وبعد التصنيف."""

    def __init__(self):
        self.model = None
        self.metrics = {}
        self.load_artifacts()

    def load_artifacts(self):
        if not os.path.exists(MODEL_PATH):
            raise FileNotFoundError(
                "لم يتم العثور على النموذج المدرب! شغّل ملف train_model.py أولاً."
            )
        self.model = joblib.load(MODEL_PATH)
        if os.path.exists(METRICS_PATH):
            with open(METRICS_PATH, "r", encoding="utf-8") as f:
                self.metrics = json.load(f)

    def detect_abuse(self, cleaned_text: str) -> bool:
        """التحقق من وجود ألفاظ مسيئة أو شتائم عبر البحث في الكلمات والمقاطع."""
        words = cleaned_text.split()
        for bad in ABUSIVE_KEYWORDS:
            # مطابقة العبارة الكاملة أو بداية الكلمة (مثل: يلعنكم، نصابين)
            if " " in bad and bad in cleaned_text:
                return True
            if any(w == bad or w.startswith(bad) for w in words):
                return True
        return False

    def detect_priority(self, cleaned_text: str, category: str):
        """تحديد درجة الأولوية بناءً على الكلمات المفتاحية ونوع القسم."""
        has_urgent_word = any(word in cleaned_text for word in URGENT_KEYWORDS)

        if has_urgent_word or category == "شكوى مالية":
            return "عاجل جداً 🔴", "high", "الرد خلال 15 دقيقة"
        elif category in ["دعم فني", "شحن وتوصيل"]:
            return "متوسط 🟡", "medium", "الرد خلال ساعة"
        else:
            return "عادي 🟢", "low", "الرد خلال 4 ساعات"

    def analyze(self, message: str, customer_name: str = "العميل") -> dict:
        """تحليل رسالة العميل مع تطبيق طبقة الحماية ضد الإساءة وعتبة الثقة الدنيا."""
        cleaned = clean_arabic_text(message)
        greeting = f"أستاذ {customer_name}، " if customer_name and customer_name != "العميل" else ""

        # ---------------------------------------------------------
        # الطبقة 1: فلتر الإساءة والشتائم (Guardrail قبل النموذج)
        # ---------------------------------------------------------
        if self.detect_abuse(cleaned):
            return {
                "customer_name": customer_name,
                "original_message": message,
                "category": "⚠️ إساءة / عميل غاضب (تصعيد)",
                "confidence": 100.0,
                "priority": "تصعيد فوري 🔴",
                "priority_level": "high",
                "sla_target": "تدخل مشرف الجودة فوراً",
                "department": "إدارة الجودة والشكاوى الحرجة (Escalation Team)",
                "suggested_reply": (
                    f"{greeting}نتفهم انزعاجك ونعتذر إن واجهت أي تجربة غير مرضية، "
                    "لكن نرجو الالتزام بأسلوب تواصل محترم حتى نتمكن من خدمتك وحل مشكلتك. "
                    "تم تحويل المحادثة مباشرة لمشرف الجودة للمراجعة والمتابعة."
                ),
                "all_scores": {
                    "إساءة / مخالفة سياسة التواصل (Guardrail)": 100.0
                },
            }

        # ---------------------------------------------------------
        # الطبقة 2: تشغيل نموذج الذكاء الاصطناعي وحساب الاحتمالات
        # ---------------------------------------------------------
        probabilities = self.model.predict_proba([cleaned])[0]
        classes = self.model.classes_
        best_idx = probabilities.argmax()

        category = str(classes[best_idx])
        confidence = round(float(probabilities[best_idx]) * 100, 1)

        all_scores = {
            str(cls): round(float(prob) * 100, 1)
            for cls, prob in sorted(zip(classes, probabilities), key=lambda x: x[1], reverse=True)
        }

        # ---------------------------------------------------------
        # الطبقة 3: فحص عتبة الثقة (Out-of-Distribution Check)
        # إذا كانت الثقة أقل من 45% فالنص غامض أو خارج نطاق الأقسام
        # ---------------------------------------------------------
        if confidence < CONFIDENCE_THRESHOLD:
            return {
                "customer_name": customer_name,
                "original_message": message,
                "category": "❓ غير واضح / خارج النطاق",
                "confidence": confidence,
                "priority": "مراجعة بشرية 🟡",
                "priority_level": "medium",
                "sla_target": "تحويل لموظف الاستقبال",
                "department": "الاستقبال وفرز التذاكر البشرية (Human Triage)",
                "suggested_reply": (
                    f"أهلاً {greeting}شكراً لتواصلك معنا. لم نتمكن من تحديد نوع طلبك بدقة من هذه الرسالة؛ "
                    "يرجى توضيح ما إذا كان استفسارك يخص (الدعم الفني، الفواتير، الشحن، أو المبيعات) "
                    "أو سينضم إليك أحد موظفينا للمساعدة فوراً."
                ),
                "all_scores": all_scores,
            }

        # ---------------------------------------------------------
        # الطبقة 4: التصنيف الطبيعي عالي الثقة
        # ---------------------------------------------------------
        priority_label, priority_level, sla_target = self.detect_priority(cleaned, category)
        rule = ROUTING_RULES.get(category, {
            "department": "خدمة العملاء العامة",
            "reply": "شكراً لتواصلك معنا، تم استلام رسالتك وسيتم الرد عليك في أقرب وقت."
        })

        normal_greeting = f"أهلاً أستاذ {customer_name}، " if customer_name and customer_name != "العميل" else ""
        suggested_reply = f"{normal_greeting}{rule['reply']}"

        return {
            "customer_name": customer_name,
            "original_message": message,
            "category": category,
            "confidence": confidence,
            "priority": priority_label,
            "priority_level": priority_level,
            "sla_target": sla_target,
            "department": rule["department"],
            "suggested_reply": suggested_reply,
            "all_scores": all_scores,
        }