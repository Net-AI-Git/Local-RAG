---
direction: rtl
---

<div dir="rtl" style="direction: rtl; text-align: right;">

# ארכיטקטורת Agents - מערכת Multi-Agent לשאילתות מורכבות

## תוכן עניינים

1. [סקירה כללית](#סקירה-כללית)
2. [עקרונות עיצוב](#עקרונות-עיצוב)
3. [תרשים זרימה מפורט](#תרשים-זרימה-מפורט)
4. [סוגי Agents](#סוגי-agents)
5. [Self-Consistency Mechanism](#self-consistency-mechanism)
6. [מבנה קבצים](#מבנה-קבצים)
7. [API ו-Interfaces](#api-ו-interfaces)
8. [דוגמאות קוד](#דוגמאות-קוד)
9. [פורמט פלט MD](#פורמט-פלט-md)
10. [ציטוטים וסימוכין](#ציטוטים-וסימוכין)

---

## סקירה כללית

### מטרת המערכת

מערכת ה-Agents אחראית על:
1. **חלוקה למשימות קטנות** - פירוק שאילתת המשתמש לתתי-משימות ממוקדות
2. **ביצוע ממוקד** - כל Agent מתמחה במשימה אחת ספציפית
3. **Self-Consistency** - בדיקת עקביות ואיכות בכל שלב
4. **פלט מסודר** - יצירת מסמך MD מובנה עם כותרות
5. **ציטוטים מדויקים** - הוספת 3 הקטעים הכי רלוונטיים (ללא מסמכי אב)

### עקרונות יסוד

- **Specialization**: כל Agent מתמחה במשימה אחת ספציפית
- **Sequential Execution**: משימות מבוצעות ברצף, כל אחת בונה על קודמתה
- **Self-Consistency**: כל Agent בודק את איכות עבודתו לפני מעבר לשלב הבא
- **State Preservation**: שמירת state בכל שלב למניעת אובדן עבודה
- **Citation Accuracy**: ציטוטים מדויקים של 3 הקטעים הכי רלוונטיים בלבד

---

## עקרונות עיצוב

### 1. Task Decomposition (חלוקה למשימות)

**אסטרטגיה:**
- כל שאילתה מתחלקת למשימות קטנות וממוקדות
- כל משימה מטופלת על ידי Agent מותאם
- תלויות בין משימות מנוהלות באופן מפורש

**קריטריונים לחלוקה:**
- משימה לא תעלה על 500 מילים בתשובה
- כל משימה צריכה להיות עצמאית ככל האפשר
- משימות תלויות מבוצעות ברצף

### 2. Agent Specialization

**כל Agent כולל:**
- **Role Prompt**: הגדרת תפקיד ברורה
- **System Instructions**: הוראות מערכת ספציפיות
- **Output Schema**: מבנה פלט מוגדר מראש
- **Validation Rules**: כללי ולידציה לתשובה

### 3. Self-Consistency Mechanism

**כל Agent מבצע:**
1. **Generation**: יצירת תשובה ראשונית
2. **Self-Review**: בדיקה עצמית של התשובה
3. **Retrieval Verification**: בדיקה שהציטוטים תואמים למקור
4. **Refinement**: שיפור התשובה אם נדרש
5. **Final Validation**: ולידציה סופית לפני מעבר לשלב הבא

---

## תרשים זרימה מפורט

```
┌─────────────────────────────────────────────────────────────┐
│              INPUT: שאילתת משתמש                             │
│         "בנה לי תוכנית ניסוי למבחן גשם"                      │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│         STEP 1: Task Decomposition                           │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ 1.1. ניתוח השאילתה                                    │   │
│  │ 1.2. זיהוי סוג המבחן (גשם)                            │   │
│  │ 1.3. חלוקה למשימות:                                   │   │
│  │     - Task 1: שאילת שאלות רלוונטיות                  │   │
│  │     - Task 2: הוספת קריטריונים להצלחה                 │   │
│  │     - Task 3: הוספת דגשים לפני הבחינה                 │   │
│  │     - Task 4: הוספת טולרנסים למבחן                    │   │
│  │     - Task 5: הוספת דרך הבחינה ותנאים                 │   │
│  └──────────────────────────────────────────────────────┘   │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│         STEP 2: Context Retrieval                            │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ 2.1. יצירת embedding לשאילתה                          │   │
│  │ 2.2. חיפוש במסד הנתונים הווקטורי (Exact Search)      │   │
│  │ 2.3. שליפת top-k chunks רלוונטיים                    │   │
│  │ 2.4. Re-ranking של התוצאות                            │   │
│  │ 2.5. סינון מסמכי אב (Parent Documents)               │   │
│  │ 2.6. בחירת 3 הקטעים הכי רלוונטיים                    │   │
│  └──────────────────────────────────────────────────────┘   │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│         STEP 3: Agent Execution (Sequential)                 │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ TASK 1: Question Generation Agent                    │   │
│  │ ┌──────────────────────────────────────────────────┐ │   │
│  │ │ 3.1.1. זיהוי סוג המבחן (גשם)                    │ │   │
│  │ │ 3.1.2. זיהוי פרמטרים חסרים (אזור אקלימי)         │ │   │
│  │ │ 3.1.3. שאילת שאלות רלוונטיות                     │ │   │
│  │ │ 3.1.4. Self-Consistency Check                     │ │   │
│  │ │ 3.1.5. שמירת תשובה למסמך ביניים                  │ │   │
│  │ └──────────────────────────────────────────────────┘ │   │
│  └───────────────────────┬───────────────────────────────┘   │
│                          │                                    │
│                          ▼                                    │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ TASK 2: Criteria Agent                                │   │
│  │ ┌──────────────────────────────────────────────────┐ │   │
│  │ │ 3.2.1. שליפת קריטריונים להצלחה מהמסמכים          │ │   │
│  │ │ 3.2.2. הוספת קריטריונים רלוונטיים                │ │   │
│  │ │ 3.2.3. Self-Consistency Check                     │ │   │
│  │ │ 3.2.4. שמירת תשובה למסמך ביניים                  │ │   │
│  │ └──────────────────────────────────────────────────┘ │   │
│  └───────────────────────┬───────────────────────────────┘   │
│                          │                                    │
│                          ▼                                    │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ TASK 3: Pre-Test Highlights Agent                    │   │
│  │ ┌──────────────────────────────────────────────────┐ │   │
│  │ │ 3.3.1. שליפת דגשים לפני הבחינה                   │ │   │
│  │ │ 3.3.2. הוספת דגשים רלוונטיים                     │ │   │
│  │ │ 3.3.3. Self-Consistency Check                     │ │   │
│  │ │ 3.3.4. שמירת תשובה למסמך ביניים                  │ │   │
│  │ └──────────────────────────────────────────────────┘ │   │
│  └───────────────────────┬───────────────────────────────┘   │
│                          │                                    │
│                          ▼                                    │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ TASK 4: Tolerance Agent                               │   │
│  │ ┌──────────────────────────────────────────────────┐ │   │
│  │ │ 3.4.1. שליפת טולרנסים למבחן                       │ │   │
│  │ │ 3.4.2. הוספת טולרנסים רלוונטיים                   │ │   │
│  │ │ 3.4.3. Self-Consistency Check                     │ │   │
│  │ │ 3.4.4. שמירת תשובה למסמך ביניים                  │ │   │
│  │ └──────────────────────────────────────────────────┘ │   │
│  └───────────────────────┬───────────────────────────────┘   │
│                          │                                    │
│                          ▼                                    │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ TASK 5: Test Procedure Agent                          │   │
│  │ ┌──────────────────────────────────────────────────┐ │   │
│  │ │ 3.5.1. שליפת דרך הבחינה ותנאים                    │ │   │
│  │ │ 3.5.2. הוספת פרוצדורה מפורטת                     │ │   │
│  │ │ 3.5.3. Self-Consistency Check                     │ │   │
│  │ │ 3.5.4. שמירת תשובה למסמך ביניים                  │ │   │
│  │ └──────────────────────────────────────────────────┘ │   │
│  └───────────────────────┬───────────────────────────────┘   │
└─────────────────────────┼──────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│         STEP 4: Document Assembly                            │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ 4.1. איחוד כל המשימות למסמך MD אחד                   │   │
│  │ 4.2. הוספת כותרות (# ## ###)                        │   │
│  │ 4.3. הוספת ציטוטים בסוף כל סעיף (3 הכי רלוונטיים)   │   │
│  │ 4.4. ולידציה של מבנה MD                              │   │
│  └──────────────────────────────────────────────────────┘   │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│         OUTPUT: קובץ MD מסודר                                │
│  - כותרות מובנות (# ## ###)                                 │
│  - תוכן מפורט לכל משימה                                      │
│  - ציטוטים בסוף כל סעיף (3 הכי רלוונטיים)                  │
└─────────────────────────────────────────────────────────────┘
```

---

## סוגי Agents

### 1. Question Generation Agent

**תפקיד:** שאילת שאלות רלוונטיות למבחן

**דוגמה:** עבור מבחן גשם, הסוכן צריך:
- לזהות שחסר אזור אקלימי
- לשאול: "מה האזור האקלימי שבו רוצים לבחון?"
- לחפש במסמכים מה התנאים באזור האקלימי
- למלא את הקריטריונים לפי האזור

**System Prompt:**
```
אתה סוכן מומחה לשאילת שאלות רלוונטיות למבחנים.
תפקידך:
1. לזהות פרמטרים חסרים במבחן
2. לשאול שאלות ממוקדות
3. לחפש במסמכים את התשובות
4. למלא את הקריטריונים לפי התשובות

דוגמה: עבור מבחן גשם, אם לא צוין אזור אקלימי:
- שאל: "מה האזור האקלימי?"
- חפש במסמכים את התנאים באזור
- מלא את הקריטריונים בהתאם
```

**Output Schema:**
```json
{
  "questions": [
    {
      "question": "מה האזור האקלימי?",
      "reason": "נדרש לקבוע תנאי גשם לפי אזור",
      "answer_found": true,
      "answer": "אזור A1 - תנאים: X מ"מ/שעה, Y דקות"
    }
  ],
  "parameters_filled": {
    "climatic_zone": "A1",
    "rainfall_rate": "X mm/h",
    "duration": "Y minutes"
  }
}
```

### 2. Criteria Agent

**תפקיד:** הוספת קריטריונים להצלחה

**System Prompt:**
```
אתה סוכן מומחה לקריטריונים להצלחה במבחנים.
תפקידך:
1. לשלוף מהמסמכים את כל הקריטריונים להצלחה
2. להוסיף אותם בצורה מסודרת
3. לוודא שכל קריטריון רלוונטי למבחן הספציפי
```

**Output Schema:**
```json
{
  "success_criteria": [
    {
      "criterion": "הגוף יעמוד בבדיקה ללא נזק",
      "source": "Method 506.7, Section 4.2.1",
      "page": 42
    }
  ]
}
```

### 3. Pre-Test Highlights Agent

**תפקיד:** הוספת דגשים לפני הבחינה

**System Prompt:**
```
אתה סוכן מומחה לדגשים לפני מבחנים.
תפקידך:
1. לשלוף מהמסמכים את כל הדגשים לפני הבחינה
2. להוסיף אותם בצורה מסודרת
3. לוודא שכל דגש רלוונטי למבחן הספציפי
```

### 4. Tolerance Agent

**תפקיד:** הוספת טולרנסים למבחן

**System Prompt:**
```
אתה סוכן מומחה לטולרנסים במבחנים.
תפקידך:
1. לשלוף מהמסמכים את כל הטולרנסים למבחן
2. להוסיף אותם בצורה מסודרת
3. לוודא שכל טולרנס רלוונטי למבחן הספציפי
```

### 5. Test Procedure Agent

**תפקיד:** הוספת דרך הבחינה ותנאים

**System Prompt:**
```
אתה סוכן מומחה לפרוצדורות מבחנים.
תפקידך:
1. לשלוף מהמסמכים את דרך הבחינה
2. לשלוף את התנאים הנדרשים
3. להוסיף אותם בצורה מסודרת ומפורטת
```

---

## Self-Consistency Mechanism

### שלב 1: Generation

כל Agent יוצר תשובה ראשונית על בסיס:
- Context שנשלף מהמסמכים
- System Prompt מותאם
- Output Schema מוגדר

### שלב 2: Self-Review

כל Agent מבצע בדיקה עצמית:

```python
def self_review(agent_response: str, context: List[RetrievedChunk]) -> ReviewResult:
    """
    בדיקה עצמית של התשובה
    """
    review_prompt = f"""
    בדוק את התשובה הבאה:
    {agent_response}
    
    שאלות לבדיקה:
    1. האם התשובה עונה על המשימה?
    2. האם התשובה מבוססת על המסמכים?
    3. האם יש סתירות פנימיות?
    4. האם התשובה שלמה?
    
    אם יש בעיות, תקן את התשובה.
    """
    
    reviewed_response = llm.generate(review_prompt)
    return ReviewResult(
        original=agent_response,
        reviewed=reviewed_response,
        issues_found=issues,
        fixed=True if issues else False
    )
```

### שלב 3: Retrieval Verification

בדיקה שהציטוטים תואמים למקור:

```python
def verify_citations(
    response: str,
    citations: List[Citation],
    retrieved_chunks: List[RetrievedChunk]
) -> VerificationResult:
    """
    בדיקה שהציטוטים תואמים למקור
    """
    for citation in citations:
        # מציאת chunk רלוונטי
        chunk = find_chunk_by_id(citation.chunk_id, retrieved_chunks)
        
        # בדיקה שהציטוט תואם
        if not verify_citation_match(citation.text, chunk.text):
            return VerificationResult(
                valid=False,
                invalid_citations=[citation]
            )
    
    return VerificationResult(valid=True)
```

### שלב 4: Refinement

אם נמצאו בעיות, שיפור התשובה:

```python
def refine_response(
    response: str,
    review_result: ReviewResult,
    verification_result: VerificationResult
) -> str:
    """
    שיפור התשובה אם נדרש
    """
    if review_result.issues_found or not verification_result.valid:
        refinement_prompt = f"""
        תקן את התשובה הבאה לפי הבעיות שנמצאו:
        
        תשובה מקורית:
        {response}
        
        בעיות:
        {review_result.issues}
        {verification_result.invalid_citations}
        
        תן תשובה מתוקנת.
        """
        return llm.generate(refinement_prompt)
    
    return response
```

### שלב 5: Final Validation

ולידציה סופית לפני מעבר לשלב הבא:

```python
def final_validation(
    response: str,
    task_description: str,
    output_schema: Dict
) -> ValidationResult:
    """
    ולידציה סופית של התשובה
    """
    validation_prompt = f"""
    בדוק שהתשובה הבאה:
    1. עונה על המשימה: {task_description}
    2. תואמת למבנה: {output_schema}
    3. שלמה ומדויקת
    
    תשובה:
    {response}
    
    האם התשובה תקינה? (כן/לא + הסבר)
    """
    
    validation_result = llm.generate(validation_prompt)
    return ValidationResult(
        valid=is_valid(validation_result),
        feedback=validation_result
    )
```

---

## מבנה קבצים

```
src/
├── agents/
│   ├── __init__.py
│   ├── base_agent.py              # Base class לכל Agents
│   ├── agent_factory.py           # Factory ליצירת Agents
│   ├── task_decomposer.py         # חלוקה למשימות
│   ├── agent_orchestrator.py      # ניהול רצף Agents
│   │
│   ├── question_agent.py          # Question Generation Agent
│   ├── criteria_agent.py          # Criteria Agent
│   ├── highlights_agent.py        # Pre-Test Highlights Agent
│   ├── tolerance_agent.py         # Tolerance Agent
│   ├── procedure_agent.py         # Test Procedure Agent
│   │
│   ├── self_consistency.py        # Self-Consistency Mechanism
│   │   ├── self_review.py
│   │   ├── citation_verifier.py
│   │   ├── response_refiner.py
│   │   └── final_validator.py
│   │
│   └── output_formatter.py        # פורמט MD וציטוטים
│       ├── md_formatter.py
│       └── citation_formatter.py
```

---

## API ו-Interfaces

### Task Decomposer API

```python
class TaskDecomposer:
    def decompose(
        self,
        user_query: str,
        context: List[RetrievedChunk]
    ) -> List[Task]:
        """
        חלוקת שאילתה למשימות קטנות
        
        Returns:
            List[Task]: רשימת משימות עם תלויות
        """
```

### Base Agent API

```python
class BaseAgent:
    def __init__(
        self,
        role: str,
        system_prompt: str,
        output_schema: Dict
    ):
        """אתחול Agent עם תפקיד והוראות"""
    
    def execute(
        self,
        task: Task,
        context: List[RetrievedChunk],
        previous_results: List[AgentResult]
    ) -> AgentResult:
        """
        ביצוע משימה
        
        Args:
            task: המשימה לביצוע
            context: Context רלוונטי
            previous_results: תוצאות ממשימות קודמות
            
        Returns:
            AgentResult: תוצאה עם Self-Consistency checks
        """
    
    def _generate_response(
        self,
        task: Task,
        context: List[RetrievedChunk]
    ) -> str:
        """יצירת תשובה ראשונית"""
    
    def _self_consistency_check(
        self,
        response: str,
        context: List[RetrievedChunk]
    ) -> ConsistencyResult:
        """בדיקת Self-Consistency"""
```

### Agent Orchestrator API

```python
class AgentOrchestrator:
    def execute_tasks(
        self,
        tasks: List[Task],
        context: List[RetrievedChunk]
    ) -> Document:
        """
        ביצוע רצף משימות
        
        Returns:
            Document: מסמך MD מובנה עם כל המשימות
        """
```

---

## דוגמאות קוד

### דוגמה 1: Task Decomposition

```python
from src.agents.task_decomposer import TaskDecomposer

decomposer = TaskDecomposer()

user_query = "בנה לי תוכנית ניסוי למבחן גשם"
context = retrieve_context(user_query)

tasks = decomposer.decompose(user_query, context)

# Output:
# [
#   Task(id=1, type="question_generation", description="שאילת שאלות רלוונטיות"),
#   Task(id=2, type="criteria", description="הוספת קריטריונים להצלחה"),
#   Task(id=3, type="highlights", description="הוספת דגשים לפני הבחינה"),
#   Task(id=4, type="tolerance", description="הוספת טולרנסים למבחן"),
#   Task(id=5, type="procedure", description="הוספת דרך הבחינה ותנאים")
# ]
```

### דוגמה 2: Agent Execution

```python
from src.agents.question_agent import QuestionAgent

agent = QuestionAgent(
    role="מומחה לשאילת שאלות רלוונטיות",
    system_prompt="אתה סוכן מומחה...",
    output_schema={
        "questions": [...],
        "parameters_filled": {...}
    }
)

task = tasks[0]  # Question Generation Task
result = agent.execute(task, context, [])

# result.content: התשובה
# result.citations: 3 הקטעים הכי רלוונטיים
# result.consistency_checks: תוצאות Self-Consistency
```

### דוגמה 3: Self-Consistency Check

```python
from src.agents.self_consistency import SelfConsistencyChecker

checker = SelfConsistencyChecker()

result = agent.execute(task, context, [])

# Self-Consistency Check
consistency_result = checker.check(
    response=result.content,
    context=context,
    citations=result.citations
)

if not consistency_result.valid:
    # Refinement
    refined_response = checker.refine(
        response=result.content,
        issues=consistency_result.issues
    )
    result.content = refined_response
```

### דוגמה 4: Document Assembly

```python
from src.agents.output_formatter import MDFormatter

formatter = MDFormatter()

# איחוד כל המשימות
document = formatter.assemble_document(
    tasks=tasks,
    results=all_results
)

# Output: קובץ MD מסודר
# # תוכנית ניסוי למבחן גשם
# 
# ## שאלות רלוונטיות
# ...
# 
# ## קריטריונים להצלחה
# ...
```

---

## פורמט פלט MD

### מבנה כללי

```markdown
# [כותרת ראשית - שם המבחן/המשימה]

## [כותרת משנה - משימה 1]

[תוכן המשימה]

### ציטוטים
1. [ציטוט 1 - הקטע הכי רלוונטי]
2. [ציטוט 2]
3. [ציטוט 3]

---

## [כותרת משנה - משימה 2]

[תוכן המשימה]

### ציטוטים
1. [ציטוט 1]
2. [ציטוט 2]
3. [ציטוט 3]

---
```

### דוגמה מלאה

```markdown
# תוכנית ניסוי למבחן גשם

## שאלות רלוונטיות

לפני בניית תוכנית הניסוי, יש צורך להבהיר מספר פרמטרים:

1. **אזור אקלימי**: מה האזור האקלימי שבו רוצים לבחון את הגוף?
   - לפי האזור האקלימי נקבעים תנאי הגשם (מ"מ/שעה, משך זמן)
   - אזור A1: 100-150 מ"מ/שעה, 30 דקות
   - אזור B1: 50-100 מ"מ/שעה, 60 דקות

2. **סוג הגוף**: מה סוג הגוף הנבדק?
   - גוף אלקטרוני
   - גוף מכני
   - גוף משולב

### ציטוטים
1. "Method 506.7 - Rain Test: תנאי הגשם נקבעים לפי האזור האקלימי. אזור A1 דורש 100-150 מ"מ/שעה למשך 30 דקות." (Method 506.7, Section 4.1.2, Page 42)
2. "טבלת אזורים אקלימיים: אזור A1 - תנאים: 100-150 מ"מ/שעה, 30 דקות. אזור B1 - תנאים: 50-100 מ"מ/שעה, 60 דקות." (Method 506.7, Table 4.1, Page 43)
3. "בחירת אזור אקלימי: יש לבחור את האזור האקלימי לפי מיקום הפריסה הצפוי של הגוף." (Method 506.7, Section 4.1.1, Page 41)

---

## קריטריונים להצלחה

המבחן נחשב מוצלח אם:

1. הגוף עומד בבדיקה ללא נזק פיזי
2. כל הפונקציות של הגוף פועלות תקין לאחר המבחן
3. אין חדירת מים לאזורים מוגנים
4. הגוף עומד בכל התנאים שנקבעו במפרט

### ציטוטים
1. "קריטריון הצלחה: הגוף יעמוד בבדיקה ללא נזק פיזי, וכל הפונקציות יפעלו תקין לאחר המבחן." (Method 506.7, Section 5.2.1, Page 55)
2. "חדירת מים: אין לאפשר חדירת מים לאזורים מוגנים של הגוף." (Method 506.7, Section 5.2.2, Page 56)
3. "בדיקת פונקציונליות: יש לבדוק שכל הפונקציות פועלות תקין לאחר המבחן." (Method 506.7, Section 5.2.3, Page 57)

---

## דגשים לפני הבחינה

לפני ביצוע המבחן, יש לשים לב לדברים הבאים:

1. **הכנת הגוף**: יש לוודא שהגוף מוכן למבחן (כל החיבורים תקינים, כל הפונקציות פועלות)
2. **הכנת המתקן**: יש לוודא שהמתקן מוכן (מערכת הגשם פועלת, מדידות תקינות)
3. **תנאי סביבה**: יש לוודא שתנאי הסביבה תואמים (טמפרטורה, לחות)

### ציטוטים
1. "הכנת הגוף: לפני המבחן, יש לוודא שהגוף מוכן - כל החיבורים תקינים, כל הפונקציות פועלות." (Method 506.7, Section 6.1.1, Page 60)
2. "הכנת המתקן: יש לוודא שהמתקן מוכן - מערכת הגשם פועלת, מדידות תקינות." (Method 506.7, Section 6.1.2, Page 61)
3. "תנאי סביבה: יש לוודא שתנאי הסביבה תואמים - טמפרטורה 20-25°C, לחות 50-70%." (Method 506.7, Section 6.1.3, Page 62)

---

## טולרנסים למבחן

הטולרנסים המותרים במבחן:

1. **עוצמת גשם**: ±5% מהערך הנדרש
2. **משך זמן**: ±2 דקות מהזמן הנדרש
3. **טמפרטורה**: ±2°C מהטמפרטורה הנדרשת
4. **לחות**: ±5% מהלחות הנדרשת

### ציטוטים
1. "טולרנס עוצמת גשם: ±5% מהערך הנדרש." (Method 506.7, Section 7.1.1, Page 65)
2. "טולרנס משך זמן: ±2 דקות מהזמן הנדרש." (Method 506.7, Section 7.1.2, Page 66)
3. "טולרנס טמפרטורה ולחות: ±2°C לטמפרטורה, ±5% ללחות." (Method 506.7, Section 7.1.3, Page 67)

---

## דרך הבחינה ותנאים

### פרוצדורה

1. **הכנה**: הכנת הגוף והמתקן
2. **מדידות ראשוניות**: ביצוע מדידות לפני המבחן
3. **הפעלת המבחן**: הפעלת מערכת הגשם לפי התנאים
4. **ניטור**: ניטור רציף של התנאים במהלך המבחן
5. **מדידות סופיות**: ביצוע מדידות לאחר המבחן
6. **בדיקת פונקציונליות**: בדיקה שכל הפונקציות פועלות

### תנאים

- **טמפרטורה**: 20-25°C
- **לחות**: 50-70%
- **עוצמת גשם**: לפי האזור האקלימי
- **משך זמן**: לפי האזור האקלימי

### ציטוטים
1. "פרוצדורת המבחן: 1. הכנה, 2. מדידות ראשוניות, 3. הפעלת המבחן, 4. ניטור, 5. מדידות סופיות, 6. בדיקת פונקציונליות." (Method 506.7, Section 8.1, Page 70)
2. "תנאי סביבה: טמפרטורה 20-25°C, לחות 50-70%." (Method 506.7, Section 8.2, Page 71)
3. "ניטור רציף: יש לבצע ניטור רציף של התנאים במהלך המבחן." (Method 506.7, Section 8.3, Page 72)
```

---

## ציטוטים וסימוכין

### כללי ציטוט

1. **מספר ציטוטים**: בדיוק 3 ציטוטים בסוף כל סעיף
2. **סינון מסמכי אב**: לא לכלול ציטוטים ממסמכי אב (Parent Documents)
3. **רלוונטיות**: רק הקטעים הכי רלוונטיים למשימה
4. **פורמט**: `"[טקסט מצוטט]" (מקור, סעיף, עמוד)`

### אלגוריתם בחירת ציטוטים

```python
def select_top_citations(
    task: Task,
    retrieved_chunks: List[RetrievedChunk],
    exclude_parent_docs: bool = True
) -> List[Citation]:
    """
    בחירת 3 הקטעים הכי רלוונטיים
    
    Args:
        task: המשימה
        retrieved_chunks: כל ה-chunks שנשלפו
        exclude_parent_docs: האם לסנן מסמכי אב
        
    Returns:
        List[Citation]: 3 הקטעים הכי רלוונטיים
    """
    # סינון מסמכי אב
    if exclude_parent_docs:
        chunks = [
            chunk for chunk in retrieved_chunks
            if not chunk.metadata.get("is_parent_document", False)
        ]
    else:
        chunks = retrieved_chunks
    
    # דירוג לפי רלוונטיות למשימה
    scored_chunks = []
    for chunk in chunks:
        score = calculate_relevance_score(task, chunk)
        scored_chunks.append((chunk, score))
    
    # מיון לפי ציון
    scored_chunks.sort(key=lambda x: x[1], reverse=True)
    
    # בחירת 3 הראשונים
    top_3 = scored_chunks[:3]
    
    # המרה ל-Citations
    citations = []
    for chunk, score in top_3:
        citation = Citation(
            text=chunk.text[:200] + "...",  # 200 תווים ראשונים
            source=chunk.metadata.get("file_name", "Unknown"),
            section=chunk.metadata.get("section_path", ""),
            page=chunk.metadata.get("page_number", 0)
        )
        citations.append(citation)
    
    return citations
```

### פורמט ציטוט

```python
class Citation:
    def __init__(
        self,
        text: str,
        source: str,
        section: str,
        page: int
    ):
        self.text = text
        self.source = source
        self.section = section
        self.page = page
    
    def format(self) -> str:
        """פורמט ציטוט ל-MD"""
        return f'"{self.text}" ({self.source}, {self.section}, Page {self.page})'
```

---

## סיכום - Checklist למתכנת

### לפני התחלה:
- [ ] הבנת ארכיטקטורת Agents
- [ ] הגדרת System Prompts לכל Agent
- [ ] הגדרת Output Schemas

### יישום - Core:
- [ ] יצירת `base_agent.py`
- [ ] יצירת `task_decomposer.py`
- [ ] יצירת `agent_orchestrator.py`
- [ ] יצירת `agent_factory.py`

### יישום - Agents:
- [ ] יצירת `question_agent.py`
- [ ] יצירת `criteria_agent.py`
- [ ] יצירת `highlights_agent.py`
- [ ] יצירת `tolerance_agent.py`
- [ ] יצירת `procedure_agent.py`

### יישום - Self-Consistency:
- [ ] יצירת `self_review.py`
- [ ] יצירת `citation_verifier.py`
- [ ] יצירת `response_refiner.py`
- [ ] יצירת `final_validator.py`

### יישום - Output:
- [ ] יצירת `md_formatter.py`
- [ ] יצירת `citation_formatter.py`
- [ ] בדיקת פורמט MD

### בדיקות:
- [ ] Unit tests לכל Agent
- [ ] Integration test לתהליך מלא
- [ ] בדיקת Self-Consistency
- [ ] בדיקת פורמט MD

---

## שאלות נפוצות (FAQ)

**Q: כמה Agents צריך ליצור?**  
A: תלוי בסוג השאילתה. לכל סוג משימה - Agent נפרד.

**Q: מה אם Agent נכשל?**  
A: Self-Consistency Mechanism יזהה את הבעיה וינסה לתקן. אם לא מצליח, המערכת תדווח על שגיאה.

**Q: איך בוחרים את 3 הציטוטים?**  
A: לפי ציון רלוונטיות למשימה, ללא מסמכי אב.

**Q: מה אם יש יותר מ-3 ציטוטים רלוונטיים?**  
A: בוחרים את 3 הכי רלוונטיים לפי ציון.

**Q: איך Self-Consistency עובד?**  
A: כל Agent בודק את התשובה שלו לפני מעבר לשלב הבא. אם יש בעיות, הוא מתקן.

---

## גרסאות

- **v1.0** (נוכחי): ארכיטקטורה מלאה עם Self-Consistency
- **v0.1**: טמפלייט ראשוני

---

**לשאלות נוספות או הבהרות, פנה למנהל הפרויקט.**

</div>
