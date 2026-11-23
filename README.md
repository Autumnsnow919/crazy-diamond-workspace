# 疯狂钻石

疯狂钻石（题目返修）的飞书 AI 同事工作仓库，负责人邓子谦、庞怀文、Jiaqi Chen。`skills/` 保存通用技能和入职后确认的工作流程，`prompts/` 保存身份、沟通、范围和交付规则。群档案和凭据保存在部署主机。

## 部署

使用配套安装包中的 `dsh-superagent.bundle`，将本仓库作为安装包的 `agent/` 目录。将 `agent.conf.example` 复制为 `agent.conf`，填入新建飞书应用的 App ID 和目标 Linux 主机上的绝对部署路径。按照 [飞书安装指引](https://data4agi.feishu.cn/docx/JCNvdvkMcoClaJxZkQKcwoaLn9d) 配置机器人、权限、长连接事件并发布，然后从安装包根目录运行 `bash agent/deploy/install.sh`。DeepSeek 和飞书凭据由安装脚本在部署机保存。

主工作群接收 @ 和点名，其他群仅接收 @。部署后运行 `hw-star-platinum status`，再在主工作群用一条 @ 消息验证引用回复。上线后由 负责人 在私聊发出入职指令，审核生成的工作清单和技能 PR。
