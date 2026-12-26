# 输出与页码

脚本先写入新的临时目录，检查本次产物后再发布到 `输出目录/文件名去掉扩展名/`。按打印路径打开文件，保留相邻的图片目录。格式选项指定必需产物，工具额外生成的配套文件会一并保留。

- **4.x 工具包**通常包含 `markdown.md`、`middle_json.json`、`structured_content.json` 和图片。下游提取优先读 `structured_content.json` 的 `pages[].blocks`。中间结果包含版面信息。不要用命令回执代替正文。
- **旧版**经常再嵌套一层目录。用 `*_content_list.json` 读取内容，用 `*_middle.json` 的 `pdf_info` 核对页码。不能用内容块数计算页数，空白页可能没有内容块。
- **文档库导出**只有 Markdown 时不能从正文推断页数。报告已请求全部页面，并明确还要人工核对。

命令行页码从 1 开始，JSON 的 `page_idx` 从 0 开始。例如 11 页文档应有连续的 0 至 10，不能只检查总数。图片路径按真实引用解析，别拼接固定文件名。

[官方输出约定](https://github.com/opendatalab/MinerU/blob/master/docs/en/reference/output_files.md)
