# 版本与命令

先看本机命令的 `--help`。下表是脚本用来选择入口的依据，实际参数以安装版本为准。

| 本机支持的命令 | 用法与限制 |
| --- | --- |
| `mineru-kit parse` 支持 ZIP | 首选一次性转换。用 `--format zip -o result.zip` 同时导出正文、页码和图片，支持 `--pages` 时指定 `all`。 |
| `mineru parse` 支持 `--pages` 和文件导出 | 文档库模式。仅用于明确要求 `--format markdown` 的任务，执行 `mineru parse paper.pdf --pages all -o paper.md`。可能留下本地缓存。 |
| 旧版 `mineru` 提供 `-p` 和 `-o` | 执行 `mineru -p paper.pdf -o results`，不设起止页。仅在帮助中有对应选项时传 `--lang` 和本地 `--backend`。 |

4.x 的质量档位与旧版后端没有一一对应关系。脚本保留本机默认值，不自动换后端。缺少所需功能时报告错误，不把只生成 Markdown 当成同时生成 JSON。

脚本将子进程的 `MINERU_MODEL_SOURCE` 设为 `local`，不提供 `--install`。这不能阻止已配置的远程推理、文档库服务或联网后处理。处理敏感文件前核对当前配置，无法确认时先停下。若 4.x 已有模型但提示缺失，可按本机帮助用 `mineru-kit models verify` 检查对应档位。

官方参考：[3.x 迁移到 4.x](https://github.com/opendatalab/MinerU/blob/master/docs/en/reference/migration_4.md) · [命令行](https://github.com/opendatalab/MinerU/blob/master/docs/en/usage/cli_tools.md) · [模型和远程服务](https://github.com/opendatalab/MinerU/blob/master/docs/en/usage/model_source.md)
