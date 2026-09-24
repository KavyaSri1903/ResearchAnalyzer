# ResearchAnalyzer: AI-Powered NLP System for Academic Literature

## 1. Problem Statement
Researchers and students spend countless hours reading lengthy academic papers to extract core methodologies, findings, limitations, and future scope. There is a need for an automated system capable of parsing multiple document formats and semantically extracting this key information to accelerate literature reviews.

## 2. Objectives
- To develop a web-based platform capable of parsing PDF, DOCX, PPTX, XLSX, and TXT files.
- To implement an extractive Natural Language Processing (NLP) pipeline utilizing frequency and position-based sentence scoring.
- To accurately extract abstracts, objectives, methodologies, findings, limitations, research gaps, and future scope.
- To generate intelligent research directions based on the identified gaps and future work.
- To provide a dashboard for users to track, download, and compare their analyzed papers.

## 3. Features
- **Multi-Format Support**: Extracts text flawlessly from PDFs, Word Docs, PowerPoints, Excel files, and text files.
- **Intelligent NLP Scoring**: Uses word-frequency (frequency-based), positional weighting, and length normalization to score and extract the most informative sentences.
- **Dynamic Insight Extraction**: Detects over 12 unique sections of a research paper (Methodology, Results, Gaps, etc.).
- **Paper Comparison**: Side-by-side analytical comparison of two research papers.
- **Report Generation**: Export analyses professionally as TXT or PDF documents.
- **Secure Architecture**: Complete user authentication, session security, and isolated workspace data.

## 4. Technology Stack
- **Backend**: Python, Django
- **Frontend**: HTML5, CSS3, JavaScript, Chart.js, Bootstrap 5
- **Database**: MySQL 8.x
- **NLP / Document Processing**: PyPDF, python-docx, python-pptx, openpyxl, reportlab

## 5. NLP Methodology
1. **Text Extraction**: Cleanly extracts raw text and strips citations/references using Regex.
2. **Sentence Segmentation**: Splits paragraphs into individual sentences.
3. **Stop-word Removal**: Expands default stop-words with academic-specific terms (e.g., "paper", "study", "using").
4. **Keyword Extraction**: Identifies the highest-frequency meaningful words and extracts contextual bigrams (e.g., "machine learning").
5. **Sentence Classification & Scoring**: Evaluates sentences based on dense terminology, physical position within the text, and structural length.
6. **Section Matching**: Aggregates the highest-scoring sentences into relevant academic categories.

## 6. Installation & Setup
1. **Clone the repository:**
   ```bash
   git clone https://github.com/yourusername/majorproject-2026.git
   cd "majorproject-2026"
   ```
2. **Create a virtual environment:**
   ```bash
   python -m venv .venv
   ```
3. **Configure Environment Variables:**
   Create a `.env` file based on `.env.example`:
   ```env
   DB_NAME=research_analyzer
   DB_USER=root
   DB_PASSWORD=YOUR_MYSQL_PASSWORD
   DB_HOST=127.0.0.1
   DB_PORT=3306
   ```
4. **Install dependencies:**
   ```bash
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```
5. **Setup Database:**
   *(This automatically creates the MySQL database and runs migrations)*
   ```bash
   .\.venv\Scripts\python.exe manage.py setup_database
   ```
6. **Run the Server:**
   ```bash
   .\.venv\Scripts\python.exe manage.py runserver
   ```

## 7. Testing
To run the automated test suite covering authentication, extraction, and security:
```bash
python manage.py test
```

## 8. Limitations & Future Scope
- **Current Limitations**: The system uses *extractive* summarization, meaning it relies on the author's original sentences. It occasionally misses implicit methodology details and struggles with heavily malformed two-column PDFs.
- **Future Scope**: Integrating an LLM (Large Language Model) API for *abstractive* summarization, adding OCR for scanned PDFs, and introducing citation network graphing.

## 9. Authors & License
Developed as a Final Year Major Project (2026).
License: MIT
