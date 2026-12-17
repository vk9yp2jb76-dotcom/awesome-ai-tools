# Awesome AI Tools | AI 工具收藏

更新：2026-12-17。仅收录公开项目链接与用途，不包含客户数据或 API 密钥。S 为优先研究，A 为备选；不是热度排名，也不表示已安装。

## 1. Token 与成本优化

| 优先级 | 项目 | 用途 | 运行环境 |
|---|---|---|---|
| S | [Context Mode](https://github.com/mksglu/context-mode) | 压缩工具输出、索引与按需检索 | Codex / 本地代理 |
| S | [RTK](https://github.com/rtk-ai/rtk) | 精简终端命令输出 | 本地 CLI / 编码代理 |
| S | [MarkItDown](https://github.com/microsoft/markitdown) | 将文档转换为 Markdown，便于筛选相关内容 | Python / MCP（视配置） |
| A | [LLMLingua](https://github.com/microsoft/LLMLingua) | 提示词和检索上下文压缩 | Python |
| A | [tiktoken](https://github.com/openai/tiktoken) | 测量兼容编码的 token 数量 | Python |
| A | [LiteLLM](https://github.com/BerriAI/litellm) | API 模型路由、成本追踪与预算 | API 网关 |
| A | [GPTCache](https://github.com/zilliztech/GPTCache) | 语义缓存，减少重复请求 | API 应用 |
| A | [Jina Reader](https://github.com/jina-ai/reader) | 网页正文转换为适合模型的文本 | API / 自部署 |

## 2. 客户与企业信息核验

| 优先级 | 项目 | 用途 | 运行环境 |
|---|---|---|---|
| S | [Firecrawl](https://github.com/firecrawl/firecrawl) | 企业官网、新闻、联系页面提取与结构化 | API / 自部署 |
| S | [Crawl4AI](https://github.com/unclecode/crawl4ai) | 批量网页爬取、清洁 Markdown | Python / 自部署 |
| A | [Crustdata Tools](https://github.com/crustdata/tools) | 企业研究、公开职业信息与商业信号分析 | 外部 API |
| A | [Open AI Sales Agent](https://github.com/SamurAIGPT/open-ai-sales-agent) | 企业资料补充与工作邮箱验证，按需启用只读能力 | API / 独立部署 |
| A | [Twenty](https://github.com/twentyhq/twenty) | 客户资料、业务联系记录管理 | CRM / 自部署 |
| 参考 | [Awesome GTM](https://github.com/loootai/awesome-gtm) | 企业研究、信息补充工具索引 | 目录 |

## 2.1 Apollo 替代：开源工作邮箱查找与验证

| 工具 | 功能 | 成本及限制 |
|---|---|---|
| [OpenEnrich](https://github.com/openenrich/openenrich) | 本地查找、验证工作邮箱、MCP | 本地引擎免费；外部数据服务另计 |
| [Open Hunter](https://github.com/Sebastianrodaaa/open-hunter) | 公开企业邮箱查找及验证 | 开源 CLI，无付费数据 API 要求 |
| [email-enrich](https://github.com/waterdoog/email-enrich) | 公开企业邮箱查找与证据记录 | 开源；推断地址需明确标注 |
| [Reacher](https://github.com/reacherhq/check-if-email-exists) | 已知邮箱可用性验证 | 开源自部署；不提供联系人数据库 |
| [OpenProspector](https://github.com/clawnify/OpenProspector) | 多供应商企业联系人信息补充 | 开源软件；第三方数据 API 可能收费 |

### 商业平台免费额度（2026-12-17 核查）

- [Hunter](https://help.hunter.io/en/articles/11060999-what-s-included-in-hunter-s-free-plan)：50 credits/月，主要用于邮箱。
- [Lusha](https://www.lusha.com/pricing/)：最多 40 credits/月，邮箱 1 credit、电话 5 credits；最多 8 次电话揭示（全用于电话时）。
- [Kaspr](https://www.kaspr.io/linkedin-chrome-extension)：免费计划含 5 电话积分、5 直接邮箱积分/月；具体 B2B 邮箱权益以账户计划为准。

不保证邮箱归属、送达率或号码覆盖。开源工具不等于拥有免费全球直拨号码数据库；核对许可、维护状态及当地合规要求，不保存客户信息到本公开仓库。

## 3. 全球情报、智能体与生产力

| 项目 | 用途 |
|---|---|
| [World Monitor](https://github.com/koala73/worldmonitor) | 全球情报监测 |
| [Hindsight](https://github.com/hindsightai/hindsight) | 外部记忆与知识检索 |
| [Hermes Agent](https://github.com/NousResearch/hermes-agent) | 自主智能体 |
| [Orca](https://github.com/stablyai/orca) | 多编码智能体协作 |
| [HyperFrames](https://github.com/heygen-com/hyperframes) | 视频制作 |
| [LangBot](https://github.com/langbot-app/LangBot) | 通信平台机器人 |
| [Khazix Skills](https://github.com/KKKKhazix/khazix-skills) | Agent Skills |
| [OpenAI Plugins](https://github.com/openai/plugins) | 官方 Codex 插件示例 |
| [OpenAI Skills](https://github.com/openai/skills) | 历史技能库（已弃用，参考 Plugins） |

## 使用原则

- 先去重、抽取相关段落、保留原始链接，再调用模型；对法律条款、数字、日期及联系人证据保留原文。
- 在 API 场景分别测量输入、输出、缓存命中及费用；不将厂商压缩率直接当作 ChatGPT 配额节省率。
- 企业核验以官网、官方注册信息及授权数据服务为主。仅处理合法公开或授权的商务联系信息，遵守 GDPR、LGPD、平台条款与数据最小化原则。
- 先核验企业身份、岗位与域名，再按需使用付费联系人查询。未经授权不发送邮件、不上传内部资料、不自动解锁收费联系人。
- 各项目的许可证、部署、API 费用及维护状态须在使用前复核；收藏不等同于安装。
