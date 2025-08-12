import os

def find_matching_pairs(start_dir):
    """递归查找满足条件的(文件夹x、文件y)组合"""
    matches = []
    
    # 遍历当前目录中的所有项目
    for item in os.listdir(start_dir):
        item_path = os.path.join(start_dir, item)
        
        # 如果是目录，递归查找其子目录
        if os.path.isdir(item_path):
            matches.extend(find_matching_pairs(item_path))
    
    # 收集当前目录下的所有文件夹和文件
    folders = []
    files = []
    
    for item in os.listdir(start_dir):
        item_path = os.path.join(start_dir, item)
        if os.path.isdir(item_path):
            folders.append((item, item_path))
        elif os.path.isfile(item_path):
            files.append((item, item_path))
    
    # 检查是否存在满足条件的组合
    for file_name, file_path in files:
        # 获取文件去掉后缀名的名字
        file_name_without_ext = os.path.splitext(file_name)[0]
        
        for folder_name, folder_path in folders:
            # 检查文件夹名是否包含文件名（无后缀）
            if file_name_without_ext in folder_name:
                matches.append((folder_path, file_path))
    
    return matches

def delete_files(file_paths):
    """显示文件列表并询问用户是否确认删除"""
    if not file_paths:
        return
        
    print("\n找到以下符合条件的文件:")
    for i, file_path in enumerate(file_paths, 1):
        print(f"{i}. {file_path}")
    
    confirm = input("\n是否要删除这些文件? (y/n): ").strip().lower()
    if confirm == 'y' or confirm == 'yes':
        deleted_count = 0
        failed_count = 0
        
        for file_path in file_paths:
            try:
                os.remove(file_path)
                print(f"已删除: {file_path}")
                deleted_count += 1
            except Exception as e:
                print(f"删除失败 {file_path}: {str(e)}")
                failed_count += 1
        
        print(f"\n操作完成: 成功删除 {deleted_count} 个文件, {failed_count} 个文件删除失败")
    else:
        print("已取消删除操作")

if __name__ == "__main__":
    current_dir = os.path.dirname(os.path.abspath(__file__))
    print(f"从目录开始查找: {current_dir}")
    
    # 查找满足条件的组合
    matching_pairs = find_matching_pairs(current_dir)
    
    # 提取所有要删除的文件y的路径
    files_to_delete = [file_path for (_, file_path) in matching_pairs]
    delete_files(files_to_delete)
    
