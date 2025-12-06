---
direction: rtl
---

<div dir="rtl" style="direction: rtl; text-align: right;">

# ארכיטקטורת POC - הגדרות והחלטות

## החלטות עיקריות

### 1. Configuration Management
- **מקור**: קובץ `.env` בלבד
- **התנהגות**: אם משתנה סביבה חסר → עוצרים את התוכנית (לא ממשיכים)
- **מיקום**: קובץ `.env` בשורש הפרויקט

### 2. User & Session Management
- **לא רלוונטי ל-POC**: כל הרצה היא standalone
- **אין זיכרון**: כלום לא נשמר בין הרצות
- **אין משתמשים**: המערכת לא מזהה משתמשים

### 3. Interface - Gradio
- **ממשק**: Gradio UI
- **תשובות**: כל התשובות נכתבות לקובץ MD (לא רק מוצגות ב-Gradio)
- **תהליך**: כל Agent עורך את קובץ ה-MD ומוסיף/מעדכן תוכן

### 4. Milvus
- **הרצה**: מקומית על המחשב (standalone)
- **טעינה**: טוען מ-VDB file אם קיים, אחרת מתחיל ריק
- **שמירה**: לא שומר כלום (רק טוען)

### 5. Metadata Extraction
- **מקור**: רק מה ש-LlamaParse מחזיר
- **אם לא טוב**: נזרוק את LlamaParse לגמרי

### 6. Re-ranker & Error Recovery
- **נשאיר לאחרי זה**: לא חלק מ-POC

### 7. Logging
- **יוגדר בנפרד**: לא חלק מהארכיטקטורה הראשית

### 8. Ingestion Process
- **תהליך נפרד**: לא חלק מהאפליקציה הראשית
- **תהליך**: PDF → JSON → VDB file
- **מיקום**: סקריפט נפרד לחלוטין

### 9. Testing & Validation
- **יוגדר בנפרד**: לא חלק מ-POC

---

## מבנה נקודת כניסה ראשית

### מבנה קבצים מוצע

```
local_rag/
├── src/
│   ├── __init__.py
│   ├── main.py                    # נקודת כניסה ראשית
│   │
│   ├── config/
│   │   ├── __init__.py
│   │   ├── config.py              # טעינת .env + ולידציה
│   │   └── settings.py            # קבועים
│   │
│   ├── vector_store/
│   │   ├── __init__.py
│   │   ├── facade.py              # Facade: load_vdb(), search()
│   │   ├── milvus_loader.py        # טעינת VDB file → Milvus
│   │   └── milvus_client.py        # חיבור ל-Milvus
│   │
│   ├── retrieval/
│   │   ├── __init__.py
│   │   ├── facade.py              # Facade: retrieve_context()
│   │   └── ...                    # (כל ה-retrievers)
│   │
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── facade.py              # Facade: process_query()
│   │   ├── md_writer.py           # כתיבה/עריכה של קובץ MD
│   │   └── ...                    # (כל ה-agents)
│   │
│   ├── ui/
│   │   ├── __init__.py
│   │   └── gradio_interface.py    # Gradio UI
│   │
│   └── utils/
│       ├── __init__.py
│       └── file_utils.py          # כלי עזר לקבצים
│
├── data/
│   ├── vdb/                       # VDB files (נטען על ידי Ingestion)
│   └── outputs/                  # קבצי MD שנוצרים
│
├── .env                          # משתני סביבה
├── pyproject.toml
└── README.md
```

### נקודת כניסה ראשית (`main.py`)

```python
"""
נקודת כניסה ראשית - POC
"""
import sys
from pathlib import Path

# הוספת src ל-path
sys.path.insert(0, str(Path(__file__).parent))

from src.config.config import load_config, validate_config
from src.vector_store.facade import load_vdb
from src.ui.gradio_interface import create_gradio_app


def main():
    """
    נקודת כניסה ראשית:
    1. טעינת config מ-.env
    2. טעינת VDB מ-file (אם קיים)
    3. הפעלת Gradio UI
    """
    print("🚀 Starting Local RAG POC...")
    
    # שלב 1: טעינת config
    print("📋 Loading configuration...")
    try:
        config = load_config()
        validate_config(config)  # עוצר אם חסר משתנה
    except Exception as e:
        print(f"❌ Configuration error: {e}")
        sys.exit(1)
    
    # שלב 2: טעינת VDB
    print("📚 Loading vector database...")
    try:
        vdb_path = config.get("VDB_PATH", "data/vdb/vectors.milvus")
        vector_store = load_vdb(vdb_path)
        print(f"✅ VDB loaded from {vdb_path}")
    except FileNotFoundError:
        print("⚠️  VDB file not found, starting with empty database")
        vector_store = None
    except Exception as e:
        print(f"❌ Error loading VDB: {e}")
        sys.exit(1)
    
    # שלב 3: הפעלת Gradio
    print("🎨 Starting Gradio interface...")
    app = create_gradio_app(vector_store, config)
    app.launch(share=False, server_name="127.0.0.1", server_port=7860)


if __name__ == "__main__":
    main()
```

---

## זרימת עבודה - Query Processing

### תהליך עיבוד שאילתה

```
1. משתמש שולח שאילתה ב-Gradio
   ↓
2. Gradio קורא ל-Agents Facade
   ↓
3. Agents Facade:
   a. יוצר קובץ MD חדש (או טוען קיים)
   b. קורא ל-Retrieval Facade → מקבל context
   c. קורא ל-Task Decomposer → מחלק למשימות
   d. עבור כל משימה:
      - Agent מבצע את המשימה
      - Agent כותב/מעדכן את קובץ ה-MD
      - Agent מחזיר תשובה קצרה ל-Gradio (status)
   ↓
4. Gradio מציג תשובה קצרה + קישור לקובץ MD
```

### דוגמה: Gradio Interface

```python
# src/ui/gradio_interface.py

import gradio as gr
from pathlib import Path
from src.agents.facade import process_query
from src.agents.md_writer import create_md_file, get_md_path


def create_gradio_app(vector_store, config):
    """יצירת Gradio UI"""
    
    output_dir = Path("data/outputs")
    output_dir.mkdir(parents=True, exist_ok=True)
    
    def handle_query(query: str):
        """
        טיפול בשאילתה:
        1. יוצר קובץ MD חדש
        2. מפעיל את Agents
        3. מחזיר תשובה קצרה + קישור לקובץ
        """
        # יצירת קובץ MD חדש
        md_file = create_md_file(output_dir)
        md_path = get_md_path(md_file)
        
        # עיבוד השאילתה (כותב ל-MD)
        try:
            status = process_query(
                query=query,
                vector_store=vector_store,
                md_file=md_file,
                config=config
            )
            
            # תשובה קצרה ל-Gradio
            response = f"""
            ✅ התשובה נוצרה בהצלחה!
            
            📄 קובץ MD: `{md_path}`
            
            {status}
            """
            
            return response, str(md_path)
            
        except Exception as e:
            return f"❌ שגיאה: {e}", None
    
    # יצירת Gradio Interface
    with gr.Blocks(title="Local RAG POC") as app:
        gr.Markdown("# 🚀 Local RAG POC")
        
        with gr.Row():
            query_input = gr.Textbox(
                label="שאילתה",
                placeholder="שאל שאלה על המסמכים...",
                lines=3
            )
        
        with gr.Row():
            submit_btn = gr.Button("שלח", variant="primary")
        
        with gr.Row():
            response_output = gr.Markdown(label="תשובה")
            md_file_output = gr.File(label="קובץ MD")
        
        submit_btn.click(
            fn=handle_query,
            inputs=query_input,
            outputs=[response_output, md_file_output]
        )
    
    return app
```

---

## MD Writer - ניהול קבצי MD

### תפקיד
כל Agent צריך לדעת איך לכתוב/לעדכן את קובץ ה-MD.

### API

```python
# src/agents/md_writer.py

from pathlib import Path
from typing import Optional


class MDWriter:
    """כתיבה ועריכה של קבצי MD"""
    
    def __init__(self, md_file_path: Path):
        self.md_file_path = md_file_path
        self._ensure_file_exists()
    
    def _ensure_file_exists(self):
        """יצירת קובץ MD אם לא קיים"""
        if not self.md_file_path.exists():
            self.md_file_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.md_file_path, 'w', encoding='utf-8') as f:
                f.write("# תשובה\n\n")
    
    def add_section(self, title: str, content: str, level: int = 2):
        """
        הוספת סעיף חדש
        
        Args:
            title: כותרת הסעיף
            content: תוכן הסעיף
            level: רמת כותרת (2 = ##, 3 = ###)
        """
        with open(self.md_file_path, 'a', encoding='utf-8') as f:
            f.write(f"\n{'#' * level} {title}\n\n")
            f.write(f"{content}\n\n")
    
    def add_citations(self, citations: list):
        """
        הוספת ציטוטים בסוף הסעיף האחרון
        
        Args:
            citations: רשימת ציטוטים (כל אחד עם text, source, page)
        """
        with open(self.md_file_path, 'a', encoding='utf-8') as f:
            f.write("### ציטוטים\n\n")
            for i, citation in enumerate(citations, 1):
                f.write(f"{i}. \"{citation['text']}\" ")
                f.write(f"({citation['source']}, Page {citation['page']})\n\n")
    
    def update_section(self, title: str, new_content: str):
        """
        עדכון סעיף קיים (מוחלף לחלוטין)
        
        Args:
            title: כותרת הסעיף לעדכון
            new_content: תוכן חדש
        """
        # קריאת הקובץ
        with open(self.md_file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        # מציאת הסעיף ועדכון
        # (מימוש פשוט - אפשר לשפר)
        # ...
        
        # כתיבה מחדש
        with open(self.md_file_path, 'w', encoding='utf-8') as f:
            f.writelines(lines)
    
    def get_content(self) -> str:
        """קריאת כל התוכן"""
        with open(self.md_file_path, 'r', encoding='utf-8') as f:
            return f.read()


def create_md_file(output_dir: Path) -> Path:
    """
    יצירת קובץ MD חדש עם שם ייחודי
    
    Returns:
        Path לקובץ MD שנוצר
    """
    import datetime
    
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    md_file = output_dir / f"response_{timestamp}.md"
    
    # יצירת קובץ ריק
    with open(md_file, 'w', encoding='utf-8') as f:
        f.write("# תשובה\n\n")
    
    return md_file


def get_md_path(md_file: Path) -> str:
    """החזרת נתיב לקובץ MD"""
    return str(md_file.absolute())
```

---

## Agents Facade - עיבוד שאילתה

### API

```python
# src/agents/facade.py

from pathlib import Path
from typing import Dict, Any
from src.agents.md_writer import MDWriter
from src.agents.task_decomposer import TaskDecomposer
from src.agents.agent_orchestrator import AgentOrchestrator
from src.retrieval.facade import retrieve_context


def process_query(
    query: str,
    vector_store: Any,
    md_file: Path,
    config: Dict[str, Any]
) -> str:
    """
    עיבוד שאילתה מלא:
    1. שליפת context
    2. חלוקה למשימות
    3. ביצוע כל משימה (כותב ל-MD)
    4. החזרת status
    
    Args:
        query: שאילתת המשתמש
        vector_store: Milvus vector store
        md_file: נתיב לקובץ MD
        config: הגדרות המערכת
        
    Returns:
        status message
    """
    # יצירת MD Writer
    md_writer = MDWriter(md_file)
    
    # שלב 1: שליפת context
    context = retrieve_context(
        query=query,
        vector_store=vector_store,
        top_k=20
    )
    
    # שלב 2: חלוקה למשימות
    decomposer = TaskDecomposer()
    tasks = decomposer.decompose(query, context)
    
    # שלב 3: ביצוע משימות
    orchestrator = AgentOrchestrator(md_writer)
    results = orchestrator.execute_tasks(tasks, context, config)
    
    # החזרת status
    return f"✅ עובדו {len(results)} משימות בהצלחה"
```

---

## Vector Store - טעינת VDB

### API

```python
# src/vector_store/facade.py

from pathlib import Path
from typing import Optional, Any
from src.vector_store.milvus_loader import load_vdb_from_file
from src.vector_store.milvus_client import MilvusClient


def load_vdb(vdb_path: str) -> Optional[Any]:
    """
    טעינת VDB מ-file
    
    Args:
        vdb_path: נתיב לקובץ VDB
        
    Returns:
        MilvusClient או None אם הקובץ לא קיים
    """
    vdb_file = Path(vdb_path)
    
    if not vdb_file.exists():
        return None
    
    # טעינת VDB
    client = MilvusClient()
    load_vdb_from_file(client, vdb_file)
    
    return client
```

---

## Configuration - טעינת .env

### API

```python
# src/config/config.py

import os
from pathlib import Path
from typing import Dict, Any
from dotenv import load_dotenv


REQUIRED_ENV_VARS = [
    "LLAMAPARSE_API_KEY",
    "GEMINI_API_KEY",
    "MILVUS_HOST",
    "MILVUS_PORT",
]


def load_config() -> Dict[str, Any]:
    """
    טעינת config מ-.env
    
    Returns:
        Dict עם כל המשתנים
        
    Raises:
        ValueError: אם משתנה חסר
    """
    # טעינת .env
    env_path = Path(__file__).parent.parent.parent / ".env"
    load_dotenv(env_path)
    
    # איסוף משתנים
    config = {}
    for var in REQUIRED_ENV_VARS:
        value = os.getenv(var)
        if value is None:
            raise ValueError(f"Missing required environment variable: {var}")
        config[var] = value
    
    # משתנים אופציונליים
    config["VDB_PATH"] = os.getenv("VDB_PATH", "data/vdb/vectors.milvus")
    config["OUTPUT_DIR"] = os.getenv("OUTPUT_DIR", "data/outputs")
    
    return config


def validate_config(config: Dict[str, Any]) -> None:
    """
    ולידציה של config
    
    Raises:
        ValueError: אם config לא תקין
    """
    for var in REQUIRED_ENV_VARS:
        if var not in config or not config[var]:
            raise ValueError(f"Missing or empty required config: {var}")
```

---

## דוגמה לקובץ .env

```bash
# API Keys
LLAMAPARSE_API_KEY=your-llamaparse-api-key
GEMINI_API_KEY=your-gemini-api-key

# Milvus
MILVUS_HOST=localhost
MILVUS_PORT=19530

# Paths (אופציונלי)
VDB_PATH=data/vdb/vectors.milvus
OUTPUT_DIR=data/outputs
```

---

## סיכום - Checklist ל-POC

### לפני התחלה:
- [ ] יצירת קובץ `.env` עם כל המשתנים
- [ ] התקנת Milvus מקומית
- [ ] הרצת Ingestion (PDF → JSON → VDB file)

### יישום:
- [ ] `config/config.py` - טעינת .env
- [ ] `vector_store/milvus_loader.py` - טעינת VDB file
- [ ] `agents/md_writer.py` - כתיבה ל-MD
- [ ] `agents/facade.py` - עיבוד שאילתה
- [ ] `ui/gradio_interface.py` - Gradio UI
- [ ] `main.py` - נקודת כניסה

### בדיקה:
- [ ] הרצת `python src/main.py` מ-IDE
- [ ] בדיקת טעינת VDB
- [ ] בדיקת שאילתה ב-Gradio
- [ ] בדיקת יצירת קובץ MD

---

## שאלות פתוחות

1. **איך Agents יודעים מה לכתוב ל-MD?**
   - כל Agent מקבל `md_writer` ומחליט מה לכתוב
   - כל Agent כותב סעיף משלו

2. **איך מטפלים בשגיאות?**
   - נשאיר לאחרי זה (לא חלק מ-POC)

3. **איך מטפלים ב-Milvus לא זמין?**
   - נבדוק חיבור בהתחלה, אם לא זמין → שגיאה

</div>
