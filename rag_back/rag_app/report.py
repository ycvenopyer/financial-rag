import fitz
import markdown2
import uuid
import os
# from config import REPORT_FOLDER
REPORT_FOLDER="report"
def generate_pdf(content):
    if not os.path.exists(REPORT_FOLDER):
        os.makedirs(REPORT_FOLDER)
    pdf_name=generate_random_pdfname()
    path=REPORT_FOLDER+"\\"+pdf_name
    generate_md_to_pdf(content,path)
    return pdf_name


def generate_md_to_pdf(content,filename):
    html = markdown2.markdown(content)
    
    doc = fitz.open()
    page = doc.new_page()
    
    # 设置页边距
    margin = 80
    inner_rect = fitz.Rect(
        margin,               # 左边距
        margin,               # 上边距
        page.rect.width - margin,  # 右边距
        page.rect.height - margin  # 下边距
    )
    
    page.insert_htmlbox(inner_rect, html)
    doc.save(filename)
    doc.close()

def generate_random_pdfname():
    return f"{uuid.uuid4().hex}.pdf"