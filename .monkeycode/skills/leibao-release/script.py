#!/usr/bin/env python3
import sys
import json
import re
from typing import Optional, Dict, List
from urllib.parse import quote

try:
    import requests
except ImportError:
    print("错误: 缺少 requests 库，请运行: pip install requests")
    sys.exit(1)


PRODUCT_ID = "47138d62-d59e-40b2-84e5-14de1fd5a971"
TITLE = quote("雷池 20 系列")

BASE_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
}


def get_version_list(cookie: str) -> Dict:
    """
    获取版本列表
    
    Args:
        cookie: 认证 Cookie
    
    Returns:
        包含版本列表的字典
    """
    url = f"https://release.chaitin.net/product/version/{PRODUCT_ID}/list?title={TITLE}"
    headers = {**BASE_HEADERS, "Cookie": cookie}
    
    try:
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        html_content = response.text
        
        # 解析版本列表
        # 需要根据实际页面结构调整正则表达式
        versions = []
        
        # 示例：查找版本项（需要根据实际页面结构调整）
        # 假设页面结构为 <a href="/product/version/PRODUCT_ID/VERSION_ID?...">
        version_id_pattern = rf'/product/version/{PRODUCT_ID}/([a-f0-9-]+)\?'
        version_name_pattern = r'<span[^>]*class="[^"]*version-name[^"]*"[^>]*>([^<]+)</span>'
        
        # 查找所有版本 ID
        version_ids = re.findall(version_id_pattern, html_content)
        
        # 查找所有版本名称
        version_names = re.findall(version_name_pattern, html_content)
        
        # 组合版本信息
        for i, vid in enumerate(version_ids):
            version_info = {
                "id": vid,
                "name": version_names[i] if i < len(version_names) else f"Version {i+1}",
                "title": "",
                "date": ""
            }
            versions.append(version_info)
        
        return {
            "versions": versions,
            "total": len(versions)
        }
        
    except requests.exceptions.RequestException as e:
        return {
            "error": f"获取版本列表失败: {str(e)}"
        }


def get_version_details(cookie: str, version_id: str) -> Dict:
    """
    获取版本详情（包含补丁列表）
    
    Args:
        cookie: 认证 Cookie
        version_id: 版本 ID
    
    Returns:
        包含版本和补丁列表的字典
    """
    url = f"https://release.chaitin.net/product/version/{PRODUCT_ID}/{version_id}?title={TITLE}"
    headers = {**BASE_HEADERS, "Cookie": cookie}
    
    try:
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        html_content = response.text
        
        # 提取版本名称
        version_name_pattern = r'<h1[^>]*>([^<]+)</h1>'
        version_name_match = re.search(version_name_pattern, html_content)
        version_name = version_name_match.group(1) if version_name_match else "未知版本"
        
        # 解析补丁列表（四列信息）
        patches = []
        
        # 查找补丁表格行
        # 假设每行包含：补丁名称、描述、日期、大小
        patch_row_pattern = r'<tr[^>]*class="[^"]*patch-row[^"]*"[^>]*>.*?</tr>'
        patch_rows = re.findall(patch_row_pattern, html_content, re.DOTALL | re.IGNORECASE)
        
        for row in patch_rows:
            # 提取补丁 ID（从链接中）
            patch_id_match = re.search(rf'/product/patch/{PRODUCT_ID}/([a-f0-9-]+)', row)
            patch_id = patch_id_match.group(1) if patch_id_match else ""
            
            # 提取补丁名称（第一列）
            name_match = re.search(r'<td[^>]*class="[^"]*name[^"]*"[^>]*>([^<]+)</td>', row, re.IGNORECASE)
            patch_name = name_match.group(1).strip() if name_match else ""
            
            # 提取描述（第二列）
            desc_match = re.search(r'<td[^>]*class="[^"]*description[^"]*"[^>]*>([^<]+)</td>', row, re.IGNORECASE)
            description = desc_match.group(1).strip() if desc_match else ""
            
            # 提取日期（第三列）
            date_match = re.search(r'<td[^>]*class="[^"]*date[^"]*"[^>]*>([^<]+)</td>', row, re.IGNORECASE)
            date = date_match.group(1).strip() if date_match else ""
            
            # 提取大小（第四列）
            size_match = re.search(r'<td[^>]*class="[^"]*size[^"]*"[^>]*>([^<]+)</td>', row, re.IGNORECASE)
            size = size_match.group(1).strip() if size_match else ""
            
            if patch_id:
                patches.append({
                    "id": patch_id,
                    "name": patch_name,
                    "description": description,
                    "date": date,
                    "size": size
                })
        
        return {
            "version": version_name,
            "version_id": version_id,
            "patches": patches,
            "total": len(patches)
        }
        
    except requests.exceptions.RequestException as e:
        return {
            "error": f"获取版本详情失败: {str(e)}"
        }


def get_patch_download_links(cookie: str, patch_id: str) -> Dict:
    """
    获取补丁下载链接
    
    Args:
        cookie: 认证 Cookie
        patch_id: 补丁 ID
    
    Returns:
        包含下载链接的字典
    """
    url = f"https://release.chaitin.net/product/patch/{PRODUCT_ID}/{patch_id}?type=preview&title={TITLE}"
    headers = {**BASE_HEADERS, "Cookie": cookie}
    
    try:
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        html_content = response.text
        
        # 提取补丁名称
        patch_name_pattern = r'<h1[^>]*>([^<]+)</h1>'
        patch_name_match = re.search(patch_name_pattern, html_content)
        patch_name = patch_name_match.group(1).strip() if patch_name_match else "未知补丁"
        
        # 查找所有下载链接
        download_links = []
        
        # 查找下载按钮/链接
        # 假设下载链接在 <a href="..."> 中，且包含 .upd 或其他文件扩展名
        link_pattern = r'<a[^>]*href="([^"]+)"[^>]*>([^<]*(?:\.upd|\.tar\.gz|\.zip)[^<]*)</a>'
        link_matches = re.findall(link_pattern, html_content, re.IGNORECASE)
        
        for url, filename in link_matches:
            # 清理文件名
            filename = filename.strip()
            
            # 提取文件大小（可能在链接旁边的文本中）
            size_match = re.search(rf'{re.escape(filename)}[^>]*\(([^)]+)\)', html_content)
            size = size_match.group(1) if size_match else ""
            
            download_links.append({
                "url": url,
                "filename": filename,
                "size": size
            })
        
        return {
            "patch_name": patch_name,
            "patch_id": patch_id,
            "download_links": download_links,
            "total": len(download_links)
        }
        
    except requests.exceptions.RequestException as e:
        return {
            "error": f"获取补丁下载链接失败: {str(e)}"
        }


def get_all_patch_links(cookie: str, version_id: str) -> Dict:
    """
    一键获取某个版本的所有补丁下载链接
    
    Args:
        cookie: 认证 Cookie
        version_id: 版本 ID
    
    Returns:
        包含所有补丁下载链接的字典
    """
    # 先获取版本详情
    version_result = get_version_details(cookie, version_id)
    
    if "error" in version_result:
        return version_result
    
    patches_info = []
    
    # 遍历所有补丁，获取下载链接
    for patch in version_result["patches"]:
        patch_id = patch["id"]
        patch_links_result = get_patch_download_links(cookie, patch_id)
        
        if "error" not in patch_links_result and patch_links_result["download_links"]:
            for link in patch_links_result["download_links"]:
                patches_info.append({
                    "patch_name": patch["name"],
                    "patch_id": patch_id,
                    "description": patch["description"],
                    "date": patch["date"],
                    "download_url": link["url"],
                    "filename": link["filename"],
                    "size": link["size"]
                })
    
    return {
        "version": version_result["version"],
        "version_id": version_id,
        "patches": patches_info,
        "total": len(patches_info)
    }


def main():
    if len(sys.argv) < 3:
        print("使用方法:")
        print("  获取版本列表: python script.py list <cookie>")
        print("  获取版本详情: python script.py version <cookie> <version_id>")
        print("  获取补丁链接: python script.py patch <cookie> <patch_id>")
        print("  获取所有链接: python script.py all <cookie> <version_id>")
        print()
        print("示例:")
        print('  python script.py list "SESSION_ID=xxx"')
        print('  python script.py version "SESSION_ID=xxx" "70a4acb8-ac95-4fe5-8f17-a6695546dadb"')
        print('  python script.py patch "SESSION_ID=xxx" "c057321e-019a-42ad-9b8f-e66e660eeb31"')
        print('  python script.py all "SESSION_ID=xxx" "70a4acb8-ac95-4fe5-8f17-a6695546dadb"')
        sys.exit(1)
    
    command = sys.argv[1].lower()
    cookie = sys.argv[2]
    
    result = {}
    
    if command == "list":
        if len(sys.argv) != 3:
            print("错误: list 命令只需要 cookie 参数")
            sys.exit(1)
        result = get_version_list(cookie)
        
    elif command == "version":
        if len(sys.argv) != 4:
            print("错误: version 命令需要 cookie 和 version_id 参数")
            sys.exit(1)
        version_id = sys.argv[3]
        result = get_version_details(cookie, version_id)
        
    elif command == "patch":
        if len(sys.argv) != 4:
            print("错误: patch 命令需要 cookie 和 patch_id 参数")
            sys.exit(1)
        patch_id = sys.argv[3]
        result = get_patch_download_links(cookie, patch_id)
        
    elif command == "all":
        if len(sys.argv) != 4:
            print("错误: all 命令需要 cookie 和 version_id 参数")
            sys.exit(1)
        version_id = sys.argv[3]
        result = get_all_patch_links(cookie, version_id)
        
    else:
        print(f"错误: 未知命令 '{command}'")
        print("可用命令: list, version, patch, all")
        sys.exit(1)
    
    # 输出 JSON 格式结果
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
