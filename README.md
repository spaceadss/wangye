# 网站记录工具

一个简洁的桌面链接启动器，存储常用网址，双击即可在浏览器打开。

## 使用方法

1. 安装 Python 3（[python.org](https://www.python.org/downloads/)）
2. 双击 `启动.bat` 或命令行运行 `python launcher.py`
3. 添加、编辑、删除链接，双击列表项即可打开网址

## 功能

- 添加 / 编辑 / 删除常用链接
- 双击打开网址
- 搜索筛选
- 复制网址到剪贴板
- 数据持久化存储

## 打包为 exe

```
pip install pyinstaller
pyinstaller --onefile --windowed --name "网站记录工具" launcher.py
```

exe 生成在 `dist/` 目录下，可直接发给没有 Python 的人使用。
