# Customer churn and model evaluation knowledge base

This bilingual FAQ contains concise, factual explanations for the local retrieval assistant. Retrieval should return the relevant topic before an answer is generated.

## English FAQ

### What is customer churn?
Customer churn means a customer stops using a service.

### What is tenure?
Tenure is how long a customer has used the service.

### Why can high monthly fees matter?
High monthly fees can be associated with higher churn risk, although fees alone do not prove that a customer will leave.

### What is a month-to-month contract?
A month-to-month contract can be cancelled monthly.

### Do support calls prove a customer will leave?
No. Support calls are a risk signal, not proof that a customer will leave.

### What does a churn probability mean?
It is a model estimate, not a certainty.

### Name two churn risk signals.
Short tenure and repeated support calls are possible churn risk signals. High monthly fees and flexible contracts can also be relevant signals.

### Can a model guarantee churn?
No, a model cannot guarantee future behavior. It estimates risk from available data.

### What is retrieval augmented generation?
RAG retrieves relevant context before generating an answer.

### Why evaluate a model?
Evaluation measures quality and detects regressions.

## الأسئلة الشائعة باللغة العربية

### ما معنى ترك العملاء؟
هو توقف العميل عن استخدام الخدمة. ويُسمّى ذلك ترك العملاء أو فقدان العميل.

### هل احتمال ترك العميل حقيقة مؤكدة؟
لا، هو تقدير من النموذج وليس تأكيداً. الاحتمال يعبّر عن مستوى الخطر ولا يضمن ما سيحدث.

### ما المقصود بمدة اشتراك العميل؟
هي الفترة التي استخدم فيها العميل الخدمة، وتُسمّى مدة بقاء العميل أو مدة الاشتراك.

### هل كثرة اتصالات الدعم قد تكون إشارة خطر؟
نعم، قد تكون إشارة لكنها لا تثبت المغادرة. يجب النظر إلى عوامل أخرى مع اتصالات الدعم.

### لماذا نهتم برسوم الاشتراك الشهرية؟
قد ترتبط الرسوم المرتفعة بزيادة احتمال ترك الخدمة، لكنها ليست دليلاً قاطعاً بمفردها.

### ما فائدة استرجاع المعلومات RAG؟
يجلب معلومات مرتبطة بالسؤال قبل صياغة الإجابة، مما يساعد على تقديم إجابة مبنية على سياق مناسب.

### هل النموذج يتنبأ بالمستقبل بيقين؟
لا، يقدم تقديراً احتماليا فقط، ولا يستطيع ضمان سلوك العميل في المستقبل.

### ما هي فائدة تقييم النموذج؟
قياس الجودة واكتشاف تراجع الأداء، والتأكد من أن التعديلات لا تقلل من دقة النظام.

### هل العقد الشهري قابل للإلغاء؟
عادة يمكن إلغاؤه على أساس شهري، وفقاً لشروط الخدمة.

### ما معنى مؤشر خطر؟
إشارة قد ترتبط بالمخاطر وليست دليلاً قاطعاً. من أمثلتها قصر مدة الاشتراك أو تكرار اتصالات الدعم.

## Retrieval and safety notes

- Churn indicators describe associations, not certainty or causation.
- A prediction is an estimate and should not be presented as a guarantee.
- The assistant should use the retrieved facts as context and answer in the language of the question.
