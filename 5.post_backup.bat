cd /d %BLOG_PROJ_DIR%


set HEXO_CMD=C:\Users\prin\AppData\Roaming\npm\hexo

echo ================================hexo clean 

call %HEXO_CMD% clean 

echo ================================hexo generate

call %HEXO_CMD%  g -d

git add .

echo ================================hexo backup

call %HEXO_CMD% backup

