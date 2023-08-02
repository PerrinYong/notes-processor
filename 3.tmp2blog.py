import os
import shutil
import filecmp
import difflib
import datetime
import re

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


def diff_files(src, dst, log_dir):
    diff_file = os.path.join(log_dir, os.path.basename(src) + '.diff')
    with open(src, 'r') as f1, open(dst, 'r') as f2, open(diff_file, 'w') as f3:
        diff = difflib.unified_diff(
            f1.readlines(),
            f2.readlines(),
            fromfile=src,
            tofile=dst
        )
        f3.writelines(diff)


def rename_folder(dst_item):
    folder_name = os.path.basename(dst_item)
    match = re.match(r'^\d+-\d+(.*)', folder_name)
    if match:
        new_folder_name = match.group(1)
        parent_dir = os.path.dirname(dst_item)
        new_folder_path = os.path.join(parent_dir, new_folder_name)
        os.rename(dst_item, new_folder_path)
        return new_folder_path
    return dst_item

def copy_and_compare(src_dir, dst_dir, log_dir, log_file):
    if not os.path.exists(dst_dir):
        os.makedirs(dst_dir)

    for item in os.listdir(src_dir):
        src_item = os.path.join(src_dir, item)
        dst_item = os.path.join(dst_dir, item)

        if os.path.isdir(src_item):
            # 修改的部分: 重命名文件夹并获取新的路径
            dst_item = rename_folder(dst_item)
            copy_and_compare(src_item, dst_item, log_dir, log_file)
        else:
            is_new = not os.path.exists(dst_item)

            if not is_new and not filecmp.cmp(src_item, dst_item, shallow=False):
                if item.endswith('.md'):  # Only compare markdown files and generate difference file
                    print(f'Updated file: {dst_item}\n')
                    with open(log_file, 'a') as f:
                        f.write(f'Updated file: {dst_item}\n')
                    diff_files(src_item, dst_item, log_dir)
                
                shutil.copy2(src_item, dst_item)  # Overwrite the files

            else:  # For new files and identical files, just copy
                shutil.copy2(src_item, dst_item)
                if is_new:
                    print(f'New file: {dst_item}\n')
                    with open(log_file, 'a') as f:
                        f.write(f'New file: {dst_item}\n')

def main():
    # src_dir = './CopyTestSource'
    # dst_dir = './CopyTestDes'
    timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    LOG_DIR = os.environ['LOG_DIR']
    current_log_dir = log_path = os.path.join(LOG_DIR, f'logs_{timestamp}')
    log_file = os.path.join(current_log_dir, 'log.txt')

    os.makedirs(current_log_dir, exist_ok=True)

    copy_and_compare(BLOG_TMP_DIR, BLOG_PROJ_SOURCE_POST_DIR, current_log_dir, log_file)

    print(f'Logs have been written to {LOG_DIR}')


main()
