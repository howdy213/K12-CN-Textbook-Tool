import os
import fitz  # pymupdf库
import math
from tqdm import tqdm

MAX_SIZE = 50 * 1024 * 1024
MAX_SIZE_SPLIT = 45 * 1024 * 1024
PROGRESS_BAR_LENGTH = 50

def split_large_pdf(file_path):
    """拆分单个大于50MB的PDF文件"""
    try:
        # 获取文件大小
        file_size = os.path.getsize(file_path)
        
        # 如果文件不大于50MB，则不需要拆分
        if file_size <= MAX_SIZE:
            return False
        
        # 打开PDF文件
        doc = fitz.open(file_path)
        total_pages = doc.page_count
        
        if total_pages == 0:
            print(f"\n警告: {file_path} 没有页面，跳过处理")
            return True
        
        # 计算理论上需要的拆分份数（向上取整）
        num_splits = math.ceil(file_size / MAX_SIZE_SPLIT)
        pages_per_split = math.ceil(total_pages / num_splits)
        
        # 获取文件名（不含扩展名）和目录
        file_dir = os.path.dirname(file_path)
        file_name = os.path.splitext(os.path.basename(file_path))[0]
        
        # 创建拆分文件夹
        split_dir = os.path.join(file_dir, f"{file_name}-split")
        os.makedirs(split_dir, exist_ok=True)
        
        # 记录生成的拆分文件
        generated_files = []
        
        # 拆分PDF并保存
        for i in range(num_splits):
            start_page = i * pages_per_split
            end_page = min((i + 1) * pages_per_split, total_pages)
            
            # 创建新的PDF文档
            new_doc = fitz.open()
            new_doc.insert_pdf(doc, from_page=start_page, to_page=end_page - 1)
            
            # 保存拆分后的文件
            output_file = os.path.join(split_dir, f"{file_name}-{i+1}.pdf")
            new_doc.save(output_file)
            new_doc.close()

            generated_files.append(output_file)
        
        doc.close()
        # 验证所有拆分文件都已生成
        all_files_generated = all(os.path.exists(f) for f in generated_files)
        
        # 验证总页数是否匹配
        total_generated_pages = 0
        for f in generated_files:
            try:
                with fitz.open(f) as generated_doc:
                    total_generated_pages += generated_doc.page_count
            except:
                total_generated_pages = -1
                break
        
        pages_match = (total_generated_pages == total_pages)
        
        # 如果所有检查都通过，则删除原文件
        if all_files_generated and pages_match:
            try:
                os.remove(file_path)
            except Exception as e:
                print(f"\n删除原文件 {file_path} 失败: {str(e)}")
        
        return True
        
    except Exception as e:
        print(f"\n处理 {file_path} 时出错: {str(e)}")
        return True

def collect_large_pdfs(directory):
    """收集所有需要处理的大PDF文件"""
    large_pdfs = []
    for root, dirs, files in os.walk(directory):
        for file in files:
            if file.lower().endswith('.pdf'):
                file_path = os.path.join(root, file)
                if os.path.getsize(file_path) > MAX_SIZE:
                    large_pdfs.append(file_path)
    return large_pdfs

def process_pdfs_with_progress(pdf_files):
    # 创建固定长度的进度条
    with tqdm(total=len(pdf_files), desc="处理PDF文件", unit="个", 
              ncols=PROGRESS_BAR_LENGTH, bar_format='{l_bar}{bar}| {n_fmt}/{total_fmt} [{elapsed}<{remaining}]') as pbar:
        for file_path in pdf_files:
            # 显示当前处理的文件名
            file_name = os.path.basename(file_path)
            display_name = file_name if len(file_name) <= 30 else f"{file_name[:27]}..."
            pbar.set_postfix_str(f"处理中: {display_name}")
            split_large_pdf(file_path)
            pbar.update(1)

if __name__ == "__main__":
    # 获取程序所在目录
    current_dir = os.path.dirname(os.path.abspath(__file__))
    print(f"开始处理目录: {current_dir} 及其子目录")
    
    # 收集所有需要处理的大PDF文件
    large_pdfs = collect_large_pdfs(current_dir)
    print(f"发现 {len(large_pdfs)} 个大于50MB的PDF文件需要处理")
    
    # 带进度条处理这些文件
    if large_pdfs:
        process_pdfs_with_progress(large_pdfs)
    print("处理完成")
    
