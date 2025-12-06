---
direction: rtl
---

<div dir="rtl" style="direction: rtl; text-align: right;">

# ארכיטקטורת Retrievers - לב המערכת

## סקירה כללית

מודול ה-Retrievers הוא **הלב של המערכת** - הוא אחראי על שליפת ה-context הרלוונטי ביותר לשאילתות המשתמש. המערכת תומכת ב-retrievers מ-**LangChain** ו-**LlamaIndex**, עם יכולת Fusion ו-Re-ranking מתקדמת. **איכות ודיוק הם עדיפות עליונה** - זמן עיבוד אינו מגבלה.

### עקרונות יסוד

- **דיוק מקסימלי**: Exact Search 100% - חיפוש על כל מסד הנתונים
- **Query Intelligence**: עיבוד חכם של שאילתות מורכבות
- **Contextual Understanding**: הבנה עמוקה של הקשר
- **Fusion**: שילוב תוצאות ממספר retrievers
- **Re-ranking**: דירוג מחדש של תוצאות לפי רלוונטיות עמוקה
- **Multi-Stage Retrieval**: מספר שלבים של חיפוש והעמקה
- **Contextual Understanding**: הבנה עמוקה של הקשר
- **Query Intelligence**: עיבוד חכם של שאילתות

---

## החלטות ארכיטקטוריות

### 1. Exact Search 100%

**החלטה**: חיפוש על כל מסד הנתונים בכל שאילתה, ללא index או קיצורי דרך.

**הצדקה**:
- דיוק מקסימלי הוא עדיפות עליונה
- מוכנים לספוג זמן עיבוד ארוך יותר
- מבטיחים שלא נפספס תוצאות רלוונטיות

**השלכות**:
- זמן עיבוד: ~0.5-2 שניות ל-100k chunks (תלוי ב-hardware)
- אין שימוש ב-HNSW או IVF indexes לחיפוש
- Milvus יבצע Linear Search על כל ה-vectors

### 2. Re-ranking

**החלטה**: שימוש ב-Re-ranker על כל תוצאות החיפוש.

**הצדקה**:
- גם עם Exact Search, Re-ranker משפר דיוק
- Cross-encoder מספק הבנה סמנטית עמוקה יותר מ-similarity search
- מאפשר שילוב מספר קריטריונים (similarity + metadata match + היררכיה)

**תהליך**:
1. Exact Search → מחזיר top-100/200 chunks
2. Re-ranker → מדרג מחדש לפי רלוונטיות עמוקה
3. מחזיר top-10/20 chunks הסופיים

### 3. Fusion Strategy - RRF

**החלטה**: שימוש ב-**Reciprocal Rank Fusion (RRF)** לשילוב תוצאות ממספר retrievers.

**הצדקה**:
- יציב ולא תלוי בקנה מידה של ציונים
- נפוץ ומוכח בתעשייה
- פשוט ליישום

**נוסחה**:
```
RRF_score(d) = Σ [1 / (k + rank_i(d))]
```
כאשר:
- `d` = document/chunk
- `rank_i(d)` = דירוג ה-document ב-retriever i
- `k` = קבוע (בדרך כלל 60)

---

## Retrievers נבחרים

### מ-LangChain

#### 1. **Contextual Compression Retriever** ⭐⭐⭐
- **תיאור**: דחיסה קונטקסטואלית של תוצאות - משתמש ב-LLM כדי לסנן מידע לא רלוונטי ולשפר את הרלוונטיות
- **יתרונות**: 
  - מסיר רעש מתוצאות
  - משפר רלוונטיות משמעותית
  - מתאים למסמכים ארוכים
- **שימוש**: שאילתות מורכבות שדורשות הבנה עמוקה
- **זמן עיבוד**: +1-3 שניות (תלוי ב-LLM)
- **Wrapper**: `ContextualCompressionRetrieverWrapper`

#### 2. **Multi-Query Retriever** ⭐⭐⭐
- **תיאור**: יוצר מספר גרסאות של השאילתה ומבצע חיפוש על כל אחת
- **יתרונות**:
  - מכסה פרשנויות שונות של השאילתה
  - משפר recall משמעותית
  - מתאים לשאילתות מעורפלות
- **שימוש**: שאילתות שניתן לפרש בדרכים שונות
- **זמן עיבוד**: x3-5 (תלוי במספר שאילתות)
- **Wrapper**: `MultiQueryRetrieverWrapper`

#### 3. **Query Decomposition Retriever** ⭐⭐
- **תיאור**: מפרק שאילתות מורכבות לתת-שאילתות ומשלב תוצאות
- **יתרונות**:
  - מתמודד עם שאילתות מורכבות
  - מבצע חיפוש ממוקד לכל חלק
- **שימוש**: שאילתות עם מספר חלקים/תנאים
- **Wrapper**: `QueryDecompositionRetrieverWrapper`

---

### מ-LlamaIndex

#### 1. **Recursive Retriever** ⭐⭐⭐
- **תיאור**: חיפוש רקורסיבי - אם לא מוצא מספיק תוצאות, מרחיב את החיפוש
- **יתרונות**:
  - מבטיח כיסוי מלא
  - מתאים למסמכים עם היררכיה מורכבת
  - גמישות גבוהה
- **שימוש**: שאילתות שדורשות כיסוי מקיף
- **Wrapper**: `RecursiveRetrieverWrapper`

#### 2. **Sentence Window Retriever** ⭐⭐⭐
- **תיאור**: מוצא משפטים רלוונטיים ומוסיף הקשר מסביב (חלון)
- **יתרונות**:
  - דיוק גבוה מאוד
  - מספק הקשר מלא
  - מתאים למסמכים ארוכים
- **שימוש**: שאילתות ספציפיות שדורשות הקשר מדויק
- **Wrapper**: `SentenceWindowRetrieverWrapper`

#### 3. **Knowledge Graph Retriever** ⭐⭐⭐
- **תיאור**: חיפוש מבוסס גרף ידע - מוצא קשרים בין ישויות
- **יתרונות**:
  - הבנה עמוקה של קשרים
  - מתאים לשאילתות על קשרים
  - יכול למצוא קשרים לא ישירים
- **שימוש**: שאילתות על קשרים, ישויות, ומידע מקושר
- **דרישות**: צריך Knowledge Graph
- **Wrapper**: `KnowledgeGraphRetrieverWrapper`

---

---

## ארכיטקטורת Fusion

### Multi-Retriever Fusion עם RRF

**מטרה**: שילוב חוזקות של מספר retrievers.

**תהליך**:
1. כל retriever מבצע חיפוש נפרד
2. כל retriever מחזיר רשימת תוצאות מדורגות
3. RRF מחשב ציון משולב לכל chunk
4. דירוג מחדש לפי ציון RRF
5. Re-ranker מדרג מחדש את top-k

**דוגמה לשילוב**:
```
Retriever 1 (Multi-Query): [chunk_A, chunk_B, chunk_C]
Retriever 2 (Recursive): [chunk_B, chunk_D, chunk_A]
Retriever 3 (Sentence Window): [chunk_C, chunk_A, chunk_E]

RRF Fusion:
- chunk_A: 1/(60+1) + 1/(60+3) + 1/(60+2) = 0.048
- chunk_B: 1/(60+2) + 1/(60+1) = 0.032
- ...
```

### Fusion Method - RRF בלבד

#### 3.0 **Reciprocal Rank Fusion (RRF)** ⭐⭐⭐
- **תיאור**: שילוב תוצאות ממספר retrievers באמצעות נוסחת RRF
- **נוסחה**: `RRF_score(d) = Σ [1 / (k + rank_i(d))]`
- **יתרונות**:
  - יציב ולא תלוי בקנה מידה של ציונים
  - נפוץ ומוכח בתעשייה
  - פשוט ליישום
- **פרמטרים**:
  - `k`: קבוע RRF (ברירת מחדל: 60)
  - `rank_i(d)`: דירוג ה-document ב-retriever i
- **Wrapper**: `RRFFusionRetriever`

---

## 🏗️ ארכיטקטורה מומלצת - מערכת מקצועית

### שלב 1: Query Processing
```
1. Query Decomposition (אם מורכב)
   ↓
2. Multi-Query Generation (3-5 גרסאות)
```

### שלב 2: Multi-Retriever Search
```
Parallel Search:
├─ Multi-Query Retriever (כיסוי רחב)
├─ Recursive Retriever (Hierarchical)
├─ Sentence Window Retriever (Precise)
├─ Contextual Compression Retriever (אופציונלי)
└─ Knowledge Graph Retriever (אופציונלי, אם יש KG)
```

### שלב 3: Fusion & Aggregation
```
1. RRF Fusion (Reciprocal Rank Fusion)
   - שילוב תוצאות מכל ה-retrievers
   ↓
2. Contextual Compression
   - סינון רעש עם LLM
   ↓
3. Re-ranking - דירוג מחדש של top-k (100-200)
   - Top 200 → Top 20
```

### שלב 4: Context Enhancement
```
1. Sentence Window Expansion (הקשר)
2. Knowledge Graph Linking (אם רלוונטי)
```

---

## זרימת עבודה (Workflow)

### תהליך שליפה מלא

```
1. קבלת שאילתה מהמשתמש
   ↓
2. יצירת embedding לשאילתה
   ↓
3. Query Processing (אופציונלי):
   - Query Decomposition (אם מורכב)
   - Multi-Query Generation (3-5 גרסאות)
   ↓
4. בחירת retrievers רלוונטיים (לפי סוג השאילתה)
   ↓
5. ביצוע חיפוש בכל retriever (Exact Search):
   - Multi-Query Retriever
   - Recursive Retriever
   - Sentence Window Retriever
   - Contextual Compression Retriever (אופציונלי)
   - Knowledge Graph Retriever (אופציונלי)
   ↓
7. RRF Fusion - שילוב תוצאות מכל ה-retrievers
   ↓
8. Contextual Compression - סינון רעש (אופציונלי)
   ↓
9. Re-ranking - דירוג מחדש של top-k (100-200)
   ↓
10. החזרת top-10/20 chunks סופיים
```

### דוגמה קונקרטית

**שאילתה**: "מה התנאים לבדיקת טמפרטורה גבוהה בפרק 5?"

**תהליך**:
1. Query Decomposition: מפרק את השאילתה לתת-שאילתות
2. Multi-Query: יוצר 3-5 גרסאות של השאילתה
3. Recursive Retriever: חיפוש רקורסיבי עם הרחבה
4. Sentence Window: מוצא משפטים רלוונטיים עם הקשר
5. כל retriever מחזיר top-50
6. RRF משלבת את כל התוצאות
7. Contextual Compression מסנן רעש
8. Re-ranker מדרג מחדש top-100
9. מחזירים top-20

---

## 📊 השוואת Retrievers - המלצות

### לשאילתות מורכבות:
1. **Query Decomposition Retriever** - מפרק שאילתות מורכבות
2. **Multi-Query Retriever** - כיסוי רחב עם פרשנויות שונות

### לשאילתות ספציפיות ומדויקות:
1. **Sentence Window Retriever** - דיוק מקסימלי עם הקשר
2. **Contextual Compression** - סינון רעש

### למסמכים היררכיים:
1. **Recursive Retriever** - כיסוי מלא עם הרחבה אוטומטית

### לשאילתות על קשרים:
1. **Knowledge Graph Retriever** - אם יש Knowledge Graph

---

## פרמטרים והגדרות

### פרמטרים גלובליים

- `EXACT_SEARCH_ENABLED`: `True` (חובה)
- `TOP_K_INITIAL`: `200` (מספר chunks לפני re-ranking)
- `TOP_K_FINAL`: `20` (מספר chunks סופי)
- `RRF_K`: `60` (קבוע RRF)

### פרמטרים לכל Retriever

#### Multi-Query Retriever
- `num_queries`: 3-5
- `diversity_threshold`: 0.7

#### Query Decomposition Retriever
- `max_subqueries`: 5 (מקסימום תת-שאילתות)
- `use_llm`: True (LLM מפרק את השאילתה)

#### Fusion (RRF)
- `RRF_K`: 60 (ברירת מחדל)
- `top_k_per_retriever`: 50 (מספר תוצאות מכל retriever)

#### Contextual Compression
- `compression_ratio`: 0.7 (שומר 70% מהתוכן)
- `use_llm`: True

#### Recursive Retriever
- `max_depth`: 3 (עומק מקסימלי)
- `min_results`: 10 (מינימום תוצאות לפני הרחבה)

#### Sentence Window Retriever
- `window_size`: 2 (מספר משפטים מכל צד)

---

## מבנה מודול Retrieval

```
retrieval/
├── __init__.py
├── facade.py                    # Facade: retrieve_context()
├── interfaces.py                # BaseRetriever, RetrievedChunk
├── retriever_factory.py         # Factory ליצירת retrievers
│
├── langchain_retrievers.py      # LangChain retrievers
│   ├── ContextualCompressionRetrieverWrapper
│   ├── MultiQueryRetrieverWrapper
│   └── QueryDecompositionRetrieverWrapper
│
├── llamaindex_retrievers.py     # LlamaIndex retrievers
│   ├── RecursiveRetrieverWrapper
│   ├── SentenceWindowRetrieverWrapper
│   └── KnowledgeGraphRetrieverWrapper
│
├── fusion_retriever.py          # Fusion method
│   └── RRFFusionRetriever (RRF בלבד)
│
└── rerankers.py                 # Re-ranking
    ├── BaseReranker: ממשק ל-re-rankers
    ├── CrossEncoderReranker: Re-ranker מבוסס cross-encoder
    └── MetadataAwareReranker: Re-ranker שמתחשב ב-metadata
```

### תיאור קבצים

#### `interfaces.py`
- `BaseRetriever`: ממשק בסיסי לכל retrievers
- `RetrievedChunk`: מבנה נתונים לתוצאה
- `RetrieverType`: Enum של סוגי retrievers

#### `retriever_factory.py`
- Factory Pattern ליצירת retrievers
- `create_retriever(type: RetrieverType, ...) -> BaseRetriever`

#### `langchain_retrievers.py`
- Wrappers לכל ה-LangChain retrievers

#### `llamaindex_retrievers.py`
- Wrappers לכל ה-LlamaIndex retrievers

#### `fusion_retriever.py`
- `RRFFusionRetriever`: מימוש RRF
- `MultiRetrieverFusion`: שילוב מספר retrievers עם RRF

#### `reranker.py`
- `BaseReranker`: ממשק ל-re-rankers
- `CrossEncoderReranker`: Re-ranker מבוסס cross-encoder
- `MetadataAwareReranker`: Re-ranker שמתחשב ב-metadata

#### `facade.py`
- `retrieve_context(query: str, top_k: int, ...) -> List[RetrievedChunk]`
- נקודת כניסה אחת פשוטה לכל המערכת

---

## 📦 Dependencies מומלצים

### Required
- `langchain` - ל-LangChain retrievers
- `llama-index` - ל-LlamaIndex retrievers
- `pymilvus` - לחיבור ל-Milvus
- `sentence-transformers` - ל-Re-rankers (אופציונלי)
- `torch>=2.0.0`
- `transformers>=4.30.0`

### Optional
- `cohere` - ל-Cohere Re-ranker (אם נבחר)
- `cross-encoder` - ל-Cross-Encoder Re-ranker
- `networkx>=3.0` - ל-Knowledge Graph Retriever (אם משתמשים)
- `rdflib>=6.0` - ל-Knowledge Graph Retriever (אם משתמשים)
- `openai>=1.0.0` - ל-LLM calls (Contextual Compression, Query Decomposition) או כל LLM אחר

---

## ⏱️ הערכת זמן עיבוד

### Query Processing
- Query Decomposition: +0.3-0.5 שניות (אם מורכב)
- Multi-Query Generation: +1-2 שניות

### Retrieval (Parallel)
- Multi-Query: 1-3 שניות (תלוי במספר שאילתות)
- Recursive: 0.5-2 שניות (תלוי בעומק)
- Sentence Window: 0.3-0.5 שניות
- Contextual Compression: 1-3 שניות (LLM)
- Knowledge Graph: 0.5-1 שניות (אם משתמשים)

### Fusion
- RRF Fusion: 0.1-0.2 שניות

**סה"כ משוער**: 3-8 שניות לשאילתה מורכבת (תלוי בפרמטרים)

---

## 🎯 המלצות יישום - לפי עדיפות

### Phase 1: Core Retrievers (חובה)
1. ✅ **Multi-Query Retriever** - כיסוי רחב
2. ✅ **Recursive Retriever** - למסמכים היררכיים
3. ✅ **Sentence Window Retriever** - לדיוק מקסימלי

### Phase 2: Query Intelligence
4. ✅ **Query Decomposition Retriever** - לשאילתות מורכבות מאוד

### Phase 3: Enhancement
5. ✅ **Contextual Compression** - סינון רעש
6. ✅ **RRF Fusion** - שילוב תוצאות

### Phase 4: Optional
7. ✅ **Knowledge Graph Retriever** - אם יש KG (אופציונלי)

---

## הערות חשובות

### 1. ביצועים
- Exact Search על 100k chunks יכול לקחת 0.5-2 שניות
- Re-ranking מוסיף עוד 0.5-1 שניות
- Contextual Compression מוסיף 1-3 שניות (LLM)
- **סה"כ**: ~3-8 שניות לשאילתה מורכבת (תלוי בפרמטרים)

### 2. Scalability
- אם מסד הנתונים יגדל משמעותית (מיליוני chunks), ייתכן שיהיה צורך לשקול index
- כרגע: Exact Search עד 500k chunks הוא סביר

### 3. Metadata Schema
- חשוב להגדיר schema ברור ל-metadata
- Query Decomposition Retriever דורש הגדרה מדויקת של שדות metadata

### 4. Knowledge Graph (אופציונלי)
- Knowledge Graph Retriever דורש בניית Knowledge Graph
- ניתן לבנות KG אוטומטית או ידנית

### 5. עלות
- LLM calls (Contextual Compression, Query Decomposition) יעלו כסף
- חשוב לנטר שימוש ב-LLM

### 6. תחזוקה
- מערכת מורכבת יותר דורשת תחזוקה קפדנית
- חשוב לנטר ביצועים של כל retriever
- ניתן לכוונן פרמטרים לפי צרכים ספציפיים

### 7. RRF Fusion
- שיטה פשוטה ויעילה לשילוב תוצאות - לא דורשת weighting מורכב

---

## גרסאות

- **v2.0** (נוכחי): ארכיטקטורה מקצועית עם retrievers מתקדמים בלבד
  - LangChain: Contextual Compression, Multi-Query, Query Decomposition
  - LlamaIndex: Recursive, Sentence Window, Knowledge Graph
  - Fusion: RRF בלבד

---

</div>

