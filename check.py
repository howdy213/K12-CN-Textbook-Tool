import os
import fitz  # pymupdf库
from tqdm import tqdm

def find_pdf_files(directory):
    """递归查找目录中的所有PDF文件"""
    pdf_files = []
    for root, dirs, files in os.walk(directory):
        for file in files:
            if file.lower().endswith('.pdf'):
                pdf_files.append(os.path.join(root, file))
    return pdf_files

def is_pdf_corrupted(file_path):
    """使用pymupdf检查PDF文件是否损坏"""
    try:
        # 尝试打开PDF文件
        doc = fitz.open(file_path)
        
        # 检查是否有页面
        if doc.page_count == 0:
            doc.close()
            return True
            
        # 尝试加载第一页
        page = doc[0]
        
        # 尝试获取页面文本（进一步验证）
        _ = page.get_text()
        
        # 关闭文档
        doc.close()
        return False
        
    except Exception as e:
        # 捕获所有可能的异常，判断为损坏
        print(f"\n检查 {file_path} 时出错: {str(e)}")
        return True

def main():
    # 获取当前工作目录
    current_dir = os.getcwd()
    print(f"正在从目录 {current_dir} 开始递归查找PDF文件...")

    # 查找所有PDF文件
    pdf_files = find_pdf_files(current_dir)
    total = len(pdf_files)
    
    if total == 0:
        print("未找到任何PDF文件。")
        return

    print(f"共找到 {total} 个PDF文件，开始检查是否损坏...\n")

    # 检查每个PDF文件，使用tqdm显示进度条
    corrupted_files = []
    for file_path in tqdm(pdf_files, desc="检查进度", unit="个文件"):
        if is_pdf_corrupted(file_path):
            corrupted_files.append(file_path)

    # 输出结果
    print("\n检查完成！")
    print(f"总检查文件数: {total}")
    print(f"损坏的PDF文件数: {len(corrupted_files)}")

    if corrupted_files:
        print("\n损坏的PDF文件列表:")
        for file in corrupted_files:
            print(f"- {file}")

if __name__ == "__main__":
    main()
    
