# OS-website

أضفت لك أساس عملي يحقق المطلوب بطريقة آمنة:

1. **تنظيف المزودات** عبر فحص المفاتيح وحذف غير الشغال تلقائيًا من الملف الناتج.
2. **ذاكرة معرفة محلية** (Knowledge Store) بدل "تدريب ذاتي" للنماذج المغلقة.
3. **اكتشاف معلومات** من روابط عامة وحفظها للبحث لاحقًا.

> ملاحظة مهمة: النماذج الخارجية (Groq/OpenRouter/HF...) لا يمكن "تدريبها ذاتيًا" من طرفك مباشرة،
> لكن يمكن إعطاؤها ذاكرة طويلة المدى عبر RAG/Knowledge Store كما هو هنا.

## الملفات

- `src/main.py`: أوامر CLI.
- `src/key_manager.py`: فحص المفاتيح لكل مزود مدعوم.
- `src/memory_store.py`: جمع النص من URL وحفظه في SQLite والبحث فيه.
- `providers.json`: قالب مزودات (بدون مفاتيح حقيقية).

## التثبيت

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## الاستخدام

### 1) فحص المفاتيح واستبعاد غير الشغال

ضع مفاتيحك في `providers.json` ثم:

```bash
python src/main.py validate-keys --providers-file providers.json --output-file providers.active.json
```

- الملف الناتج `providers.active.json` يحتوي فقط المزودات الشغالة.

### 2) اكتشاف معلومات من صفحة وحفظها

```bash
python src/main.py ingest-url "https://example.com" --db knowledge.db
```

### 3) البحث في المعلومات المحفوظة

```bash
python src/main.py search "your query" --db knowledge.db --limit 5
```

## ماذا بعد؟

الخطوة التالية هي توصيل هذه الطبقة مع واجهة ويب (Next.js) بحيث:

- المستخدم يختار النموذج بحرية من المزودات الشغالة.
- النظام يحقن نتائج البحث من `knowledge.db` داخل الـ prompt.
- الردود تصبح "تتعلم" عمليًا من المعرفة المضافة حديثًا دون إعادة تدريب النموذج نفسه.
