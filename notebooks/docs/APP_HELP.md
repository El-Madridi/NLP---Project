# CodeSwitch AI
## Run the app / تشغيل التطبيق
تشغيل افتح اشغل استخدم البرنامج التطبيق الديمو ابدأ استخدام run launch start demo analyze
من مجلد المشروع شغّل python app.py أو افتح notebooks/setup/Run_Demo.cmd. اختار الموديلات واكتب النص واضغط Analyze.
Run python app.py from the project folder or open notebooks/setup/Run_Demo.cmd. Select models, enter text and press Analyze.
## Compare / المقارنة
ازاي اقارن مقارنة الموديلات compare models results side by side
من Compare models اختار أكثر من موديل ثم اضغط Analyze عشان تشوف نتائجهم لنفس النص جنب بعض.
Select several entries under Compare models and press Analyze to compare their outputs on the same input.
## Language labels / رموز اللغة
AR EN OTHER لغة اللغات كلمات الرموز معنى tags labels language
AR للعربي والفرانكو، وEN للإنجليزي، وOTHER للأسماء والرموز والترقيم والحالات غير المحسومة.
AR covers Arabic and Franco, EN covers English, and OTHER covers names, symbols, punctuation and unresolved tokens.
## Sentiment / المشاعر
مشاعر معنى ايجابي سلبي محايد positive negative neutral sentiment label
توقع المشاعر يخص الجملة كلها. الفئات إيجابي وسلبي ومحايد، واستخدمنا التغريدات الموضوعية كتقريب للمحايد.
Sentiment applies to the whole input. Classes are positive, negative and neutral. Objective tweets serve as a neutral proxy.
## Confidence / الثقة
ثقة نسبه درجة احتمالات confidence score percent probability
الدرجات ناتج Softmax وغير معايرة. الدرجة العالية لا تضمن صحة التصنيف.
Scores are uncalibrated softmax outputs. A high score does not guarantee a correct prediction.
## Franco / تطبيع الفرانكو
تطبيع فرانكو الفرانكو احول أكتب اكتب تحويل الكتابة حروف normalization franco arabizi 3ayez 7aga preprocessing
اختار XLM-R v2 لتوحيد تهجئات فرانكو زي 3ayez و7aga وتقليل تكرار الحروف. القاموس محدود والكلمات المجهولة ممكن تفضل زي ما هي.
Select XLM-R v2 to normalize spellings such as 3ayez and 7aga and reduce stretched letters. The dictionary leaves unknown words largely unchanged.
## Length limits / حدود الطول
حد طول عدد كام كلمة نص طويل طول الجملة truncation limit length tokens
التطبيق بيحلل أول 100 كلمة أو رمز. XLM-R كمان له حد 256 جزء كلمة، فممكن يستبعد نهاية النص.
The app uses at most 100 tokens. XLM-R also allows up to 256 subword tokens and can omit the end.
## Joint training / التدريب المشترك
مشترك الفرق منفصل تدريب طبقات joint multi separate encoder layers training
المنفصل بيدرّب نسخة من الطبقة الأخيرة لكل مهمة. المشترك بيدرّب نفس الطبقة للمهمتين. أول 11 طبقة من XLM-R ثابتة.
Separate training tunes a copy of the final layer per task. Joint training shares that layer. The first 11 XLM-R layers stay frozen.
## Sentiment performance / أفضل نتيجة مشاعر
أفضل احسن موديل المشاعر نتيجة دقة F1 imbalance adjusted best model performance score
على ASTD حقق Two layers المختار بالتحقق 59.71% للمشاعر في تشغيل واحد، ومتوسطه 58.67% عبر ثلاث بذور. حقق Adjusted نسبة 59.26%.
On modified ASTD, the validation-selected Two layers run reached 59.71% sentiment macro-F1, averaging 58.67% over three seeds. Adjusted scored 59.26%.
## Annotation / تصنيف الفريق
عينة العينة تصنيف نصنف الفريق تصنيف يدوي اتفاق كابا annotation samples kappa human
افتح notebooks/setup/Run_Annotation.cmd وصنّف العينة بكود مستقل قبل مشاهدة المسودة. استخدم مقارنة لقياس الاتفاق بين مصنفين بشريين.
Open notebooks/setup/Run_Annotation.cmd and label the sample independently before viewing suggestions. Compare two human annotations to measure agreement.
## Sources / البيانات
مصدر مصادر الداتا بيانات البيانات جبتوا جايبين datasets dataset data sources ASTD Sabty TUNIZI
استخدمنا EESA لتجربة منفصلة للمشاعر المصرية المختلطة. استخدمنا Sabty للغة وASTD للمشاعر. تعليقات TUNIZI التونسية اختبار خارجي منفصل عن التدريب.
EESA supplies the separate Egyptian mixed-language sentiment experiment. Sabty supplies language tags and ASTD supplies sentiment. Tunisian TUNIZI comments form an external evaluation set.
## Research / تجربة البحث
بحث البحث بونص تجربة تبديل robustness research bonus switching
بنستبدل نسب مختلفة من الكلمات القابلة للترجمة بكلمات إنجليزية. راجع outputs/research/robustness.csv لنتائج المشاعر.
The experiment translates different fractions of eligible words into English. See outputs/research/robustness.csv for sentiment scores.

## External test / اختبار اللهجة التونسية
تونسي تونسية تونسيه التونسي التونسية TUNIZI external dialect
العينة الخارجية فيها 300 تعليق تونسي من TUNIZI. فشل الموديل v2 في تصنيف مشاعر العينة، ومعظم توقعاته كانت محايدة رغم إن التصنيفات الأصلية إيجابية وسلبية فقط.
The external set contains 300 Tunisian comments from TUNIZI. The v2 model scored zero correct sentiment predictions and mostly returned neutral on this binary dataset.
## Switching study results / نتائج تجربة التبديل
نتائج البحث التجربة تبديل خلط النسب switching study results robustness translations eligible words
جرّبنا 5 نسب تبديل على 350 تغريدة. عند استبدال كل الكلمات المؤهلة تراجع مؤشر المشاعر 4.29 نقطة للنسخة المعدّلة و1.21 نقطة لنسخة v2.
We tested five rates on 350 tweets. Replacing all eligible words reduced sentiment macro-F1 by 4.29 points for Adjusted and 1.21 points for v2.
## V2 tuning / إعدادات التدريب
معدل التعلم إعدادات تجارب learning rate tuning hyperparameters
اختار التحقق معدل تعلم 0.00001 من ثلاثة معدلات. حققت v2 على الاختبار 91.79% لتحديد اللغة و56.52% للمشاعر بمقياس Macro-F1.
Validation selected 0.00001 from three learning rates. On the test set, v2 reached 91.79% language and 56.52% sentiment macro-F1.
## Batch analysis / تحليل الملفات
رفع ملف ملفات دفعة تنزيل تصدير تحميل CSV TXT batch upload export download
ارفع ملف UTF-8 بصيغة TXT بسطر لكل جملة أو CSV بعمود text. اختر الموديلات واضغط Analyze ثم نزّل النتائج. الحد 50 سطرًا.
Upload UTF-8 TXT with one sentence per line or CSV with a text column. Select models, click Analyze and download results. The limit is 50 rows.
## Two layers / آخر طبقتين
two layers top two seed طبقتين بذرة
نسخة Two layers تدرب آخر طبقتين ورأسي التصنيف. نختار البذرة الأعلى في Macro-F1 للمشاعر على بيانات التحقق.
Two layers tunes the last two layers and both heads. Validation sentiment macro-F1 determines the seed.
## Egyptian comments / تعليقات مصرية
EESA Egyptian comments مصرية تعليقات
نموذج EESA متخصص في مشاعر التعليقات المصرية المختلطة فقط ولا يعرض تصنيف الكلمات. بلغ Macro-F1 على اختباره 66.11%.
EESA predicts sentiment only for mixed Egyptian comments. Test macro-F1 was 66.11% on its own test split.
## Evaluation files / ملفات الاتفاق
تقييم اتفاق اختلافات النهائي FINAL agreement evaluation files
شغل notebooks/setup/Run_Evaluate.cmd بعد حفظ ملفي التصنيف المستقلين. راجع الاختلافات واحفظ النسخة المحسومة باسم labels_FINAL.jsonl ثم شغّله مجددًا.
Run notebooks/setup/Run_Evaluate.cmd after saving two independent files. Resolve disagreements, save labels_FINAL.jsonl and run it again.
## Token colours / ألوان الكلمات
ألوان لون التبديل مؤشر سهم colours colors arrow badges
تعرض الشارات الكلمات ورموز اللغة. يشير السهم إلى تغير متوقع بين AR وEN مع تجاوز OTHER.
Badges show tokens and labels. An arrow marks a predicted switch between AR and EN across any OTHER tokens.
## Additional models / النماذج الإضافية
linear logistic regression TF-IDF baseline character cnn bilstm unicode v3 experimental خطي حروف موديلات إضافية
المصنّف الخطي يستخدم أجزاء من الحروف لكل كلمة أو جملة. يضيف BiLSTM سياق الجملة مع شبكة حروف Unicode. النموذج v3 اتدرب باستخدام قواعد تهجئة تجريبية. راجع الكلمات غير المعروفة.
The linear classifier uses character n-grams for each word or sentence. BiLSTM combines context with a Unicode CNN. Experimental v3 was trained with rules that can change unknown spellings.
## Evidence / إجابات المساعد
Qwen retrieval generation synthesis answers sources توليد مصادر المساعد
يرتب Qwen جمل الدليل. لتجميع إجابة فعّل Qwen synthesis وافصل الأسئلة بعلامة استفهام. إذا حُذفت معلومة أو أُضيفت جملة جديدة يعرض المساعد النص المسترجع.
Qwen orders guide sentences. Enable Qwen synthesis and use question marks between questions to combine answers. Missing or added sentences trigger a full evidence fallback.
