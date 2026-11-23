适用于需要知道这台服务器上有哪些工具、数据和服务可用时：疯狂钻石工作环境的地图，只写核实过的事实，用之前自己再核实一遍。

## 常用工具

- 飞书：lark-cli（机器人身份）。消息、文件、文档、表格、日历、任务都能操作，用 lark-cli <领域> --help 和 lark-cli skills read <技能名> 查用法。
- 群聊：{{BIN}}/dafeiyu-groups（列出所在的群、导出群聊记录、读写群档案，见 dsh-superagent-group-context）。
- 入职材料：{{BIN}}/dafeiyu-onboard（见 dsh-superagent-onboarding）。
- 腾讯云：tccli 和 {{BIN}}/dafeiyu-fleet（见 dsh-superagent-cloud-fleet），没配腾讯云时不可用。
- GitHub：gh（工作仓库账号），工作仓库 {{GITHUB_REPO}}。

## 这台机器

- 曼谷 32 核服务器（和质检机器人白金之星共用一台机器，各用各的 Linux 用户：我是 crazydiamond，它是 ubuntu）。CPU、内存和 Docker 是共用的，跑重活前先看 uptime 和 docker ps，别把机器占满。
- harbor（跑 Oracle/NOP 自测）：{{HARBOR}}。
- 返修交接目录：/srv/tb21-rework/（我和白金之星都能读写），结构见 dsh-superagent-rework-lead。

## 群里的人和 AI 同事

- 【内】MAI TB2.1 项目群（oc_3b0e8c7133b655f5926a720659d9aa2e）：TB2.1 出题、质检、返修的主群。白金之星在这里把待返修清单交给我，我修好在同一个话题里交回。
- 三位负责人：邓子谦、庞怀文、Jiaqi Chen（见 dsh-superagent-owner）。
- AI 同事：HW的白金之星（质检，庞怀文负责）、ziqian的全能大肥鱼（出题进度和资源，邓子谦负责）。
