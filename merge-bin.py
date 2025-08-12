import os
import re

def merge_split_files():
    # 从当前目录开始递归查找
    for root, dirs, files in os.walk('.'):
        # 提取所有带有 .数字 后缀的文件（数字从1开始）
        split_files = []
        for f in files:
            match = re.match(r'^(.*)\.(\d+)$', f)
            if match:
                base_name = match.group(1)
                try:
                    num = int(match.group(2))
                    if num >= 1:  # 从1开始处理序号
                        split_files.append((base_name, num, f))
                except ValueError:
                    continue
        
        # 按基础文件名分组
        file_groups = {}
        for base_name, num, full_name in split_files:
            if base_name not in file_groups:
                file_groups[base_name] = []
            file_groups[base_name].append((num, full_name))
        
        # 处理每个文件组
        for base_name, parts in file_groups.items():
            # 确保有拆分文件才进行合并
            if len(parts) > 0:
                parts.sort()
                original_file = os.path.join(root, base_name)
                
                print(f"合并文件: {original_file}")
                print(f"找到 {len(parts)} 个拆分部分")
                
                # 创建一个临时文件来存储合并结果
                temp_file = f"{original_file}.merged"
                try:
                    with open(temp_file, 'wb') as out_f:
                        for num, file in parts:
                            file_path = os.path.join(root, file)
                            print(f"添加拆分文件 {num}: {file_path}")
                            with open(file_path, 'rb') as in_f:
                                out_f.write(in_f.read())
                
                    # 删除所有拆分文件
                    for num, file in parts:
                        file_path = os.path.join(root, file)
                        os.remove(file_path)
                        print(f"已删除拆分文件 {num}: {file_path}")
                
                    # 将临时文件重命名为原始文件
                    os.rename(temp_file, original_file)
                    print(f"合并完成: {original_file}")
                
                except Exception as e:
                    print(f"合并文件 {original_file} 时出错: {str(e)}")
                    # 清理临时文件
                    if os.path.exists(temp_file):
                        os.remove(temp_file)

if __name__ == "__main__":
    try:
        merge_split_files()
        print("所有可合并的文件处理完成")
    except Exception as e:
        print(f"合并过程中出错: {str(e)}")
