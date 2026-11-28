# -*- coding: utf-8 -*-
import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field
from router_engine import TicketRouterEngine

# إنشاء تطبيق FastAPI مع وصف احترافي يظهر في صفحة التوثيق /docs
app = FastAPI(
    title="Smart Ticket Router AI | نظام توجيه رسائل العملاء الذكي",
    description="واجهة برمجية (REST API) لتحليل وتصنيف رسائل وشكاوى العملاء بالعربية وتحديد الأولوية واقتراح الردود تلقائياً.",
    version="1.0.0",
)

# تحميل محرك الذكاء الاصطناعي مرة واحدة عند تشغيل السيرفر
engine = TicketRouterEngine()


# نموذج البيانات الواردة إلى الـ API (للتحقق التلقائي من صحة المدخلات)
class TicketRequest(BaseModel):
    customer_name: str = Field(default="العميل", description="اسم العميل (اختياري)")
    message: str = Field(..., min_length=3, description="نص رسالة أو شكوى العميل باللغة العربية")


# =========================================================
# 1. نقاط الاتصال البرمجية (REST API Endpoints)
# =========================================================
@app.post("/api/analyze", summary="تحليل وتصنيف رسالة عميل بالعربية")
def analyze_ticket_api(ticket: TicketRequest):
    """يستقبل رسالة العميل كـ JSON ويعيد التصنيف، نسبة الثقة، الأولوية، القسم، والرد المقترح."""
    if not ticket.message.strip():
        raise HTTPException(status_code=400, detail="نص الرسالة لا يمكن أن يكون فارغاً.")
    return engine.analyze(ticket.message, ticket.customer_name)


@app.get("/api/metrics", summary="عرض دقة ومعلومات نموذج الذكاء الاصطناعي")
def get_model_metrics():
    """يعيد إحصائيات تدريب واختبار النموذج المحفوظ."""
    return engine.metrics


# =========================================================
# 2. لوحة التحكم العربية الداكنة الفاخرة (تُعرض مباشرة على الرابط الرئيسي /)
# =========================================================
DASHBOARD_HTML = """<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Smart Ticket Router AI | مصنف رسائل العملاء الذكي</title>
    <link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800&display=swap" rel="stylesheet" />
    <style>
        * { box-sizing: border-box; font-family: 'Cairo', 'Segoe UI', Tahoma, sans-serif; }
        body {
            margin: 0; padding: 24px;
            background: radial-gradient(circle at top right, #111c33 0%, #070b14 60%, #050811 100%);
            color: #f1f5f9; min-height: 100vh;
        }
        .container { max-width: 1150px; margin: auto; }
        .hero {
            background: linear-gradient(135deg, rgba(15,23,42,0.95), rgba(30,41,59,0.85));
            border: 1px solid rgba(56, 189, 248, 0.35);
            border-radius: 20px; padding: 26px 30px; margin-bottom: 22px;
            display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 16px;
            box-shadow: 0 12px 35px rgba(0,0,0,0.45);
        }
        .badge {
            display: inline-block; background: rgba(56,189,248,0.15); color: #38bdf8;
            border: 1px solid rgba(56,189,248,0.4); padding: 4px 14px; border-radius: 999px;
            font-size: 12px; font-weight: 700; margin-bottom: 8px;
        }
        .hero h1 { margin: 0; font-size: 28px; font-weight: 800; color: #fff; }
        .hero p { margin: 6px 0 0; color: #94a3b8; font-size: 14px; }
        .docs-btn {
            background: linear-gradient(135deg, #0ea5e9, #0284c7); color: #fff;
            text-decoration: none; padding: 12px 20px; border-radius: 12px; font-weight: 800;
            font-size: 14px; box-shadow: 0 6px 20px rgba(14,165,233,0.35); transition: 0.2s;
        }
        .docs-btn:hover { transform: translateY(-2px); }
        .grid { display: grid; grid-template-columns: 1.05fr 1fr; gap: 20px; }
        @media (max-width: 850px) { .grid { grid-template-columns: 1fr; } }
        .card {
            background: rgba(15, 23, 42, 0.82); border: 1px solid rgba(148,163,184,0.18);
            border-radius: 18px; padding: 22px; box-shadow: 0 10px 30px rgba(0,0,0,0.35);
        }
        .card h2 { margin: 0 0 14px; font-size: 18px; color: #fbbf24; }
        label { display: block; font-size: 13px; color: #cbd5e1; font-weight: 700; margin-bottom: 6px; }
        input, textarea {
            width: 100%; background: #0b1120; border: 1px solid rgba(148,163,184,0.28);
            color: #fff; border-radius: 12px; padding: 12px 14px; font-size: 14px; margin-bottom: 14px;
            outline: none; transition: 0.2s;
        }
        input:focus, textarea:focus { border-color: #38bdf8; }
        .primary-btn {
            width: 100%; background: linear-gradient(135deg, #f59e0b, #d97706); color: #0b1120;
            border: none; padding: 13px; border-radius: 12px; font-size: 16px; font-weight: 800;
            cursor: pointer; transition: 0.2s; box-shadow: 0 6px 20px rgba(245,158,11,0.35);
        }
        .primary-btn:hover { transform: translateY(-2px); }
        .samples { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 14px; }
        .sample-chip {
            background: rgba(30,41,59,0.9); border: 1px solid rgba(148,163,184,0.25);
            color: #cbd5e1; padding: 6px 12px; border-radius: 999px; font-size: 12px; cursor: pointer;
        }
        .sample-chip:hover { border-color: #fbbf24; color: #fbbf24; }
        .kpi-row { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; margin-bottom: 14px; }
        .kpi {
            background: #0b1120; border: 1px solid rgba(148,163,184,0.2);
            border-radius: 14px; padding: 14px;
        }
        .kpi-title { font-size: 12px; color: #94a3b8; font-weight: 700; }
        .kpi-val { font-size: 20px; font-weight: 800; margin-top: 4px; color: #fff; }
        .priority-high { border-color: #ef4444; background: rgba(239,68,68,0.12); }
        .priority-medium { border-color: #f59e0b; background: rgba(245,158,11,0.12); }
        .priority-low { border-color: #10b981; background: rgba(16,185,129,0.12); }
        .reply-box {
            background: rgba(16,185,129,0.08); border: 1px solid rgba(16,185,129,0.35);
            border-radius: 14px; padding: 14px; margin-top: 12px; line-height: 1.8; font-size: 14px;
        }
        .bar-wrap { margin-top: 14px; }
        .bar-item { margin-bottom: 8px; font-size: 13px; }
        .bar-bg { background: #0b1120; height: 8px; border-radius: 999px; overflow: hidden; margin-top: 4px; }
        .bar-fill { height: 100%; background: linear-gradient(90deg, #38bdf8, #f59e0b); border-radius: 999px; }
        .footer { text-align: center; margin-top: 22px; color: #64748b; font-size: 13px; }
    </style>
</head>
<body>
<div class="container">
    <div class="hero">
        <div>
            <span class="badge">🤖 Arabic NLP + FastAPI REST Engine</span>
            <h1>🎯 مصنّف وموجّه رسائل العملاء الذكي (Smart Ticket Router)</h1>
            <p>تحليل تلقائي لرسائل وشكاوى العملاء بالعربية، تحديد درجة الاستعجال، التوجيه للقسم المختص، واقتراح رد فوري جاهز.</p>
        </div>
        <div style="display:flex; flex-direction:column; gap:8px; align-items:flex-end;">
            <a href="/docs" target="_blank" class="docs-btn">⚡ فتح توثيق Swagger API (/docs)</a>
            <span id="metricsBadge" style="font-size:12px; color:#34d399; font-weight:700;">جاري تحميل دقة النموذج...</span>
        </div>
    </div>

    <div class="grid">
        <div class="card">
            <h2>📩 إدخال رسالة العميل للاختبار</h2>
            <label>اسم العميل (اختياري)</label>
            <input id="customerName" type="text" placeholder="مثال: أحمد المنصور" value="أحمد المنصور" />

            <label>نص الرسالة أو الشكوى (بالعربي)</label>
            <textarea id="ticketMessage" rows="5" placeholder="اكتب رسالة العميل هنا..."></textarea>

            <button class="primary-btn" onclick="analyzeTicket()">🚀 تحليل وتوجيه التذكرة بالذكاء الاصطناعي</button>

            <div style="margin-top:16px; font-size:12px; color:#94a3b8; font-weight:700;">تجربة أمثلة سريعة:</div>
            <div class="samples">
                <button class="sample-chip" onclick="fillSample('تم خصم مبلغ الفاتورة مرتين من حسابي البنكي بالخطأ أرجو الاسترجاع فوراً')">💳 شكوى مالية عاجلة</button>
                <button class="sample-chip" onclick="fillSample('التطبيق يعلق ويظهر خطأ في السيرفر ولا أستطيع الدخول للوحة التحكم')">🛠️ عطل فني</button>
                <button class="sample-chip" onclick="fillSample('السلام عليكم كم سعر باقة الشركات وهل يوجد خصم للاشتراك السنوي')">💼 استفسار مبيعات</button>
                <button class="sample-chip" onclick="fillSample('الطلب متأخر له 4 أيام والمندوب لم يتواصل معي لتسليم الشحنة')">🚚 تأخير شحن</button>
            </div>
        </div>

        <div class="card">
            <h2>📊 قرار الذكاء الاصطناعي والتوجيه التلقائي</h2>
            <div id="emptyState" style="color:#94a3b8; text-align:center; padding:50px 10px;">
                اختر مثالاً جاهزاً أو اكتب رسالة عميل واضغط على زر التحليل لعرض قرار النموذج والرد المقترح.
            </div>
            <div id="resultArea" style="display:none;">
                <div class="kpi-row">
                    <div class="kpi">
                        <div class="kpi-title">التصنيف المتوقع</div>
                        <div id="resCategory" class="kpi-val" style="color:#38bdf8;">-</div>
                    </div>
                    <div id="priorityCard" class="kpi">
                        <div class="kpi-title">درجة الأولوية</div>
                        <div id="resPriority" class="kpi-val">-</div>
                    </div>
                </div>
                <div class="kpi-row">
                    <div class="kpi">
                        <div class="kpi-title">القسم المختص بالتوجيه</div>
                        <div id="resDept" style="font-size:14px; font-weight:700; margin-top:6px;">-</div>
                    </div>
                    <div class="kpi">
                        <div class="kpi-title">نسبة الثقة / زمن الاستجابة</div>
                        <div id="resMeta" style="font-size:14px; font-weight:700; margin-top:6px; color:#fbbf24;">-</div>
                    </div>
                </div>

                <div class="reply-box">
                    <div style="font-size:12px; color:#34d399; font-weight:800; margin-bottom:4px;">💬 الرد التلقائي المقترح للعميل:</div>
                    <div id="resReply"></div>
                </div>

                <div class="bar-wrap">
                    <div style="font-size:12px; color:#94a3b8; font-weight:700; margin-bottom:8px;">توزيع احتمالات النموذج على جميع الأقسام:</div>
                    <div id="scoresList"></div>
                </div>
            </div>
        </div>
    </div>

    <div class="footer">
        تم التطوير بواسطة <b style="color:#fbbf24;">حميد العذيب (Hamed Al-Otheeb)</b> • Smart Ticket Router AI (FastAPI + Arabic NLP) © 2026
    </div>
</div>

<script>
    async function loadMetrics() {
        try {
            const res = await fetch('/api/metrics');
            const data = await res.json();
            if (data.accuracy_percent) {
                document.getElementById('metricsBadge').textContent =
                    `✅ دقة النموذج على بيانات الاختبار: ${data.accuracy_percent}% (${data.total_samples} تذكرة)`;
            }
        } catch (e) {}
    }
    loadMetrics();

    function fillSample(text) {
        document.getElementById('ticketMessage').value = text;
        analyzeTicket();
    }

    async function analyzeTicket() {
        const message = document.getElementById('ticketMessage').value.trim();
        const customer_name = document.getElementById('customerName').value.trim() || 'العميل';
        if (message.length < 3) { alert('يرجى كتابة رسالة عميل واضحة أولاً.'); return; }

        const res = await fetch('/api/analyze', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ customer_name, message })
        });
        const data = await res.json();

        document.getElementById('emptyState').style.display = 'none';
        document.getElementById('resultArea').style.display = 'block';

        document.getElementById('resCategory').textContent = data.category;
        document.getElementById('resPriority').textContent = data.priority;
        document.getElementById('resDept').textContent = data.department;
        document.getElementById('resMeta').textContent = `ثقة ${data.confidence}% • ${data.sla_target}`;
        document.getElementById('resReply').textContent = data.suggested_reply;

        const pCard = document.getElementById('priorityCard');
        pCard.className = 'kpi priority-' + data.priority_level;

        const scoresDiv = document.getElementById('scoresList');
        scoresDiv.innerHTML = '';
        for (const [cat, score] of Object.entries(data.all_scores)) {
            scoresDiv.innerHTML += `
                <div class="bar-item">
                    <div style="display:flex; justify-content:space-between;">
                        <span>${cat}</span><span>${score}%</span>
                    </div>
                    <div class="bar-bg"><div class="bar-fill" style="width:${score}%"></div></div>
                </div>`;
        }
    }
</script>
</body>
</html>
"""


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def home_dashboard():
    """عرض لوحة التحكم العربية الفاخرة عند فتح الرابط الرئيسي."""
    return DASHBOARD_HTML


if __name__ == "__main__":
    print("🚀 السيرفر يعمل الآن:")
    print("   - لوحة التحكم الفاخرة: http://127.0.0.1:8000")
    print("   - توثيق Swagger API:  http://127.0.0.1:8000/docs")
    uvicorn.run(app, host="127.0.0.1", port=8000)