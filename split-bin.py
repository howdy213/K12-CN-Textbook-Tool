import os

# 转换单位：MB到字节
MB_TO_BYTES = 1024 * 1024
MIN_SIZE_TO_SPLIT = 80 * MB_TO_BYTES  # 大于80MB的文件才拆分
MAX_PART_SIZE = 50 * MB_TO_BYTES     # 每个拆分文件小于50MB

def split_large_files():
    # 从当前目录开始递归查找
    for root, dirs, files in os.walk('.'):
        for file in files:
            file_path = os.path.join(root, file)
            
            # 检查是否是文件且大小超过80MB
            if os.path.isfile(file_path):
                file_size = os.path.getsize(file_path)
                if file_size > MIN_SIZE_TO_SPLIT:
                    print(f"处理大文件: {file_path} ({file_size/MB_TO_BYTES:.2f}MB)")
                    
                    # 计算需要的拆分份数
                    num_parts = (file_size + MAX_PART_SIZE - 1) // MAX_PART_SIZE
                    print(f"将拆分为 {num_parts} 份，每份约 {file_size/(num_parts*MB_TO_BYTES):.2f}MB")
                    
                    # 计算每份的大小，尽可能平均分配
                    part_size = file_size // num_parts
                    remainder = file_size % num_parts
                    
                    try:
                        # 读取原始文件并拆分
                        with open(file_path, 'rb') as in_f:
                            for i in range(1, num_parts + 1):
                                # 计算当前部分的实际大小（前remainder份多1字节）
                                current_part_size = part_size + (1 if i <= remainder else 0)
                                
                                # 拆分文件名为：原始文件名.序号
                                part_file = f"{file_path}.{i}"
                                
                                # 写入拆分文件
                                with open(part_file, 'wb') as out_f:
                                    out_f.write(in_f.read(current_part_size))
                                
                                print(f"已创建拆分文件: {part_file} ({current_part_size/MB_TO_BYTES:.2f}MB)")
                        
                        # 拆分完成后删除原始文件
                        os.remove(file_path)
                        print(f"已删除原始文件: {file_path}")
                        
                    except Exception as e:
                        print(f"拆分文件 {file_path} 时出错: {str(e)}")
                        # 出错时清理已创建的拆分文件
                        for i in range(1, num_parts + 1):
                            part_file = f"{file_path}.{i}"
                            if os.path.exists(part_file):
                                os.remove(part_file)

if __name__ == "__main__":
    try:
        split_large_files()
        print("所有大文件处理完成")
    except Exception as e:
        print(f"处理过程中出错: {str(e)}")
