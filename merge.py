import os
import shutil
import fitz  #pymupdf
from tqdm import tqdm

def merge_pdfs(input_files, output_path):
    """使用PyMuPDF合并PDF文件，返回是否成功"""
    try:
        # 创建一个新的PDF文档
        merged_doc = fitz.open()
        
        for pdf_path in input_files:
            # 尝试打开单个PDF
            try:
                with fitz.open(pdf_path) as src_doc:
                    merged_doc.insert_pdf(src_doc)
            except Exception as e:
                tqdm.write(f"  警告：无法处理文件 {os.path.basename(pdf_path)} - 错误：{str(e)}")
                continue
        
        # 保存合并后的文件
        if len(merged_doc) > 0:  # 确保有内容才保存
            merged_doc.save(output_path)
            merged_doc.close()
            return True
        else:
            tqdm.write("  合并失败：没有有效内容可合并")
            return False
            
    except Exception as e:
        tqdm.write(f"  合并过程出错：{str(e)}")
        return False

def process_pdf_folders(root_dir):
    """处理所有包含-split的文件夹"""
    # 收集所有目标文件夹
    target_folders = []
    for dirpath, _, _ in os.walk(root_dir):
        if "-split" in os.path.basename(dirpath):
            target_folders.append(dirpath)
    
    # 遍历处理每个文件夹，使用tqdm创建单个进度条
    for folder in tqdm(target_folders, desc="总体进度", unit="文件夹"):
        # 获取父目录和输出文件名（例如：xxx-split → xxx.pdf）
        parent_dir = os.path.dirname(folder)
        folder_name = os.path.basename(folder)
        output_name = folder_name.replace("-split", ".pdf")
        output_path = os.path.join(parent_dir, output_name)
        
        # 收集文件夹中的PDF文件（按名称排序，确保顺序正确）
        pdf_files = [
            os.path.join(folder, f) 
            for f in sorted(os.listdir(folder)) 
            if f.lower().endswith(".pdf")
        ]
        
        if not pdf_files:
            tqdm.write(f"\n跳过空文件夹：{folder}")
            continue
        
        tqdm.write(f"\n合并：{output_name}（{len(pdf_files)}个文件）")
        
        # 执行合并
        merge_success = merge_pdfs(
            pdf_files, 
            output_path
        )
        
        # 根据合并结果处理原文件夹
        if merge_success:
            try:
                shutil.rmtree(folder)  # 删除整个文件夹
                tqdm.write(f"  合并成功，已删除原文件夹：{folder}")
            except Exception as e:
                tqdm.write(f"  合并成功，但删除文件夹失败：{str(e)}")
        else:
            tqdm.write(f"  合并失败，保留原文件夹：{folder}")
        tqdm.write("-" * 50)

if __name__ == "__main__":
    # 程序所在目录作为根目录
    root_dir = os.path.dirname(os.path.abspath(__file__))
    print(f"开始处理目录：{root_dir}\n")
    process_pdf_folders(root_dir)
    print("\n处理完成")
