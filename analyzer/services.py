import re

from pypdf import PdfReader
from docx import Document
from pptx import Presentation
from openpyxl import load_workbook
import xlrd


# ============================================================
# CLEAN TEXT
# ============================================================

def clean_research_text(text):
    if not text:
        return ""

    text = str(text)

    # Remove citation markers like [2][3] or [4-5]
    text = re.sub(r"\[\d+(?:-\d+)?\](?:\[\d+(?:-\d+)?\])*", "", text)

    # Remove excessive spaces
    text = re.sub(r"[ \t]+", " ", text)

    # Remove excessive blank lines
    text = re.sub(r"\n\s*\n+", "\n\n", text)

    return text.strip()


# ============================================================
# PDF EXTRACTION
# ============================================================

def extract_pdf_text(uploaded_file):
    reader = PdfReader(uploaded_file)

    pages = []

    for page in reader.pages:
        text = page.extract_text()

        if text:
            pages.append(text)

    return "\n\n".join(pages)


# ============================================================
# DOCX EXTRACTION
# ============================================================

def extract_docx_text(uploaded_file):
    document = Document(uploaded_file)

    paragraphs = []

    for paragraph in document.paragraphs:
        text = paragraph.text.strip()

        if text:
            paragraphs.append(text)

    # Also read tables
    for table in document.tables:

        for row in table.rows:

            row_values = []

            for cell in row.cells:
                cell_text = cell.text.strip()

                if cell_text:
                    row_values.append(cell_text)

            if row_values:
                paragraphs.append(" | ".join(row_values))

    return "\n".join(paragraphs)


# ============================================================
# PPTX EXTRACTION
# ============================================================

def extract_pptx_text(uploaded_file):
    presentation = Presentation(uploaded_file)

    slides_text = []

    for slide_number, slide in enumerate(
        presentation.slides,
        start=1
    ):

        slide_parts = []

        for shape in slide.shapes:

            if hasattr(shape, "text"):

                text = shape.text.strip()

                if text:
                    slide_parts.append(text)

        if slide_parts:

            slides_text.append(
                f"Slide {slide_number}\n"
                + "\n".join(slide_parts)
            )

    return "\n\n".join(slides_text)


# ============================================================
# XLSX EXTRACTION
# ============================================================

def extract_xlsx_text(uploaded_file):

    workbook = load_workbook(
        uploaded_file,
        read_only=True,
        data_only=True
    )

    sheets_text = []

    for worksheet in workbook.worksheets:

        rows_text = []

        for row in worksheet.iter_rows(values_only=True):

            values = []

            for value in row:

                if value is not None:

                    value = str(value).strip()

                    if value:
                        values.append(value)

            if values:

                rows_text.append(
                    " | ".join(values)
                )

        if rows_text:

            sheets_text.append(
                f"Sheet: {worksheet.title}\n"
                + "\n".join(rows_text)
            )

    workbook.close()

    return "\n\n".join(sheets_text)


# ============================================================
# XLS EXTRACTION - OLD EXCEL FORMAT
# ============================================================

def extract_xls_text(uploaded_file):

    workbook = xlrd.open_workbook(
        file_contents=uploaded_file.read()
    )

    sheets_text = []

    for sheet in workbook.sheets():

        rows_text = []

        for row_index in range(sheet.nrows):

            values = []

            for col_index in range(sheet.ncols):

                value = sheet.cell_value(
                    row_index,
                    col_index
                )

                if value is not None:

                    value = str(value).strip()

                    if value:
                        values.append(value)

            if values:

                rows_text.append(
                    " | ".join(values)
                )

        if rows_text:

            sheets_text.append(
                f"Sheet: {sheet.name}\n"
                + "\n".join(rows_text)
            )

    return "\n\n".join(sheets_text)


# ============================================================
# TXT EXTRACTION
# ============================================================

def extract_txt_text(uploaded_file):

    raw_data = uploaded_file.read()

    try:

        return raw_data.decode("utf-8")

    except UnicodeDecodeError:

        return raw_data.decode(
            "utf-8",
            errors="ignore"
        )


# ============================================================
# MAIN DOCUMENT EXTRACTION
# ============================================================

def extract_document_text(uploaded_file):

    filename = uploaded_file.name.lower()

    if filename.endswith(".pdf"):

        return extract_pdf_text(uploaded_file)


    elif filename.endswith(".docx"):

        return extract_docx_text(uploaded_file)


    elif filename.endswith(".pptx"):

        return extract_pptx_text(uploaded_file)


    elif filename.endswith(".xlsx"):

        return extract_xlsx_text(uploaded_file)


    elif filename.endswith(".xls"):

        return extract_xls_text(uploaded_file)


    elif filename.endswith(".txt"):

        return extract_txt_text(uploaded_file)


    else:

        raise ValueError(
            "Unsupported file format."
        )


# ============================================================
# SIMPLE RESEARCH ANALYSIS
# ============================================================

def analyze_research(text):

    text = clean_research_text(text)

    sentences = re.split(
        r"(?<=[.!?])\s+",
        text
    )

    sentences = [
        sentence.strip()
        for sentence in sentences
        if sentence.strip()
    ]

    # --------------------------------------------------------
    # SUMMARY
    # --------------------------------------------------------

    summary_sentences = sentences[:5]

    summary = "\n".join(
        f"- {sentence}" for sentence in summary_sentences
    )


    # --------------------------------------------------------
    # KEYWORDS
    # --------------------------------------------------------

    words = re.findall(
        r"\b[A-Za-z][A-Za-z-]{4,}\b",
        text.lower()
    )

    stop_words = {
        "about",
        "after",
        "again",
        "against",
        "among",
        "because",
        "before",
        "being",
        "between",
        "could",
        "during",
        "first",
        "from",
        "have",
        "into",
        "more",
        "other",
        "over",
        "such",
        "than",
        "their",
        "there",
        "these",
        "they",
        "this",
        "those",
        "through",
        "using",
        "which",
        "while",
        "where",
        "with",
        "would",
        "research",
        "paper",
        "study",
    }

    frequency = {}

    for word in words:

        if word not in stop_words:

            frequency[word] = (
                frequency.get(word, 0) + 1
            )

    sorted_keywords = sorted(
        frequency.items(),
        key=lambda item: item[1],
        reverse=True
    )

    keywords = ", ".join(
        word
        for word, count in sorted_keywords[:10]
    )


    # --------------------------------------------------------
    # KEY FINDINGS
    # --------------------------------------------------------

    finding_sentences = []

    finding_words = [
        "result",
        "results",
        "finding",
        "findings",
        "shows",
        "showed",
        "improved",
        "improvement",
        "accuracy",
        "performance",
        "conclusion",
    ]

    for sentence in sentences:

        lower_sentence = sentence.lower()

        if any(
            word in lower_sentence
            for word in finding_words
        ):

            finding_sentences.append(
                sentence
            )

    if not finding_sentences:

        finding_sentences = sentences[5:10]


    # --------------------------------------------------------
    # METHODOLOGY
    # --------------------------------------------------------

    methodology_sentences = []

    methodology_words = [
        "method",
        "methodology",
        "algorithm",
        "dataset",
        "model",
        "framework",
        "experiment",
        "experimental",
        "approach",
        "technique",
    ]

    for sentence in sentences:

        lower_sentence = sentence.lower()

        if any(
            word in lower_sentence
            for word in methodology_words
        ):

            methodology_sentences.append(
                sentence
            )

    if not methodology_sentences:
        methodology = "Not clearly specified in the paper."
    else:
        methodology = "\n".join(
            f"- {sentence}" for sentence in methodology_sentences[:5]
        )


    # --------------------------------------------------------
    # IMPORTANT RESULTS
    # --------------------------------------------------------

    result_sentences = []

    result_words = [
        "accuracy",
        "precision",
        "recall",
        "f1",
        "result",
        "results",
        "performance",
        "achieved",
        "increase",
        "decrease",
    ]

    for sentence in sentences:

        lower_sentence = sentence.lower()

        if any(
            word in lower_sentence
            for word in result_words
        ):

            result_sentences.append(
                sentence
            )


    # --------------------------------------------------------
    # STRENGTHS
    # --------------------------------------------------------

    strengths = [
        "The study presents a clear research problem.",
        "The research provides useful information related to the selected topic.",
        "The proposed approach can be useful for further research."
    ]


    # --------------------------------------------------------
    # LIMITATIONS
    # --------------------------------------------------------

    limitation_sentences = []

    limitation_words = [
        "limitation",
        "limitations",
        "challenge",
        "challenges",
        "problem",
        "problems",
        "lack",
        "limited",
    ]

    for sentence in sentences:

        lower_sentence = sentence.lower()

        if any(
            word in lower_sentence
            for word in limitation_words
        ):

            limitation_sentences.append(
                sentence
            )

    if not limitation_sentences:
        limitations = "Not clearly specified in the paper."
    else:
        limitations = "\n".join(
            f"- {sentence}" for sentence in limitation_sentences[:5]
        )


    # --------------------------------------------------------
    # RESEARCH GAPS
    # --------------------------------------------------------

    gap_sentences = []

    gap_words = [
        "future work",
        "future research",
        "gap",
        "gaps",
        "further research",
        "remains",
        "need",
        "needs",
    ]

    for sentence in sentences:

        lower_sentence = sentence.lower()

        if any(
            word in lower_sentence
            for word in gap_words
        ):

            gap_sentences.append(
                sentence
            )


    # --------------------------------------------------------
    # FUTURE SCOPE
    # --------------------------------------------------------

    future_scope = [
        "The research can be extended using larger datasets.",
        "Future work can improve the existing methodology.",
        "Additional experiments can be performed to validate the results."
    ]


    # --------------------------------------------------------
    # RESEARCH IDEAS
    # --------------------------------------------------------

    research_ideas = [
        "Apply the approach to a larger dataset.",
        "Compare the proposed approach with other existing methods.",
        "Improve the system using advanced AI and RAG techniques."
    ]


    # --------------------------------------------------------
    # RETURN RESULT
    # --------------------------------------------------------

    return {

        "summary": summary,

        "keywords": keywords,

        "key_findings": "\n".join(
            f"- {sentence}" for sentence in finding_sentences[:5]
        ),

        "methodology": methodology,

        "important_results": "\n".join(
            f"- {sentence}" for sentence in result_sentences[:5]
        ),

        "strengths": "\n".join(
            f"- {point}" for point in strengths
        ),

        "limitations": limitations,

        "research_gaps": "\n".join(
            f"- {sentence}" for sentence in gap_sentences[:5]
        ),

        "future_scope": "\n".join(
            f"- {point}" for point in future_scope
        ),

        "suggested_research_ideas": "\n".join(
            f"- {point}" for point in research_ideas
        ),

        "analysis_sections": [
            section for section in [
                {
                    "title": "Abstract / Summary",
                    "points": [f"- {sentence}" for sentence in summary_sentences]
                },
                {
                    "title": "Key Findings",
                    "points": [f"- {sentence}" for sentence in finding_sentences[:5]]
                },
                {
                    "title": "Research Methodology",
                    "points": [f"- {sentence}" for sentence in methodology_sentences[:5]]
                } if methodology_sentences else None,
                {
                    "title": "Important Results",
                    "points": [f"- {sentence}" for sentence in result_sentences[:5]]
                },
                {
                    "title": "Strengths",
                    "points": [f"- {point}" for point in strengths]
                },
                {
                    "title": "Limitations",
                    "points": [f"- {sentence}" for sentence in limitation_sentences[:5]]
                } if limitation_sentences else None,
                {
                    "title": "Research Gaps",
                    "points": [f"- {sentence}" for sentence in gap_sentences[:5]]
                } if gap_sentences else None,
                {
                    "title": "Future Scope",
                    "points": [f"- {point}" for point in future_scope]
                },
                {
                    "title": "Suggested Research Ideas",
                    "points": [f"- {point}" for point in research_ideas]
                },
                {
                    "title": "Important Keywords",
                    "points": [f"- {keywords}"]
                }
            ] if section is not None and section["points"]
        ]
    }