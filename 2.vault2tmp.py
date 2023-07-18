import os
import re
import shutil
import datetime
import textwrap


# 印象笔记导出的HTML文件路径
HTML_DIR = os.environ['HTML_DIR']

# HTML文件转换成为的md文件，存放到Obsidian仓库路径
OBSIDIAN_VAULT_DIR = os.environ['OBSIDIAN_VAULT_DIR']

# 将OBSIDIAN仓库中，需要上传到博客的笔记导出的路径
BLOG_TMP_DIR = os.environ['BLOG_TMP_DIR']

# 博客工程路径
BLOG_PROJ_DIR = os.environ['BLOG_PROJ_DIR']

# 博客工程中存放需要推送的md文章的路径
BLOG_PROJ_SOURCE_POST_DIR = os.environ['BLOG_PROJ_SOURCE_POST_DIR']

# 日志路径
LOG_DIR = os.environ['LOG_DIR']

AssetsDir = os.path.join(OBSIDIAN_VAULT_DIR, 'assets')

exit()

VaultFolder = './NotesToPostSourceTest'  # 笔记库目录
TmpDir = './NotesToPostTmp'  # 中间目录
blacklist = ['Private', 'DoNotPost']  # 黑名单
whitelist = ['Public']  # 白名单

# 判断文件名是否在黑白名单中
def check_filename(filename):
    for item in blacklist:
        if item in filename:
            return False
    for item in whitelist:
        if item in filename:
            return True
    return True

# 生成配置信息
def generate_config(filename, creation_time, categories_name):
    config_info = f"""---
title: {filename}
date: {creation_time}
categories:
- {categories_name}
tags:
- {categories_name}
catalog: true
---
"""
    return config_info


def is_toc_line(line, titles):
    line = line.strip()
    if not line.startswith('* '):
        return False
    stripped_line = line[2:].strip()
    return stripped_line in titles

def get_titles(content):
    titles = re.findall(r'^#+ (.*?)$', content, flags=re.MULTILINE)
    return titles

def remove_toc(content, titles):
    content_lines = content.split('\n')
    lines_to_remove = []
    current_toc_lines = []
    for line in content_lines:
        if is_toc_line(line, titles):
            current_toc_lines.append(line)
        else:
            if len(current_toc_lines) >= 3:
                lines_to_remove.extend(current_toc_lines)
            current_toc_lines = []
    if len(current_toc_lines) >= 3:
        lines_to_remove.extend(current_toc_lines)

    for line in lines_to_remove:
        content = content.replace(line+'\n', '', 1)
    return content
   
# def reformat_code_blocks(content):
    # lines = content.split('\n')
    # new_lines = []
    # in_code_block = False

    # for line in lines:
        # if line.strip() == '```csharp':
            # in_code_block = True
            # new_lines.append('\n' + line)
        # elif line.strip() == '```':
            # in_code_block = False
            # new_lines.append(line + '\n')
        # elif in_code_block:
            # # 添加换行符
            # line = line.replace(';', ';\n').replace('{', '{\n').replace('}', '}\n')
            # new_lines.append(textwrap.indent(line, '    '))
        # else:
            # new_lines.append(line)

    # return '\n'.join(new_lines)
    
# 处理笔记
def process_note(source_note_path, target_note_path, note_name, folder_name):
    with open(source_note_path, 'r', encoding='utf-8') as source_file:
        content = source_file.read()
        
        # 删除笔记开头的创建时间，并将创建时间保存为变量
        creation_time_pattern = r"\*\*创建时间：\*\*\|\s*_\s*([0-9\-/: ]+)\s*_\s*\n---\|---"
        creation_time = re.search(creation_time_pattern, content)
        if creation_time:
            content = re.sub(creation_time_pattern, '', content)
            creation_time = creation_time.group(1).replace('/', '-').replace(':', '-')
        else:
            creation_time = datetime.datetime.now().strftime('%Y-%m-%d %H-%M-%S')
                
        # Remove the TOC part and validate it
        titles = re.findall(r'^#+ (.*?)$', content, flags=re.MULTILINE)
        content = remove_toc(content, titles)

        
        # 删除笔记中的 # 笔记名称
        content = re.sub(r'# ' + re.escape(note_name), '', content)  
        
        # Get the categories name by removing the 'n-n' part from the folder name
        categories_name = re.sub(r'\d+-\d+ ', '', folder_name)
        # 生成配置信息并插入到笔记的开头
        config_info = generate_config(note_name, creation_time, categories_name)
        content = config_info + content
        
        # 确保目标路径的目录存在
        os.makedirs(os.path.dirname(target_note_path), exist_ok=True)

        # Modify image references
        content = re.sub(r'\!\[(.*?)\]\(assets/' + re.escape(note_name) + r'/(.*?)\)', 
                 r'![\1](' + note_name + r'/\2)', content)

        # Reduce consecutive empty lines to a single one
        content = re.sub(r'\n\s*\n\s*\n+', '\n\n', content)
        
       # 对代码块进行重新排版
        content = reformat_code_blocks(content)
        
        # 写入目标文件
        with open(target_note_path, 'w', encoding='utf-8') as target_file:
            target_file.write(content)

# 遍历目录
def traverse_dir(base_dir):
    for dirpath, dirnames, filenames in os.walk(base_dir):
        for filename in filenames:
            if filename.endswith('.md') and check_filename(filename):
                # 处理图片
                source_image_dir = os.path.join(VaultFolder, 'assets', os.path.splitext(filename)[0])
                target_dir = dirpath.replace(VaultFolder, TmpDir)
                target_image_dir = os.path.join(target_dir, os.path.splitext(filename)[0])
                if os.path.isdir(source_image_dir):
                    if not os.path.exists(target_image_dir):
                        os.makedirs(target_image_dir)
                    for image_name in os.listdir(source_image_dir):
                        shutil.copy(os.path.join(source_image_dir, image_name), target_image_dir)

                # 处理笔记
                source_note_path = os.path.join(dirpath, filename)
                target_note_path = os.path.join(target_dir, filename)
                note_name = os.path.splitext(filename)[0]
                folder_name = os.path.basename(dirpath)
                process_note(source_note_path, target_note_path, note_name, folder_name)

# 入口函数
def main():
    traverse_dir(VaultFolder)

main()
