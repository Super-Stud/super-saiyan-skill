<p align="center">
  <img src="assets/super-saiyan-icon.jpg" width="140" height="140" alt="super-saiyan-skill logo" />
</p>

<h1 align="center">super-saiyan-skill</h1>

<p align="center"><strong>Fuse verifiable knowledge into Agent Skills, then test what the rules actually do.</strong></p>
<p align="center">把开源实现、研究和实务经验融合成可执行、可追溯、可验证的 Agent Skill。</p>
<p align="center"><a href="#english">English</a> · <a href="#中文">中文</a> · <a href="#install--安装">Install / 安装</a></p>

## Fusion in Practice / 融合示例

Can you report when a store has not sent its feed? The accounting policy applies to final reports; the operations guide applies to previews. Keep both as explicit branches, apply the importer's revision rule to both, count a copied policy only once, and drop an unsupported exception for small batches.

**订单日报：少一份门店数据，到底出不出？** 财务政策管正式版，运营指南管预览：缺报时可以出带标记的预览，正式版暂缓；两种模式都按导入规则去重。转述的政策只算一份，没依据的「小批次例外」不写进 Skill。

[Fusion case and observed results / 融合用例与实测结果](tests/fusion-acceptance.md). The PDF and CSV repair cases are separate [regression checks](tests/README.md).

<a id="english"></a>

## English

- **Build:** “Turn these research notes and working examples into an installable Skill. Show which evidence supports each rule.”
- **Upgrade:** “Integrate these policies and this importer into our reporting Skill. Resolve contradictions and check the old and new behavior on the same inputs.”
- **Audit:** “Which rules are unsupported or contradictory? Recommend what to keep, split, or drop. Don't edit the Skill.”

Organize by the decision, not by where you read it. Merge agreement, connect complementary methods, and keep conflicts as conditional rules only where both sides apply. Deliver the real Skill files, the evidence behind the important rules, and the results of running them where feasible.

<a id="中文"></a>

## 中文

- **新建**：「把这几份研究笔记和可运行的开源例子融合成一个 Skill，每条关键规则都能回查。」
- **迭代**：「把这套政策和导入实现融进现有日报 Skill。互相打架的规则拆清适用条件，改前改后用同一批输入跑一遍。」
- **只审查**：「看哪些规则没证据，哪些互相冲突；告诉我该合、该分还是该删，先不改文件。」

按要解决的问题整合，不按来源逐篇做摘要。重复的合并，互补的串起来，冲突的查适用条件；证据不够就先不立规则。最后交付真实的 Skill 文件、关键规则的出处和取舍，以及用例结果；没跑的明确标出。

## Install / 安装

```bash
git clone https://github.com/Super-Stud/super-saiyan-skill.git
cd super-saiyan-skill
./scripts/install.sh codex
# claude | codex | cursor | gemini | opencode | workbuddy | openclaw | agents | all
```

The installer links to this checkout. Running it again from the same checkout leaves that link alone. It refuses to overwrite an existing directory, file, or a link to another location. / 安装使用软链接。同一仓库重复运行不会覆盖；遇到已有目录、文件或指向其他位置的链接会停止。

Review the [skill entry point](skills/super-saiyan-skill/SKILL.md) and [license](LICENSE).

### 灵感与致谢

吸收了以下开源项目与融合方法论的精华：[anthropics/skills](https://github.com/anthropics/skills)、[alchaincyf/nuwa-skill](https://github.com/alchaincyf/nuwa-skill)、[alchaincyf/darwin-skill](https://github.com/alchaincyf/darwin-skill)、[agentsope/SkillAlchemy](https://github.com/agentsope/SkillAlchemy)、[obra/superpowers](https://github.com/obra/superpowers)、Adler《如何阅读一本书》主题阅读、Noblit & Hare 元民族志、芒格格栅思维与李小龙《截拳道之道》。
