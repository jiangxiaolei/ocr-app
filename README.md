# 踏勘表 OCR 识别系统

上传"补充耕地质量鉴定实地踏勘表"图片 → Qwen Vision 自动识别 → 预览编辑 → 导出 Excel

---

## 🪟 Windows 安装教程

### 第一步：安装 Python

1. 打开 https://www.python.org/downloads/
2. 点击黄色按钮下载最新版
3. 运行安装程序，**务必勾选 ✅ "Add Python to PATH"**，然后点 Install
4. 安装完后，按 `Win+R`，输入 `cmd` 回车，输入以下命令验证：
   ```
   python --version
   ```
   看到版本号就说明安装成功

### 第二步：获取 API Key

1. 打开 https://dashscope.aliyun.com/ 注册登录
2. 在控制台找到 API Key，创建一个
3. 记录好你的 Key（格式类似 `sk-xxxxxx`）

### 第三步：准备项目

将整个项目文件夹解压到任意目录（比如 `D:\ocr`）

### 第四步：配置 API Key

1. 在项目文件夹里找到 `.env.example`，复制一份改名为 `.env`
2. 用记事本打开 `.env`，把 `sk-your-api-key-here` 替换成你真实的 API Key，保存

```
DASHSCOPE_API_KEY=sk-你的真实key
DASHSCOPE_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
DASHSCOPE_MODEL=qwen3-vl-plus
```

### 第五步：运行

在项目文件夹的地址栏输入 `cmd` 回车，打开命令行窗口，依次执行：

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
python app.py
```

看到 `✅ 已加载 API Key` 就说明启动成功！

浏览器打开 **http://localhost:8080** 即可使用。

---

## 📋 使用说明

1. **上传图片**：拖拽或点击上传区域，支持批量上传 JPG/PNG 图片
2. **识别**：上传后点击"开始识别"，等待 Qwen Vision 分析（每张约 5~15 秒）
3. **编辑**：识别结果在表格中展示，点击任意单元格可直接修改
4. **导出**：点击"导出 Excel"，下载包含所有识别结果的 Excel 文件

---

## 🐳 Docker 部署（Linux 服务器）

```bash
docker build -t ocr-app .
docker run -d --name ocr --env-file .env -p 80:8080 --restart always ocr-app
```
