

@echo off
setlocal

REM Initialize environment variables
set HTML_DIR=H:\00_MyNotes\Yinxiang-test\YinxiangHTMLDir
set OBSIDIAN_VAULT_DIR=H:\00_MyNotes\Yinxiang-test\ObsidianOutputDir
set BLOG_TMP_DIR=H:\00_MyNotes\Yinxiang-test\NotesToPostTmp
set BLOG_PROJ_DIR=H:\00_MySelf\01_MyBlog\blog_project_test
set BLOG_PROJ_SOURCE_POST_DIR=H:\00_MySelf\01_MyBlog\blog_project_test\source\_posts
set LOG_DIR=H:\00_MyNotes\Yinxiang-test\LogDir


REM Run different tasks based on the input argument
if "%~1"=="1" (
    echo Running step 1: HTML to Markdown conversion...
    REM Add the command to run your html2md.py script here
    python 1.html2md.py
) else if "%~1"=="2" (
    echo Running step 2: Processing Obsidian Vault...
    REM Add the command to run your vault2tmp.py script here
    python 2.vault2tmp.py
) else if "%~1"=="3" (
    echo Running step 3: Updating blog posts...
    REM Add the command to run your tmp2blog.py script here
    python 3.tmp2blog.py
) else if "%~1"=="4" (
    echo Running step 4: Showing the blog locally...
    REM Add the command to run your show.bat script here
    call 4.show.bat
) else if "%~1"=="5" (
    echo Running step 5: Posting and backing up the blog...
    REM Add the command to run your post_backup.bat script here
    call 5.post_backup.bat
) else (
    echo Invalid argument. Please provide a number from 1 to 5.
)

endlocal