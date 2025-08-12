import os
import requests
import argparse
from urllib.parse import urlparse
import warnings
import re
from datetime import datetime

def get_local_files(local_path, ignore_patterns=None):
    """递归获取本地文件夹中的所有文件路径，支持过滤模式"""
    local_files = set()
    ignore_patterns = ignore_patterns or []
    
    if not os.path.exists(local_path):
        print(f"错误：本地路径 '{local_path}' 不存在")
        return None
    
    # 编译忽略模式为正则表达式
    ignore_regex = [re.compile(pattern) for pattern in ignore_patterns]
    
    for root, dirs, files in os.walk(local_path):
        # 计算相对路径并标准化分隔符为正斜杠
        relative_root = os.path.relpath(root, local_path)
        if relative_root == '.':
            relative_root = ''
        
        # 处理文件
        for file in files:
            # 构建相对路径
            if relative_root:
                file_path = f"{relative_root}/{file}"
            else:
                file_path = file
            
            # 标准化路径为正斜杠
            file_path = file_path.replace(os.sep, '/')
            
            # 检查是否需要忽略该文件
            ignore = False
            for pattern in ignore_regex:
                if pattern.search(file_path):
                    ignore = True
                    break
            if ignore:
                continue
                
            local_files.add(file_path)
    
    return local_files

def get_github_repo_info(repo_url):
    """从GitHub仓库URL解析出用户名和仓库名"""
    parsed_url = urlparse(repo_url)
    path_parts = parsed_url.path.strip('/').split('/')
    
    if len(path_parts) < 2:
        return None, None
    
    return path_parts[0], path_parts[1]

def get_github_files(username, repo, branch='main', token=None, disable_ssl_verify=False):
    """通过GitHub API获取仓库中的所有文件路径"""
    github_files = set()
    api_url = f"https://api.github.com/repos/{username}/{repo}/git/trees/{branch}?recursive=1"
    
    headers = {}
    if token:
        headers['Authorization'] = f'token {token}'
    
    try:
        # 处理SSL验证设置
        verify_ssl = not disable_ssl_verify
        if disable_ssl_verify:
            # 禁用SSL验证时发出警告
            warnings.warn("已禁用SSL证书验证！")
        
        response = requests.get(api_url, headers=headers, verify=verify_ssl)
        response.raise_for_status()  # 抛出HTTP错误
        
        data = response.json()
        
        if 'tree' not in data:
            print("无法获取仓库文件结构")
            return None
        
        for item in data['tree']:
            if item['type'] == 'blob':  # 只考虑文件，不考虑文件夹
                # 标准化路径为正斜杠
                file_path = item['path'].replace('\\', '/')
                github_files.add(file_path)
        
        return github_files
    
    except requests.exceptions.RequestException as e:
        print(f"获取GitHub文件时出错: {e}")
        return None

def compare_files(local_files, github_files, case_sensitive=True):
    """比较本地文件和GitHub文件的差异"""
    if not local_files or not github_files:
        return None
    
    # 如果需要大小写不敏感比较，先转换为小写
    if not case_sensitive:
        local_lower = {path.lower(): path for path in local_files}
        github_lower = {path.lower(): path for path in github_files}
        
        # 找出共同文件（原始路径）
        common_lower = set(local_lower.keys()) & set(github_lower.keys())
        common = {local_lower[path] for path in common_lower}
        
        # 本地独有
        only_local = local_files - common
        
        # GitHub独有
        only_github = github_files - {github_lower[path] for path in common_lower}
    else:
        # 大小写敏感比较
        common = local_files & github_files
        only_local = local_files - common
        only_github = github_files - common
    
    return {
        'only_local': sorted(only_local),
        'only_github': sorted(only_github),
        'common': sorted(common),
        'total_local': len(local_files),
        'total_github': len(github_files),
        'total_common': len(common)
    }

def print_results(results, show_common=False):
    """打印比较结果，支持显示共同文件"""
    if not results:
        print("无法生成比较结果")
        return
    
    print(f"\n比较结果:")
    print(f"本地文件总数: {results['total_local']}")
    print(f"GitHub文件总数: {results['total_github']}")
    print(f"共同存在的文件: {results['total_common']}")
    
    print(f"\n仅存在于本地的文件 ({len(results['only_local'])}):")
    # 只显示前20个和最后20个，避免输出过多
    if len(results['only_local']) > 40:
        for file in results['only_local'][:20]:
            print(f"  - {file}")
        print("  ... 省略中间部分 ...")
        for file in results['only_local'][-20:]:
            print(f"  - {file}")
    else:
        for file in results['only_local']:
            print(f"  - {file}")
    
    print(f"\n仅存在于GitHub的文件 ({len(results['only_github'])}):")
    if len(results['only_github']) > 40:
        for file in results['only_github'][:20]:
            print(f"  - {file}")
        print("  ... 省略中间部分 ...")
        for file in results['only_github'][-20:]:
            print(f"  - {file}")
    else:
        for file in results['only_github']:
            print(f"  - {file}")
    
    # 可选显示共同文件
    if show_common:
        print(f"\n共同存在的文件 ({len(results['common'])}):")
        if len(results['common']) > 40:
            for file in results['common'][:20]:
                print(f"  - {file}")
            print("  ... 省略中间部分 ...")
            for file in results['common'][-20:]:
                print(f"  - {file}")
        else:
            for file in results['common']:
                print(f"  - {file}")

def save_results_to_file(results, output_path, local_path, github_url, branch, case_sensitive):
    """将完整结果保存到文件"""
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            # 写入基本信息和时间戳
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            f.write(f"文件比较结果 - 生成时间: {timestamp}\n\n")
            f.write(f"本地文件夹: {local_path}\n")
            f.write(f"GitHub仓库: {github_url}\n")
            f.write(f"分支: {branch}\n")
            f.write(f"比较模式: {'大小写敏感' if case_sensitive else '大小写不敏感'}\n\n")
            
            # 写入统计信息
            f.write("=== 统计信息 ===\n")
            f.write(f"本地文件总数: {results['total_local']}\n")
            f.write(f"GitHub文件总数: {results['total_github']}\n")
            f.write(f"共同存在的文件: {results['total_common']}\n")
            f.write(f"仅存在于本地的文件: {len(results['only_local'])}\n")
            f.write(f"仅存在于GitHub的文件: {len(results['only_github'])}\n\n")
            
            # 写入仅存在于本地的文件
            f.write("=== 仅存在于本地的文件 ===\n")
            for file in results['only_local']:
                f.write(f"{file}\n")
            f.write("\n")
            
            # 写入仅存在于GitHub的文件
            f.write("=== 仅存在于GitHub的文件 ===\n")
            for file in results['only_github']:
                f.write(f"{file}\n")
            f.write("\n")
            
            # 写入共同存在的文件
            f.write("=== 共同存在的文件 ===\n")
            for file in results['common']:
                f.write(f"{file}\n")
        
        print(f"\n完整结果已保存到: {os.path.abspath(output_path)}")
        return True
    except Exception as e:
        print(f"保存结果到文件时出错: {e}")
        return False

def get_missing_args(args):
    """交互式获取缺失的参数"""
    # 检查并获取本地路径
    if not args.local_path:
        while True:
            local_path = input("请输入本地文件夹路径: ").strip()
            if local_path:
                args.local_path = local_path
                break
            print("本地路径不能为空，请重新输入")
    
    # 检查并获取GitHub URL
    if not args.github_url:
        while True:
            github_url = input("请输入GitHub仓库URL (例如: https://github.com/username/repo): ").strip()
            if github_url:
                args.github_url = github_url
                break
            print("GitHub URL不能为空，请重新输入")
    
    # 询问分支（使用默认值但允许修改）
    if not args.branch:
        branch = input(f"请输入GitHub仓库分支 (默认为'main'): ").strip()
        args.branch = branch if branch else 'main'
    
    # 询问是否需要使用token
    if not args.token:
        use_token = input("是否需要使用GitHub访问令牌? (y/n，默认为n): ").strip().lower()
        if use_token == 'y':
            args.token = input("请输入GitHub访问令牌: ").strip()
    
    # 询问是否禁用SSL验证
    if not args.disable_ssl_verify:
        disable_ssl = input("是否禁用SSL证书验证? (y/n，默认为n，仅在证书验证失败时使用): ").strip().lower()
        args.disable_ssl_verify = (disable_ssl == 'y')
    
    # 询问是否忽略大小写
    if args.case_sensitive is None:
        case_insen = input("是否忽略大小写比较? (y/n，默认为n): ").strip().lower()
        args.case_sensitive = not (case_insen == 'y')
    
    # 询问是否显示共同文件
    if args.show_common is None:
        show_common = input("是否显示共同存在的文件? (y/n，默认为n): ").strip().lower()
        args.show_common = (show_common == 'y')
    
    # 询问是否忽略隐藏文件
    if args.ignore_hidden is None:
        ignore_hidden = input("是否忽略隐藏文件? (y/n，默认为y): ").strip().lower()
        args.ignore_hidden = (ignore_hidden != 'n')  # 默认忽略
    
    # 询问是否保存结果到文件
    if args.output is None:
        save_file = input("是否将完整结果保存到文件? (y/n，默认为y): ").strip().lower()
        if save_file == 'n':
            args.output = False
        else:
            # 默认文件名
            default_filename = f"comparison_result_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            filename = input(f"请输入保存文件名 (默认为'{default_filename}'): ").strip()
            args.output = filename if filename else default_filename
    
    return args

def main():
    parser = argparse.ArgumentParser(description='比较本地文件夹与GitHub仓库的文件差异')
    parser.add_argument('local_path', nargs='?', help='本地文件夹路径')
    parser.add_argument('github_url', nargs='?', help='GitHub仓库URL (例如: https://github.com/username/repo)')
    parser.add_argument('--branch', help='GitHub仓库分支，默认为main', default=None)
    parser.add_argument('--token', help='GitHub访问令牌，用于访问私有仓库或提高API速率限制', default=None)
    parser.add_argument('--disable-ssl-verify', action='store_true', 
                       help='禁用SSL证书验证（不推荐，仅在证书验证失败时使用）')
    parser.add_argument('--case-insensitive', action='store_false', dest='case_sensitive',
                       help='忽略大小写进行比较')
    parser.add_argument('--show-common', action='store_true',
                       help='显示共同存在的文件')
    parser.add_argument('--no-ignore-hidden', action='store_false', dest='ignore_hidden',
                       help='不忽略隐藏文件')
    parser.add_argument('--ignore', action='append', help='添加要忽略的文件模式（正则表达式）')
    parser.add_argument('--output', nargs='?', const=True, help='将结果保存到指定文件，默认生成带时间戳的文件名')
    
    args = parser.parse_args()
    
    # 如果参数不足，交互式获取
    args = get_missing_args(args)
    
    # 构建忽略模式列表
    ignore_patterns = args.ignore or []
    # 如果需要忽略隐藏文件，添加相应模式
    if args.ignore_hidden:
        # 匹配以.开头的文件或目录（隐藏文件）
        ignore_patterns.append(r'(/|^)\.')
        # 匹配Windows系统文件
        ignore_patterns.append(r'/Thumbs\.db$')
        ignore_patterns.append(r'/desktop\.ini$')
    
    # 获取本地文件列表
    print(f"\n正在扫描本地文件夹: {args.local_path}")
    print(f"忽略模式: {', '.join(ignore_patterns) or '无'}")
    local_files = get_local_files(args.local_path, ignore_patterns)
    if not local_files:
        return
    
    # 解析GitHub仓库信息
    username, repo = get_github_repo_info(args.github_url)
    if not username or not repo:
        print(f"错误：无法解析GitHub URL '{args.github_url}'")
        return
    
    # 获取GitHub文件列表
    print(f"正在获取GitHub仓库文件: {username}/{repo} (分支: {args.branch})")
    github_files = get_github_files(
        username, repo, args.branch, args.token, args.disable_ssl_verify
    )
    if not github_files:
        return
    
    # 比较文件并打印结果
    print(f"正在比较文件 (大小写{'敏感' if args.case_sensitive else '不敏感'})...")
    results = compare_files(local_files, github_files, args.case_sensitive)
    print_results(results, args.show_common)
    
    # 保存结果到文件（如果需要）
    if args.output and args.output is not False:
        save_results_to_file(results, args.output, args.local_path, 
                            args.github_url, args.branch, args.case_sensitive)

if __name__ == "__main__":
    main()
    
