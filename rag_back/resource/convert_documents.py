from pathlib import Path
from bs4 import BeautifulSoup
import markdown
import pdfplumber

# 转换pdf/html/md/docx文档为txt文件,保留表格结构

def extract_tables(table: list[list[str]]) -> str:
    """Convert table (2D list) into markdown format"""
    if not table or not any(table):
        return ""
    headers = table[0]
    rows = table[1:]

    md = ["| " + " | ".join(headers) + " |"]
    md.append("|" + "|".join(["---"] * len(headers)) + "|")
    for row in rows:
        md.append("| " + " | ".join(row) + " |")
    return "[TABLE]\n" + "\n".join(md)

# ---------------- 文档读取函数 ---------------- #

def load_pdf(path):
    blocks = []
    try:
        with pdfplumber.open(path) as pdf:
            for page in pdf.pages:
                # 文本
                text = page.extract_text()
                if text:
                    lines = [line.strip() for line in text.split('\n') if line.strip()]
                    blocks.extend(lines)
                # 表格
                for table in page.extract_tables():
                    if table:
                        md = extract_tables(table)
                        blocks.append(md)
    except Exception as e:
        print(f"[ERROR] 处理 PDF 失败: {path}: {e}")
    return blocks

def load_html(path):
    blocks = []
    with open(path, 'r', encoding='utf-8') as f:
        soup = BeautifulSoup(f, 'html.parser')
        # 文本段
        for tag in soup.find_all(['p', 'li', 'h1', 'h2', 'h3']):
            text = tag.get_text(strip=True)
            if text:
                blocks.append(text)
        # 表格
        for table in soup.find_all('table'):
            rows = []
            for row in table.find_all('tr'):
                cells = [cell.get_text(strip=True) for cell in row.find_all(['td', 'th'])]
                if cells:
                    rows.append(cells)
            if rows:
                md = extract_tables(rows)
                blocks.append(md)
    return blocks

def load_md(path):
    with open(path, 'r', encoding='utf-8') as f:
        html = markdown.markdown(f.read())
    soup = BeautifulSoup(html, 'html.parser')
    blocks = []
    for tag in soup.find_all(['p', 'li', 'h1', 'h2', 'h3']):
        text = tag.get_text(strip=True)
        if text:
            blocks.append(text)
    for table in soup.find_all('table'):
        rows = []
        for row in table.find_all('tr'):
            cells = [cell.get_text(strip=True) for cell in row.find_all(['td', 'th'])]
            if cells:
                rows.append(cells)
        if rows:
            md = extract_tables(rows)
            blocks.append(md)
    return blocks

# ---------------- 主入口函数 ---------------- #

def load_document(path: Path) -> list[str]:
    suffix = path.suffix.lower()
    if suffix == '.pdf':
        return load_pdf(path)
    elif suffix in ['.html', '.htm']:
        return load_html(path)
    elif suffix == '.md':
        return load_md(path)
    else:
        print(f"[SKIP] 不支持的文件类型: {path}")
        return []

def process_document(input_file, output_file):
    input_file = Path(input_file)
    output_file = Path(output_file)
    """处理单个文件并输出为txt"""
    content = load_document(input_file)
    if not content:
        print(f"[SKIP] 空内容: {input_file}")
        return
    output_file.parent.mkdir(parents=True, exist_ok=True)
    with open(output_file, 'w', encoding='utf-8') as f:
        for block in content:
            f.write(block + '\n\n')
    print(f"已处理单文件: {input_file} -> {output_file}")

def process_documents(input_dir, output_dir):
    input_dir = Path(input_dir)
    output_dir = Path(output_dir)
    supported_exts = ['.pdf', '.html', '.htm', '.md']

    files = list(input_dir.rglob("*"))
    for file in files:
        if file.is_file() and file.suffix.lower() in supported_exts:
            print(f"处理文件: {file}")
            rel_path = file.relative_to(input_dir)
            out_file = output_dir / rel_path.with_suffix('.txt')
            process_document(file, out_file)
    print("所有文件处理完成。")

# ---------------- 运行入口 ---------------- #

if __name__ == "__main__":
    
    input_dir = "temp_files"
    output_dir = "temp_files_processed"
    process_documents(input_dir, output_dir)
    print(f"已处理 {input_dir} 中的文档，结果保存在 {output_dir}。")
