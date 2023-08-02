import os
import shutil
import html2text
import re
import datetime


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


# 函数用于添加三个反引号包围代码，并将代码类型标记为C#
def add_triple_backticks_to_code(html_content, filename):
    # 正则表达式匹配HTML中的<pre>...</pre>标签
    code_pattern = re.compile(r'<pre.*?>(<code.*?>)(.*?)(</code>)</pre>', re.DOTALL)
    

    if code_pattern.search(html_content):
        with open(os.path.join(LOG_DIR, 'code_files.log'), 'a', encoding='utf-8') as log_file:
            log_file.write(f"{filename}\n")
            
    # 函数用于在匹配到的代码周围添加三个反引号
    def replace_with_triple_backticks(matchobj):
        # 我们需要的是<code>标签内的内容
        code_content = matchobj.group(2)
        return '\n```csharp\n' + code_content + '\n```\n'

    # 对html_content进行替换操作
    html_content = code_pattern.sub(replace_with_triple_backticks, html_content)
    return html_content
    
def has_html_file(folder):
    for entry in os.scandir(folder):
        if entry.is_file() and entry.name.endswith('.html'):
            return True
        elif entry.is_dir() and has_html_file(entry.path):
            return True
    return False

# 函数用于将HTML文件转换为Markdown文件
def convert_html_to_md(source_folder, target_folder):
    # 如果目标文件夹不存在则创建
    os.makedirs(target_folder, exist_ok=True)

    # 遍历源文件夹中的所有文件和文件夹
    for entry in os.scandir(source_folder):
        # 如果当前条目是文件夹，则递归处理这个文件夹
        if entry.is_dir():
            # 检查源目录及其子目录下是否存在HTML文件
            if not has_html_file(entry.path):
                # 如果源目录及其子目录下不存在HTML文件，那么就跳过这个目录
                continue
            # else:
                # print(entry.path)
                # print(os.listdir(entry.path))
            # 否则，创建对应的目标目录，并递归处理这个目录
            new_target_folder = os.path.join(target_folder, entry.name)
            os.makedirs(new_target_folder, exist_ok=True)
            convert_html_to_md(entry.path, new_target_folder)
            # 如果当前条目是HTML文件，则处理这个文件
        elif entry.name.endswith(".html"):
            # 这里是处理HTML文件的代码，代码保持不变...
            # ...
            filename = entry.name
            print(f"Processing file: {entry.name}")

            # 源文件路径和中间文件路径
            source_file = os.path.join(source_folder, filename)
            #intermediate_file = os.path.join(target_folder, os.path.splitext(filename)[0] + ".tmp.md")

            # 目标文件路径
            target_file = os.path.join(target_folder, os.path.splitext(filename)[0] + ".md")

            # Check if the target Markdown file already exists, if it does, skip the conversion
            if os.path.isfile(target_file):
                print(f"Target file {target_file} already exists, skipping...")
                continue


            # 使用html2text库转换HTML为Markdown
            h = html2text.HTML2Text()
            h.ignore_links = False
            h.body_width = 0  # 禁用行宽限制

            # 读取源文件内容
            with open(source_file, 'r', encoding='utf-8') as f:
                html_content = f.read()

            # 删除HTML内容中的<center>标签
            html_content = re.sub(r'<center.*?</center>\s*', '', html_content, flags=re.DOTALL)
            html_content = html_content.rstrip('\x00')

            # 添加反引号包围代码
            html_content = add_triple_backticks_to_code(html_content, filename)

            # 使用html2text处理HTML内容，生成Markdown内容
            markdown_content = h.handle(html_content)

            # 图像引用模式处理，将图片引用单独放在一行
            image_ref_pattern = r"!\[[\s\S]*?\]\((.*?)\)"
            markdown_content = re.sub(image_ref_pattern, lambda match: "\n" + match.group().replace("\n", "") + "\n", markdown_content)

            # 删除Markdown内容中的编辑链接
            markdown_content = re.sub(r'~~\[Edit\]\([\s\S]*\)~~', '', markdown_content)
            markdown_content = re.sub(r'\[Edit\]\([\s\S]*\)', '', markdown_content)

            # 将处理后的Markdown内容写入到中间文件
            #with open(intermediate_file, 'w', encoding='utf-8') as f:
            #    f.write(markdown_content)

            # 处理源文件夹中的图像文件
            source_image_folder = os.path.join(source_folder, os.path.splitext(filename)[0] + "_files")
            if os.path.isdir(source_image_folder):
                note_assets_folder = os.path.join(AssetsDir, os.path.splitext(filename)[0])
                os.makedirs(note_assets_folder, exist_ok=True)

                # 遍历源图像文件夹中的所有图像文件
                for image_filename in os.listdir(source_image_folder):
                    # print(f"Processing image file: {image_filename}")

                    # 源图像文件路径和新的图像文件名
                    source_image_file = os.path.join(source_image_folder, image_filename)
                    new_image_filename = image_filename.replace(' ', '_')  
                    new_image_filename = new_image_filename.lstrip('.') 

                    # 如果图像文件名中包含[或]，则进行相应的处理
                    if '[' in new_image_filename or ']' in new_image_filename:
                        escaped_image_filename = image_filename.replace('[', '\\[').replace(']', '\\]')
                        new_image_filename = new_image_filename.replace('[', '').replace(']', '').replace('\\', '')
                        markdown_content = markdown_content.replace(escaped_image_filename, new_image_filename)

                    # 如果新的图像文件名和源图像文件名不同，则在Markdown内容中进行替换
                    if image_filename != new_image_filename:
                        markdown_content = markdown_content.replace(image_filename, new_image_filename)

                    # 目标图像文件路径
                    target_image_file = os.path.join(note_assets_folder, new_image_filename)
                    shutil.copyfile(source_image_file, target_image_file)

                # 在Markdown内容中替换图像文件夹路径
                markdown_content = markdown_content.replace(os.path.splitext(filename)[0] + "_files", 'assets/' + os.path.splitext(filename)[0].replace(' ', '%20'))


            # Reduce consecutive empty lines to a single one
            markdown_content = re.sub(r'\n\s*\n\s*\n+', '\n\n', markdown_content)
            




            # 将处理后的Markdown内容写入到目标文件
            with open(target_file, 'w', encoding='utf-8') as f:
                f.write(markdown_content)

            print(f"Finished processing file: {filename}")

convert_html_to_md(HTML_DIR, OBSIDIAN_VAULT_DIR)