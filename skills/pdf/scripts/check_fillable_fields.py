import sys
from pypdf import PdfReader

"""
Usage: uv run --project "$PDF_SKILL_DIR" python "$PDF_SKILL_DIR/scripts/check_fillable_fields.py" <file.pdf>
"""


reader = PdfReader(sys.argv[1])
if (reader.get_fields()):
    print("This PDF has fillable form fields")
else:
    print("This PDF does not have fillable form fields; you will need to visually determine where to enter data")
