# -*- coding: utf-8 -*-
import os
import json
import joblib
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, classification_report
from router_engine import clean_arabic_text, MODEL_PATH, METRICS_PATH

# إنشاء مجلد حفظ النموذج المدرب
os.makedirs("models", exist_ok=True)


def train():
    # 1. قراءة بيانات التذاكر العربية
    df = pd.read_csv("data/arabic_tickets.csv")

    # 2. تنظيف النصوص العربية قبل التدريب باستخدام نفس دالة المحرك
    X = df["message"].apply(clean_arabic_text)
    y = df["category"]

    # 3. تقسيم البيانات: 80% للتدريب و 20% للاختبار العادل (مع stratify لتوازن الأقسام)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )

    # 4. بناء خط الأنابيب (Pipeline):
    # - TfidfVectorizer بنظام المقاطع الحرفية (char_wb) ممتاز جداً مع اللغة العربية
    #   لأنه يفهم جذور الكلمات حتى مع السوابق واللواحق مثل (الـ، بـ، و، كم، ها).
    # - LogisticRegression مصنف سريع ودقيق ويعطي نسب ثقة (Probabilities) واضحة.
    pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), sublinear_tf=True)),
        ("clf", LogisticRegression(max_iter=1000, C=3.0)),
    ])

    # 5. التدريب الفعلي على بيانات التدريب
    pipeline.fit(X_train, y_train)

    # 6. تقييم النموذج على بيانات الاختبار التي لم يرها من قبل
    y_pred = pipeline.predict(X_test)
    acc = round(accuracy_score(y_test, y_pred) * 100, 2)

    print("=" * 55)
    print(f"✅ تم تدريب النموذج بنجاح! دقة الاختبار (Accuracy): {acc}%")
    print("=" * 55)
    print(classification_report(y_test, y_pred))

    # 7. إعادة التدريب النهائي على 100% من البيانات لأقصى قوة قبل الحفظ
    pipeline.fit(X, y)
    joblib.dump(pipeline, MODEL_PATH)

    # حفظ إحصائيات التدريب لعرضها في واجهة الـ API ولوحة التحكم
    metrics = {
        "accuracy_percent": acc,
        "total_samples": int(len(df)),
        "train_samples": int(len(X_train)),
        "test_samples": int(len(X_test)),
        "categories": sorted(y.unique().tolist()),
        "algorithm": "TF-IDF (char_wb 2-5) + Logistic Regression",
    }
    with open(METRICS_PATH, "w", encoding="utf-8") as f:
        json.dump(metrics, f, ensure_ascii=False, indent=2)

    print(f"💾 تم حفظ النموذج في: {MODEL_PATH}")


if __name__ == "__main__":
    train()