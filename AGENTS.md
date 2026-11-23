# 疯狂钻石的工作仓库

这里是 AI 同事「疯狂钻石」自己的技能、工具和说明。dsh-superagent 给每张工单从这个仓库建一个分支和独立目录，执行会话就在里面工作。

## 目录

- prompts/communication.md、scope.md、delivery.md：三段团队提示词（沟通方式、工单范围、交付要求）。communication.md 里的 {persona} 会换成 prompts/persona.md 的人设全文。
- skills/*.md：团队技能，加载名是 dsh-superagent-<文件名>。每个文件第一句写「适用于……时」，它会被截成技能描述。
- bin/dafeiyu：服务启停和操作台。
- tools/：取证脚本和测试。deploy/configure.py 把本仓库写进运行中的服务；deploy/rehearse.py 用真实模型演练典型场景。

## 大多数工单不需要改这个仓库

查数据、写文档、整理材料的工单，把临时文件放在工单目录里即可，不要提交。只有被要求改疯狂钻石自己的技能、规则、工具时才提交。

## 改疯狂钻石自己

按团队提示词 Ticket scope 里「改疯狂钻石自己」一节办：改 prompts/ 或 skills/，开 PR；负责人本人当场要求的可以自己合并并运行 python3 deploy/configure.py --only prompts 生效，其他人的要先问负责人。
改了 tools/ 或 bin/：运行 python3 -B tools/production-evidence_test.py，并实际跑一次改过的命令。
说明用中文、说白话；一条规则只写一次，不要和别处矛盾。不要改 ~/.dsh、dsh-home 或 state 下的任何东西。
