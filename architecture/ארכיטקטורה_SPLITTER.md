---
direction: rtl
---

<div dir="rtl" style="direction: rtl; text-align: right;">

# ארכיטקטורת SPLITTER - מערכת חלוקה היררכית למסמכים

## תוכן עניינים

1. [סקירה כללית](#סקירה-כללית)
2. [תרשים זרימה מפורט](#תרשים-זרימה-מפורט)
3. [רכיבי המערכת](#רכיבי-המערכת)
4. [מבנה קבצים](#מבנה-קבצים)
5. [API ו-Interfaces](#api-ו-interfaces)
6. [תהליך העבודה - שלב אחר שלב](#תהליך-העבודה---שלב-אחר-שלב)
7. [דוגמאות קוד](#דוגמאות-קוד)
8. [Error Handling](#error-handling)
9. [Testing](#testing)
10. [Dependencies](#dependencies)

---

## סקירה כללית

### מטרת המערכת

מערכת ה-SPLITTER אחראית על:
1. **פענוח PDF** - המרת PDF ל-JSON מובנה עם Nodes מוכנים (LlamaParse)
2. **עיבוד JSON** - ולידציה, ניקוי והוספת metadata נוסף (אם נדרש)
3. **שמירת ביניים** - יצירת JSON Artifact לשמירת תוצאות לפני Embedding

**הערה חשובה:** LlamaParse כבר מבצע את החלוקה ההיררכית ומחזיר JSON עם Nodes מוכנים, כולל:
- חלוקה אוטומטית ל-chunks
- Metadata מתקדם (page numbers, sections, hierarchy)
- קשרי Parent-Child מובנים
- טבלאות ותמונות כצ'אנקים נפרדים

### עקרונות עיצוב

- **Decoupled Phases**: כל שלב נפרד ועצמאי
- **Fault Tolerance**: שמירת ביניים למניעת אובדן עבודה
- **Inspection Ready**: JSON שניתן לבדוק ידנית
- **Cost Efficiency**: מניעת עיבוד מחדש במקרה של כשל

---

## תרשים זרימה מפורט

```
┌─────────────────────────────────────────────────────────────┐
│                    INPUT: PDF File                          │
│                  (data/documents/*.pdf)                     │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│              STEP 1: LlamaParse API                          │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ 1.1. טעינת PDF מקובץ                                │   │
│  │ 1.2. שליחה ל-LlamaParse API                         │   │
│  │     - result_type="json" (לא markdown!)              │   │
│  │     - parsing_instruction (אופציונלי)               │   │
│  │ 1.3. קבלת JSON מובנה עם Nodes מוכנים                │   │
│  │     - כל Node כולל: text, metadata, parent_id       │   │
│  │     - Metadata מתקדם: page, section, tables, images │   │
│  │     - היררכיה מובנית (Parent-Child)                 │   │
│  └──────────────────────────────────────────────────────┘   │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│         OUTPUT: JSON עם Nodes מוכנים                        │
│  - Nodes מחולקים אוטומטית                                  │
│  - Metadata מתקדם (page, section, hierarchy)              │
│  - Parent-Child relationships מובנים                       │
│  - טבלאות ותמונות כצ'אנקים נפרדים                          │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│              STEP 2: JSON Processing & Validation           │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ 2.1. ולידציה של מבנה JSON                            │   │
│  │ 2.2. ניקוי ועיבוד Metadata (אם נדרש)                 │   │
│  │ 2.3. הוספת metadata נוסף (אם נדרש)                  │   │
│  │ 2.4. שמירה לקובץ JSON Artifact                        │   │
│  └──────────────────────────────────────────────────────┘   │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│         OUTPUT: JSON Artifact                                │
│  (data/processed/{filename}_chunks.json)                    │
│  - List of Nodes                                            │
│  - Each Node: id, text, metadata, parent_id                 │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│         STEP 4: Ingestion (Embedding -> Vector DB)          │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ 4.1. טעינת JSON מקובץ                                │   │
│  │ 4.2. יצירת Embeddings לכל chunk (Google Gemini API) │   │
│  │ 4.3. הכנסה ל-Milvus Vector DB                        │   │
│  │ 4.4. שמירת state (איזה מסמכים נטענו)                │   │
│  └──────────────────────────────────────────────────────┘   │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│         STEP 5: State Management                             │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ 5.1. שמירת רשימת מסמכים שנטענו ל-VDB                 │   │
│  │ 5.2. שמירת checksums (למניעת טעינה כפולה)            │   │
│  │ 5.3. טעינת state בהפעלת האפליקציה                    │   │
│  │ 5.4. בדיקה אם מסמך כבר קיים ב-VDB                    │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

---

## רכיבי המערכת

### 1. LlamaParse Wrapper (`llamaparse_wrapper.py`)

**תפקיד:** ממשק ל-LlamaParse API

**אחריות:**
- טעינת PDF
- שליחה ל-API עם `result_type="json"` (לא markdown!)
- קבלת JSON מובנה עם Nodes מוכנים
- טיפול בשגיאות API

**פרמטרים נדרשים:**
- `api_key`: LlamaParse API Key
- `pdf_path`: נתיב לקובץ PDF
- `parsing_instruction`: (אופציונלי) הוראות מיוחדות לפרסור
- `result_type`: **"json"** (חשוב! לא markdown)

**Output:**
- `List[Node]`: רשימת Nodes מוכנים עם:
  - `id`: מזהה ייחודי
  - `text`: תוכן הטקסט
  - `metadata`: metadata מתקדם (page, section, hierarchy, parent_id)
  - `parent_id`: קשר להורה (אם יש)

### 2. JSON Processor (`json_processor.py`)

**תפקיד:** עיבוד JSON מ-LlamaParse

**אחריות:**
- ולידציה של מבנה JSON
- ניקוי ועיבוד Metadata (אם נדרש)
- הוספת metadata נוסף (אם נדרש)
- המרה לפורמט הסטנדרטי שלנו

**פרמטרים:**
- `llamaparse_json`: JSON מ-LlamaParse
- `file_name`: שם הקובץ המקורי

**Output:**
- `List[Node]`: רשימת Nodes מעובדים ומוכנים

### 3. JSON Serializer (`json_serializer.py`)

**תפקיד:** המרת Nodes ל-JSON Schema ושמירה

**אחריות:**
- המרת Nodes לפורמט JSON
- שמירה לקובץ
- ולידציה של המבנה

**פרמטרים:**
- `nodes`: רשימת Nodes
- `output_path`: נתיב לשמירה

**Output:**
- קובץ JSON

### 4. Facade (`facade.py`)

**תפקיד:** ממשק אחיד לכל התהליך

**אחריות:**
- קואורדינציה בין כל השלבים
- טיפול בשגיאות ברמה גבוהה
- Logging

---

## מבנה קבצים

```
src/
├── document_processing/
│   ├── __init__.py
│   ├── facade.py                    # Facade: process_document()
│   │
│   ├── llamaparse_wrapper.py        # LlamaParse API wrapper
│   │   ├── class LlamaParseWrapper
│   │   ├── def parse_pdf(pdf_path: str) -> List[Node]
│   │   └── def _call_api(pdf_bytes: bytes, result_type: str) -> dict
│   │
│   ├── json_processor.py            # JSON processing
│   │   ├── class JSONProcessor
│   │   ├── def process_llamaparse_json(json_data: dict) -> List[Node]
│   │   ├── def validate_structure(json_data: dict) -> bool
│   │   └── def enrich_metadata(nodes: List[Node]) -> List[Node]
│   │
│   ├── json_serializer.py            # Nodes to JSON
│   │   ├── class JSONSerializer
│   │   ├── def serialize_nodes(nodes: List[Node]) -> List[dict]
│   │   ├── def save_to_file(data: List[dict], path: str) -> None
│   │   └── def validate_schema(data: List[dict]) -> bool
│   │
│   └── models.py                     # Data models
│       ├── class MarkdownDocument
│       ├── class DocumentNode
│       └── class NodeMetadata
```

---

## API ו-Interfaces

### Facade API

```python
def process_document(
    pdf_path: str,
    output_dir: str = "data/processed",
    api_key: str = None,
    chunk_size: int = 1024
) -> str:
    """
    תהליך מלא: PDF -> JSON Artifact
    
    Args:
        pdf_path: נתיב לקובץ PDF
        output_dir: תיקיית פלט
        api_key: LlamaParse API Key (או משתנה סביבה)
        chunk_size: גודל chunk מקסימלי
        
    Returns:
        נתיב לקובץ JSON שנוצר
        
    Raises:
        LlamaParseError: שגיאה בפענוח PDF
        ParsingError: שגיאה בחלוקה
        SerializationError: שגיאה בשמירה
    """
```

### LlamaParse Wrapper API

```python
class LlamaParseWrapper:
    def __init__(self, api_key: str):
        """אתחול עם API Key"""
        
    def parse_pdf(
        self, 
        pdf_path: str,
        parsing_instruction: str = None
    ) -> MarkdownDocument:
        """
        פענוח PDF ל-Markdown
        
        Returns:
            MarkdownDocument עם תוכן + metadata
        """
```

### Markdown Parser API

```python
class MarkdownParser:
    def __init__(self, chunk_size: int = 1024):
        """אתחול עם גודל chunk"""
        
    def parse_to_nodes(
        self,
        markdown_content: str,
        file_name: str
    ) -> List[Node]:
        """
        המרת Markdown ל-Nodes היררכיים
        
        Returns:
            רשימת Nodes עם קשרי Parent-Child
        """
```

### JSON Serializer API

```python
class JSONSerializer:
    def serialize_nodes(self, nodes: List[Node]) -> List[dict]:
        """המרת Nodes ל-JSON Schema"""
        
    def save_to_file(
        self,
        data: List[dict],
        output_path: str
    ) -> None:
        """שמירה לקובץ JSON"""
        
    def validate_schema(self, data: List[dict]) -> bool:
        """ולידציה של מבנה JSON"""
```

---

## תהליך העבודה - שלב אחר שלב

### שלב 1: הכנה

1. **התקנת Dependencies:**
   ```bash
   pip install llama-parse llama-index
   ```

2. **קבלת API Key:**
   - הרשמה ב-LlamaCloud
   - קבלת API Key
   - שמירה ב-`.env` או משתנה סביבה

3. **יצירת תיקיות:**
   ```
   data/
   ├── documents/          # PDF files כאן
   └── processed/          # JSON artifacts כאן
   ```

### שלב 2: יישום LlamaParse Wrapper

**קובץ:** `src/document_processing/llamaparse_wrapper.py`

**צעדים:**
1. יצירת class `LlamaParseWrapper`
2. אתחול עם API Key
3. פונקציה `parse_pdf()`:
   - קריאת PDF כבס bytes
   - קריאה ל-API
   - טיפול בשגיאות
   - החזרת `MarkdownDocument`

**דוגמה:**
```python
from llama_parse import LlamaParse
from llama_index.core.schema import Document, NodeWithScore

class LlamaParseWrapper:
    def __init__(self, api_key: str):
        # חשוב: result_type="json" כדי לקבל JSON מובנה עם Nodes
        self.parser = LlamaParse(
            api_key=api_key,
            result_type="json",  # לא markdown!
            parsing_instruction="Extract all tables, preserve hierarchy, include page numbers"
        )
    
    def parse_pdf(self, pdf_path: str) -> List[Node]:
        """
        פענוח PDF ל-JSON מובנה עם Nodes מוכנים
        
        Returns:
            List[Node] - Nodes עם metadata מתקדם והיררכיה מובנית
        """
        # קריאת PDF
        with open(pdf_path, 'rb') as f:
            pdf_bytes = f.read()
        
        # קריאה ל-API
        result = self.parser.get_data_from_bytes(pdf_bytes)
        
        # LlamaParse מחזיר JSON מובנה עם Nodes מוכנים
        # המרה ל-Node objects
        nodes = []
        for item in result:
            node = NodeWithScore(
                node=Document(
                    text=item.get("text", ""),
                    metadata={
                        "file_name": os.path.basename(pdf_path),
                        "page_number": item.get("page", 0),
                        "section_path": item.get("section_path", ""),
                        "parent_id": item.get("parent_id"),
                        "node_type": item.get("type", "text"),
                        # LlamaParse כבר מספק metadata מתקדם
                        **item.get("metadata", {})
                    }
                ),
                score=1.0
            )
            nodes.append(node)
        
        return nodes
```

### שלב 3: יישום JSON Processor

**קובץ:** `src/document_processing/json_processor.py`

**צעדים:**
1. ולידציה של מבנה JSON מ-LlamaParse
2. ניקוי ועיבוד Metadata (אם נדרש)
3. הוספת metadata נוסף (אם נדרש)
4. המרה לפורמט הסטנדרטי שלנו

**דוגמה:**
```python
from typing import List, Dict
from llama_index.core.schema import NodeWithScore, Document

class JSONProcessor:
    def __init__(self):
        """אתחול JSON Processor"""
        pass
    
    def process_llamaparse_json(
        self,
        llamaparse_json: Dict,
        file_name: str
    ) -> List[Node]:
        """
        עיבוד JSON מ-LlamaParse ל-Nodes מוכנים
        
        LlamaParse כבר מספק:
        - Nodes מחולקים
        - Metadata מתקדם
        - היררכיה (Parent-Child)
        """
        # ולידציה
        if not self.validate_structure(llamaparse_json):
            raise ValueError("Invalid LlamaParse JSON structure")
        
        # המרה ל-Nodes
        nodes = []
        for item in llamaparse_json.get("nodes", []):
            node = NodeWithScore(
                node=Document(
                    text=item.get("text", ""),
                    metadata={
                        "file_name": file_name,
                        "page_number": item.get("page", 0),
                        "section_path": item.get("section_path", ""),
                        "parent_id": item.get("parent_id"),
                        "node_type": item.get("type", "text"),
                        # הוספת metadata נוסף אם נדרש
                        **self._enrich_metadata(item)
                    }
                ),
                score=1.0
            )
            nodes.append(node)
        
        return nodes
    
    def validate_structure(self, json_data: Dict) -> bool:
        """ולידציה של מבנה JSON"""
        if not isinstance(json_data, dict):
            return False
        if "nodes" not in json_data:
            return False
        return True
    
    def _enrich_metadata(self, item: Dict) -> Dict:
        """הוספת metadata נוסף (אם נדרש)"""
        # כאן אפשר להוסיף metadata נוסף
        # למשל: checksum, processing_date, וכו'
        return {}
```

### שלב 4: יישום JSON Serializer

**קובץ:** `src/document_processing/json_serializer.py`

**צעדים:**
1. המרת Nodes ל-JSON Schema
2. שמירה לקובץ
3. ולידציה

**JSON Schema:**
```json
{
  "id": "node_12345",
  "text": "תוכן הטקסט...",
  "metadata": {
    "file_name": "manual.pdf",
    "page_number": 42,
    "section_path": "Chapter 3 / Safety Instructions",
    "parent_id": "node_12300",
    "node_type": "text"
  }
}
```

**דוגמה:**
```python
import json
from typing import List, Dict

class JSONSerializer:
    def serialize_nodes(self, nodes: List[Node]) -> List[Dict]:
        """המרת Nodes ל-JSON"""
        result = []
        for node in nodes:
            result.append({
                "id": node.node_id,
                "text": node.text,
                "metadata": {
                    "file_name": node.metadata.get("file_name"),
                    "page_number": node.metadata.get("page_number"),
                    "section_path": node.metadata.get("section_path", ""),
                    "parent_id": node.metadata.get("parent_id"),
                    "node_type": node.metadata.get("node_type", "text")
                }
            })
        return result
    
    def save_to_file(
        self,
        data: List[Dict],
        output_path: str
    ) -> None:
        """שמירה לקובץ JSON"""
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def validate_schema(self, data: List[Dict]) -> bool:
        """ולידציה של מבנה"""
        required_fields = ["id", "text", "metadata"]
        for item in data:
            for field in required_fields:
                if field not in item:
                    return False
        return True
```

### שלב 5: יישום Facade

**קובץ:** `src/document_processing/facade.py`

**צעדים:**
1. קואורדינציה בין כל השלבים
2. טיפול בשגיאות
3. Logging

**דוגמה:**
```python
from .llamaparse_wrapper import LlamaParseWrapper
from .markdown_parser import MarkdownParser
from .json_serializer import JSONSerializer

def process_document(
    pdf_path: str,
    output_dir: str = "data/processed",
    api_key: str = None,
    chunk_size: int = 1024
) -> str:
    """
    תהליך מלא: PDF -> JSON Artifact
    """
    logger.info(f"Starting processing of {pdf_path}")
    
    # שלב 1: LlamaParse (מחזיר JSON מובנה עם Nodes מוכנים)
    try:
        wrapper = LlamaParseWrapper(api_key or os.getenv("LLAMAPARSE_API_KEY"))
        nodes = wrapper.parse_pdf(pdf_path)  # מחזיר List[Node] ישירות!
        logger.info(f"PDF parsed successfully, got {len(nodes)} nodes")
    except Exception as e:
        logger.error(f"LlamaParse failed: {e}")
        raise LlamaParseError(f"Failed to parse PDF: {e}")
    
    # שלב 2: JSON Processing
    try:
        processor = JSONProcessor()
        nodes = processor.process_llamaparse_json(
            llamaparse_result,
            os.path.basename(pdf_path)
        )
        logger.info(f"Processed {len(nodes)} nodes from LlamaParse")
    except Exception as e:
        logger.error(f"JSON processing failed: {e}")
        raise ProcessingError(f"Failed to process JSON: {e}")
    
    # שלב 3: JSON Serialization
    try:
        serializer = JSONSerializer()
        json_data = serializer.serialize_nodes(nodes)
        
        # ולידציה
        if not serializer.validate_schema(json_data):
            raise ValueError("Invalid JSON schema")
        
        # שמירה
        output_path = os.path.join(
            output_dir,
            f"{os.path.splitext(os.path.basename(pdf_path))[0]}_chunks.json"
        )
        serializer.save_to_file(json_data, output_path)
        logger.info(f"Saved to {output_path}")
        
        return output_path
    except Exception as e:
        logger.error(f"Serialization failed: {e}")
        raise SerializationError(f"Failed to save JSON: {e}")
```

---

## דוגמאות קוד

### דוגמה 1: שימוש בסיסי

```python
from src.document_processing.facade import process_document

# עיבוד PDF
json_path = process_document(
    pdf_path="data/documents/manual.pdf",
    output_dir="data/processed",
    api_key="your-api-key"
)

print(f"JSON saved to: {json_path}")
```

### דוגמה 2: עיבוד מספר קבצים

```python
import os
from src.document_processing.facade import process_document

pdf_dir = "data/documents"
output_dir = "data/processed"

for pdf_file in os.listdir(pdf_dir):
    if pdf_file.endswith(".pdf"):
        pdf_path = os.path.join(pdf_dir, pdf_file)
        try:
            json_path = process_document(
                pdf_path=pdf_path,
                output_dir=output_dir
            )
            print(f"✓ {pdf_file} -> {json_path}")
        except Exception as e:
            print(f"✗ {pdf_file} failed: {e}")
```

### דוגמה 3: בדיקת JSON שנוצר

```python
import json

# טעינת JSON
with open("data/processed/manual_chunks.json", 'r', encoding='utf-8') as f:
    chunks = json.load(f)

# בדיקת מבנה
print(f"Total chunks: {len(chunks)}")
print(f"First chunk keys: {chunks[0].keys()}")

# בדיקת היררכיה
chunks_with_parents = [c for c in chunks if c["metadata"].get("parent_id")]
print(f"Chunks with parents: {len(chunks_with_parents)}")

# בדיקת טבלאות
tables = [c for c in chunks if c["metadata"].get("node_type") == "table"]
print(f"Tables found: {len(tables)}")
```

---

## Error Handling

### שגיאות אפשריות

1. **LlamaParseError:**
   - API Key לא תקין
   - PDF פגום
   - בעיית רשת
   - **טיפול:** Retry עם exponential backoff

2. **ParsingError:**
   - Markdown לא תקין
   - בעיה ב-NodeParser
   - **טיפול:** Fallback ל-RecursiveCharacterTextSplitter

3. **SerializationError:**
   - בעיה בשמירת JSON
   - מבנה לא תקין
   - **טיפול:** ולידציה לפני שמירה

### דוגמה ל-Error Handling

```python
from src.document_processing.exceptions import (
    LlamaParseError,
    ParsingError,
    SerializationError
)

def process_document_safe(pdf_path: str) -> str:
    """עיבוד עם טיפול בשגיאות מלא"""
    try:
        return process_document(pdf_path)
    except LlamaParseError as e:
        logger.error(f"LlamaParse failed: {e}")
        # אפשר לנסות fallback
        return None
    except ParsingError as e:
        logger.error(f"Parsing failed: {e}")
        # אפשר לנסות fallback
        return None
    except SerializationError as e:
        logger.error(f"Serialization failed: {e}")
        # זה קריטי - צריך לתקן
        raise
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise
```

---

## Testing

### Unit Tests

**קובץ:** `tests/test_document_processing/test_splitter.py`

```python
import pytest
from src.document_processing import (
    LlamaParseWrapper,
    MarkdownParser,
    JSONSerializer
)

def test_markdown_parser():
    """בדיקת Markdown Parser"""
    parser = MarkdownParser()
    markdown = "# Header\n\nSome text"
    nodes = parser.parse_to_nodes(markdown, "test.md")
    
    assert len(nodes) > 0
    assert nodes[0].metadata["file_name"] == "test.md"

def test_json_serializer():
    """בדיקת JSON Serializer"""
    serializer = JSONSerializer()
    # יצירת nodes דמה
    nodes = [...]  # mock nodes
    json_data = serializer.serialize_nodes(nodes)
    
    assert serializer.validate_schema(json_data)
    assert len(json_data) == len(nodes)
```

### Integration Tests

```python
def test_full_pipeline():
    """בדיקת תהליך מלא"""
    # יצירת PDF דמה
    test_pdf = create_test_pdf()
    
    # עיבוד
    json_path = process_document(test_pdf)
    
    # בדיקה
    assert os.path.exists(json_path)
    with open(json_path) as f:
        data = json.load(f)
    assert len(data) > 0
```

---

## Dependencies

### Required Packages

```toml
# pyproject.toml
[tool.poetry.dependencies]
# SPLITTER (שלבים 1-3)
llama-parse = "^0.4.0"
llama-index = "^0.10.0"

# Ingestion (שלב 4)
google-generativeai = "^0.3.0"  # Google Gemini API
pymilvus = "^2.3.0"              # Milvus client

# כללי
python-dotenv = "^1.0.0"
```

### Environment Variables

```bash
# .env
# SPLITTER
LLAMAPARSE_API_KEY=your-api-key-here

# Ingestion
GEMINI_API_KEY=your-gemini-api-key-here

# Milvus
MILVUS_HOST=localhost
MILVUS_PORT=19530
```

### Installation

```bash
poetry install
# או
pip install llama-parse llama-index google-generativeai pymilvus python-dotenv
```

---

## שלב 4: Ingestion - Embedding ו-Vector DB

### סקירה כללית

שלב זה אחראי על:
1. **טעינת JSON** - קריאת קובץ JSON שנוצר בשלב 3
2. **יצירת Embeddings** - המרת טקסט ל-vectors באמצעות Google Gemini API
3. **הכנסה ל-VDB** - שמירת ה-vectors ב-Milvus
4. **שמירת State** - מעקב אחר מסמכים שכבר נטענו
5. **טעינת State** - בדיקה אם מסמך כבר קיים כשהאפליקציה נטענת

### תרשים זרימה מפורט

```
┌─────────────────────────────────────────────────────────────┐
│         INPUT: JSON Artifact                                 │
│  (data/processed/{filename}_chunks.json)                     │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│         STEP 4.1: Load JSON                                  │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ 4.1.1. קריאת קובץ JSON                                │   │
│  │ 4.1.2. ולידציה של המבנה                                │   │
│  │ 4.1.3. המרה ל-List[DocumentChunk]                     │   │
│  └──────────────────────────────────────────────────────┘   │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│         STEP 4.2: Check if Already Loaded                    │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ 4.2.1. טעינת state מקובץ                              │   │
│  │ 4.2.2. בדיקת checksum של המסמך                        │   │
│  │ 4.2.3. בדיקה אם קיים ב-VDB                            │   │
│  │ 4.2.4. אם קיים → דילוג על עיבוד                       │   │
│  └──────────────────────────────────────────────────────┘   │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│         STEP 4.3: Generate Embeddings                        │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ 4.3.1. עבור כל chunk:                                 │   │
│  │ 4.3.2. קריאה ל-Google Gemini API                      │   │
│  │ 4.3.3. קבלת embedding vector                          │   │
│  │ 4.3.4. הוספת embedding ל-chunk                        │   │
│  └──────────────────────────────────────────────────────┘   │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│         STEP 4.4: Insert to Milvus                          │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ 4.4.1. חיבור ל-Milvus                                 │   │
│  │ 4.4.2. יצירת/טעינת Collection                         │   │
│  │ 4.4.3. הכנסת vectors + metadata                        │   │
│  │ 4.4.4. יצירת index (אם נדרש)                           │   │
│  └──────────────────────────────────────────────────────┘   │
└───────────────────────┬─────────────────────────────────────┘
                        │
                        ▼
┌─────────────────────────────────────────────────────────────┐
│         STEP 4.5: Save State                                 │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ 4.5.1. חישוב checksum של המסמך                       │   │
│  │ 4.5.2. שמירת רשומה ב-state file                      │   │
│  │ 4.5.3. שמירת metadata (file_name, date, chunk_count)│   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

### מבנה קבצים - Ingestion

```
src/
├── embedding/
│   ├── __init__.py
│   ├── facade.py                    # Facade: generate_embeddings()
│   ├── embedding_api.py            # Google Gemini API wrapper
│   └── embedding_interface.py      # Abstract interface
│
├── vector_store/
│   ├── __init__.py
│   ├── facade.py                    # Facade: store_vectors(), load_state()
│   ├── milvus_client.py            # Milvus connection
│   ├── state_manager.py            # State management
│   └── collection_manager.py       # Collection management
│
└── ingestion/
    ├── __init__.py
    ├── facade.py                    # Facade: ingest_json()
    ├── json_loader.py               # טעינת JSON
    ├── embedding_generator.py       # יצירת embeddings
    └── vdb_inserter.py              # הכנסה ל-VDB
```

### API - Ingestion Facade

```python
def ingest_json(
    json_path: str,
    collection_name: str = "documents",
    skip_if_exists: bool = True
) -> bool:
    """
    טעינת JSON, יצירת embeddings והכנסה ל-VDB
    
    Args:
        json_path: נתיב לקובץ JSON
        collection_name: שם ה-collection ב-Milvus
        skip_if_exists: אם True, דילוג אם המסמך כבר קיים
        
    Returns:
        True אם הצליח, False אם דילג (כבר קיים)
        
    Raises:
        EmbeddingError: שגיאה ביצירת embeddings
        VectorStoreError: שגיאה בהכנסה ל-VDB
    """
```

### API - State Management

```python
class StateManager:
    def __init__(self, state_file: str = "data/state.json"):
        """אתחול עם קובץ state"""
        
    def is_document_loaded(self, file_name: str, checksum: str) -> bool:
        """בדיקה אם מסמך כבר נטען"""
        
    def save_document_state(
        self,
        file_name: str,
        checksum: str,
        chunk_count: int,
        collection_name: str
    ) -> None:
        """שמירת state של מסמך"""
        
    def load_all_states(self) -> Dict[str, Dict]:
        """טעינת כל ה-states"""
        
    def get_loaded_documents(self) -> List[str]:
        """רשימת מסמכים שכבר נטענו"""
```

### דוגמת קוד - תהליך מלא

```python
from src.ingestion.facade import ingest_json
from src.vector_store.facade import load_state, is_collection_ready

# שלב 1: טעינת state בהפעלת האפליקציה
def initialize_application():
    """אתחול האפליקציה - טעינת state"""
    state = load_state()
    print(f"Loaded {len(state.get('documents', []))} documents")
    
    # בדיקה אם Milvus מוכן
    if not is_collection_ready("documents"):
        print("Creating collection...")
        create_collection("documents")

# שלב 2: עיבוד מסמך חדש
def process_new_document(json_path: str):
    """עיבוד מסמך חדש"""
    try:
        # Ingestion (עם בדיקה אוטומטית אם כבר קיים)
        success = ingest_json(
            json_path=json_path,
            collection_name="documents",
            skip_if_exists=True  # דילוג אם כבר קיים
        )
        
        if success:
            print(f"✓ Document ingested: {json_path}")
        else:
            print(f"⊘ Document already exists, skipped: {json_path}")
            
    except Exception as e:
        print(f"✗ Error: {e}")
```

### מבנה State File

```json
{
  "version": "1.0",
  "last_updated": "2024-01-15T10:30:00Z",
  "documents": [
    {
      "file_name": "manual.pdf",
      "checksum": "abc123def456...",
      "json_path": "data/processed/manual_chunks.json",
      "chunk_count": 245,
      "collection_name": "documents",
      "ingested_at": "2024-01-15T10:30:00Z",
      "embedding_model": "google-gemini"
    }
  ]
}
```

### דוגמת קוד - JSON Loader

```python
import json
from typing import List, Dict

class JSONLoader:
    def load_chunks(self, json_path: str) -> List[Dict]:
        """טעינת chunks מקובץ JSON"""
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # ולידציה
        if not isinstance(data, list):
            raise ValueError("JSON must be a list of chunks")
        
        # ולידציה של כל chunk
        for chunk in data:
            if not self._validate_chunk(chunk):
                raise ValueError(f"Invalid chunk: {chunk.get('id')}")
        
        return data
    
    def _validate_chunk(self, chunk: Dict) -> bool:
        """ולידציה של chunk"""
        required = ["id", "text", "metadata"]
        return all(key in chunk for key in required)
```

### דוגמת קוד - Embedding Generator

```python
from src.embedding.facade import generate_embeddings

class EmbeddingGenerator:
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
    
    def generate_for_chunks(
        self,
        chunks: List[Dict],
        batch_size: int = 10
    ) -> List[Dict]:
        """יצירת embeddings לכל chunks (באצ'ים)"""
        result = []
        
        for i in range(0, len(chunks), batch_size):
            batch = chunks[i:i + batch_size]
            
            # יצירת embeddings
            texts = [chunk["text"] for chunk in batch]
            embeddings = generate_embeddings(texts)
            
            # הוספת embeddings ל-chunks
            for chunk, embedding in zip(batch, embeddings):
                chunk["embedding"] = embedding
                result.append(chunk)
        
        return result
```

### דוגמת קוד - VDB Inserter

```python
from src.vector_store.facade import store_vectors

class VDBInserter:
    def insert_chunks(
        self,
        chunks: List[Dict],
        collection_name: str
    ) -> None:
        """הכנסת chunks ל-Milvus"""
        # הכנת נתונים
        vectors = [chunk["embedding"] for chunk in chunks]
        ids = [chunk["id"] for chunk in chunks]
        metadatas = [chunk["metadata"] for chunk in chunks]
        
        # הכנסה
        store_vectors(
            vectors=vectors,
            ids=ids,
            metadatas=metadatas,
            collection_name=collection_name
        )
```

### דוגמת קוד - State Manager

```python
import json
import hashlib
from datetime import datetime
from typing import Dict, List

class StateManager:
    def __init__(self, state_file: str = "data/state.json"):
        self.state_file = state_file
        self._ensure_state_file()
    
    def _ensure_state_file(self):
        """יצירת קובץ state אם לא קיים"""
        if not os.path.exists(self.state_file):
            os.makedirs(os.path.dirname(self.state_file), exist_ok=True)
            self._save_state({"version": "1.0", "documents": []})
    
    def calculate_checksum(self, file_path: str) -> str:
        """חישוב checksum של קובץ"""
        with open(file_path, 'rb') as f:
            return hashlib.md5(f.read()).hexdigest()
    
    def is_document_loaded(
        self,
        file_name: str,
        checksum: str
    ) -> bool:
        """בדיקה אם מסמך כבר נטען"""
        state = self._load_state()
        for doc in state.get("documents", []):
            if (doc["file_name"] == file_name and 
                doc["checksum"] == checksum):
                return True
        return False
    
    def save_document_state(
        self,
        file_name: str,
        json_path: str,
        chunk_count: int,
        collection_name: str
    ) -> None:
        """שמירת state של מסמך"""
        state = self._load_state()
        
        # חישוב checksum
        checksum = self.calculate_checksum(json_path)
        
        # יצירת רשומה
        doc_record = {
            "file_name": file_name,
            "checksum": checksum,
            "json_path": json_path,
            "chunk_count": chunk_count,
            "collection_name": collection_name,
            "ingested_at": datetime.now().isoformat(),
            "embedding_model": "google-gemini"
        }
        
        # הוספה ל-state
        if "documents" not in state:
            state["documents"] = []
        
        # הסרת רשומה קיימת (אם יש)
        state["documents"] = [
            d for d in state["documents"] 
            if d["file_name"] != file_name
        ]
        
        # הוספת רשומה חדשה
        state["documents"].append(doc_record)
        state["last_updated"] = datetime.now().isoformat()
        
        self._save_state(state)
    
    def _load_state(self) -> Dict:
        """טעינת state"""
        with open(self.state_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def _save_state(self, state: Dict) -> None:
        """שמירת state"""
        with open(self.state_file, 'w', encoding='utf-8') as f:
            json.dump(state, f, ensure_ascii=False, indent=2)
    
    def get_loaded_documents(self) -> List[str]:
        """רשימת מסמכים שכבר נטענו"""
        state = self._load_state()
        return [doc["file_name"] for doc in state.get("documents", [])]
```

### טעינת State בהפעלת האפליקציה

```python
# src/main.py או src/application.py

from src.vector_store.facade import load_state, initialize_collection
from src.ingestion.facade import ingest_json

def startup():
    """אתחול האפליקציה"""
    # 1. טעינת state
    state = load_state()
    print(f"Found {len(state.get('documents', []))} loaded documents")
    
    # 2. אתחול Milvus
    initialize_collection("documents")
    
    # 3. (אופציונלי) טעינת מסמכים קיימים אם נדרש
    # בדרך כלל Milvus שומר את הנתונים, אז לא צריך לטעון מחדש
    
    print("Application ready!")

def process_document_workflow(pdf_path: str):
    """תהליך מלא: PDF -> JSON -> VDB"""
    # שלב 1-3: SPLITTER (יוצר JSON)
    json_path = process_document(pdf_path)
    
    # שלב 4: Ingestion
    ingest_json(json_path, skip_if_exists=True)
```

---

## סיכום - Checklist למתכנת

### לפני התחלה:
- [ ] התקנת Dependencies
- [ ] קבלת LlamaParse API Key
- [ ] יצירת תיקיות `data/documents/` ו-`data/processed/`

### יישום - SPLITTER (שלבים 1-2):
- [ ] יצירת `llamaparse_wrapper.py` (עם result_type="json")
- [ ] יצירת `json_processor.py` (ולידציה ועיבוד)
- [ ] יצירת `json_serializer.py` (שמירה)
- [ ] יצירת `facade.py` (SPLITTER)
- [ ] יצירת `models.py` (אם נדרש)

**הערה:** אין צורך ב-MarkdownParser כי LlamaParse מחזיר JSON מובנה ישירות!

### יישום - Ingestion (שלב 4):
- [ ] יצירת `json_loader.py`
- [ ] יצירת `embedding_generator.py`
- [ ] יצירת `vdb_inserter.py`
- [ ] יצירת `state_manager.py`
- [ ] יצירת `facade.py` (Ingestion)
- [ ] יצירת `startup.py` (טעינת state בהפעלה)

### בדיקות:
- [ ] Unit tests לכל רכיב
- [ ] Integration test לתהליך מלא
- [ ] בדיקה ידנית של JSON שנוצר

### תיעוד:
- [ ] Docstrings לכל פונקציה
- [ ] הערות בקוד
- [ ] דוגמאות שימוש

---

## שאלות נפוצות (FAQ)

**Q: מה אם LlamaParse API לא זמין?**  
A: יש להוסיף Fallback ל-RecursiveCharacterTextSplitter (יישום עתידי)

**Q: למה LlamaParse מחזיר JSON ולא Markdown?**  
A: עם `result_type="json"`, LlamaParse מחזיר JSON מובנה עם Nodes מוכנים, כולל חלוקה אוטומטית, metadata מתקדם והיררכיה. זה חוסך את הצורך ב-MarkdownParser.

**Q: האם LlamaParse כבר עושה chunking?**  
A: כן! LlamaParse עם `result_type="json"` מחזיר Nodes מחולקים אוטומטית עם היררכיה מובנית. אין צורך ב-MarkdownElementNodeParser.

**Q: כמה זמן לוקח לעבד PDF?**  
A: תלוי בגודל, בדרך כלל 1-5 דקות ל-PDF של 100 עמודים

**Q: מה אם יש שגיאה באמצע?**  
A: ה-JSON נשמר אחרי כל שלב, אפשר להמשיך מהנקודה שנעצרה

**Q: איך בודקים שההיררכיה נכונה?**  
A: פתיחת ה-JSON ובדיקה ידנית של `parent_id` ו-`section_path`

**Q: מה קורה אם מסמך כבר קיים ב-VDB?**  
A: המערכת בודקת checksum ו-document name, ואם קיים - מדלגת על עיבוד מחדש

**Q: איך טוענים את ה-VDB כשהאפליקציה נטענת?**  
A: Milvus שומר את הנתונים באופן קבוע. רק צריך לוודא שה-collection קיים. ה-state file משמש למעקב איזה מסמכים נטענו

**Q: מה אם Embedding נכשל באמצע?**  
A: ה-state נשמר רק אחרי הצלחה מלאה, אז אפשר לנסות שוב. ה-JSON נשאר שמור

**Q: איך יודעים איזה מסמכים כבר נטענו?**  
A: קובץ `data/state.json` מכיל רשימה של כל המסמכים שנטענו עם checksums

---

## גרסאות

- **v1.0** (נוכחי): ארכיטקטורה מלאה עם LlamaParse + MarkdownElementNodeParser
- **v0.1**: טמפלייט ראשוני

---

**לשאלות נוספות או הבהרות, פנה למנהל הפרויקט.**

</div>

