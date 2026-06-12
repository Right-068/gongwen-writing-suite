# gongwen-writing-suite

面向中国大陆党政机关语境的综合公文写作 Codex Skill，用于起草、改写、压缩、扩写、审核和交付公文及政务材料。

## 主要能力

- 覆盖通知、通报、报告、请示、批复、函、纪要、决定、意见等法定公文。
- 支持工作方案、总结、简报、汇报材料、讲话稿、调研报告、情况专报、信访回复等事务材料。
- 提供文种选择、事实核验、去 AI 味、格式检查、流转归档建议。
- 提供本地启发式检查脚本，发现未清占位符、Markdown 痕迹、可疑空话等问题。

## 安装

将仓库中的 `gongwen-writing-suite` 目录复制到 Codex skills 目录：

```powershell
Copy-Item -Recurse .\gongwen-writing-suite "$env:USERPROFILE\.codex\skills\gongwen-writing-suite"
```

也可以下载 Release 中的压缩包，解压后将 `gongwen-writing-suite` 目录放入 `~/.codex/skills/`。

## 使用示例

```text
使用 $gongwen-writing-suite，根据以下会议材料起草一份会议纪要。
```

```text
使用 $gongwen-writing-suite，审核这份请示的文种、事实、权限和格式风险。
```

## 本地检查

```powershell
python .\gongwen-writing-suite\scripts\gongwen_lint.py <draft.txt> --doc-type report
```

检查脚本仅提供启发式提示，不能替代人工审核、法制合规审查或单位现行制度与模板。

## 目录

```text
gongwen-writing-suite/
├── SKILL.md
├── agents/openai.yaml
├── references/
└── scripts/gongwen_lint.py
```

## 安全提示

不得将内部、涉密、个人信息、执法、人事、采购或纪律材料上传到未经批准的外部服务。正式发文前，应由业务、法制合规及相关责任部门按单位最新制度复核。
