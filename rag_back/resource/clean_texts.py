import os
import hashlib
from pathlib import Path
from tqdm import tqdm


# 该文件用于检索前处理，去除无关和重复的文本，
# 处理后的文本文件保存在 `resource_clean/` 目录下。

# 可以调用process_file处理单个文件，需要给定输入和输出路径。

# ========== 1. 无关内容过滤 ==========
blacklist_keywords = [
    "联系我们", "免责声明", "版权所有", "客服", "公司地址", "广告",
    "扫描二维码", "点击这里", "下一页", "上一页", "邮箱", "电话",
    "本页内容仅供参考", "未经许可不得转载", "友情链接", "隐私政策", "法律声明",
    "投资有风险", "风险提示", "市场有风险", "请谨慎投资", "意见反馈", "关于我们",
    "网站地图", "技术支持", "备案号", "ICP备", "京公网安备", "主办单位", "承办单位",
    "赞助单位", "合作伙伴", "免责声明", "数据来源", "数据仅供参考", "投资建议",
    "投资顾问", "投资咨询", "客服热线", "服务热线", "官方微信", "官方微博",
    "APP下载", "客户端下载", "手机版", "电脑版", "注册", "登录", "退出登录",
    "用户协议", "服务条款", "常见问题", "帮助中心", "联系我们", "意见反馈",
    "版权所有", "未经授权", "不得转载", "如有侵权", "请联系删除", "声明", "公告",
    "新闻稿", "广告合作", "商务合作", "招聘信息", "加入我们", "招聘", "人才招聘",
    "免责声明", "风险揭示", "风险提示", "仅供参考", "不构成投资建议", "投资需谨慎"
]

def is_relevant(text):
    if not text.strip():
        return False
    for keyword in blacklist_keywords:
        if keyword in text:
            return False
    return True

# ========== 2. 分块（滑动窗口） ==========
def chunk_text(text, max_chars=300, stride=200):
    chunks = []
    i = 0
    while i < len(text):
        chunk = text[i:i + max_chars]
        if len(chunk.strip()) >= 50:
            chunks.append(chunk.strip())
        i += stride
    return chunks

# ========== 3. 精确去重 ==========
def deduplicate_by_hash(chunks):
    seen = set()
    result = []
    for chunk in chunks:
        h = hashlib.md5(chunk.encode('utf-8')).hexdigest()
        if h not in seen:
            seen.add(h)
            result.append(chunk)
    return result

# ========== 5. 主处理函数 ==========
def process_file(input_path, output_path):
    with open(input_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    # Step 1: 过滤无关内容
    filtered = [line.strip() for line in lines if is_relevant(line)]

    # Step 2: 分块
    joined = "\n".join(filtered)
    chunks = chunk_text(joined)

    # Step 3: 精确去重
    chunks = deduplicate_by_hash(chunks)

    # Step 5: 写入结果
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        for chunk in chunks:
            f.write(chunk.strip() + "\n\n")

# ========== 6. 递归批处理 ==========
def process_all_txt_files(input_dir, output_dir):
    input_dir = Path(input_dir)
    output_dir = Path(output_dir)
    txt_files = list(input_dir.rglob("*.txt"))

    print(f"找到 {len(txt_files)} 个 .txt 文件，开始处理...")

    for txt_path in tqdm(txt_files):
        relative_path = txt_path.relative_to(input_dir)
        output_path = output_dir / relative_path
        try:
            process_file(txt_path, output_path)
        except Exception as e:
            print(f"处理文件失败：{txt_path}，错误：{e}")

# ========== 7. 启动 ==========
if __name__ == "__main__":
    process_all_txt_files("resource", "resource_clean")
    print("所有文件处理完成，处理后的文件保存在 resource_clean/")
