# 🔮 天机 / Tianji

一站式命理测算 Agent Skill —— 输入出生日期和姓名，自动完成八字五行、袁天罡称骨、紫微斗数、西洋星座、三才五格姓名测算；多人时自动合盘评分。

适用于个人、夫妻、家庭、团队、合伙人等任意组合。

An all-in-one Agent Skill for traditional Chinese fortune analysis. Input birth data and name, get BaZi (Four Pillars), bone weight fortune, Zi Wei Dou Shu chart, Western zodiac, Sancai Wuge (name numerology based on Kangxi dictionary strokes), and multi-person synastry scoring.

遵循 [Agent Skills 开放标准](https://agentskills.io)，兼容 Claude Code、Cursor、GitHub Copilot、Codex、Windsurf、Gemini CLI、Perplexity Computer 等 30+ AI Agent 平台。

[🛠️ Coze 技能商店](https://www.coze.cn/skills?skill_share_pid=7629277828386947078) · [📦 npx 安装](#安装--install) · [📜 Agent Skills 标准](https://agentskills.io) · [🐋 Built with OrcaRouter](https://www.orcarouter.ai/ref/ref_c65a38315ebd6ec0e4a0)

[![Validate](https://github.com/Ficere/tianji/actions/workflows/validate.yml/badge.svg)](https://github.com/Ficere/tianji/actions/workflows/validate.yml)
[![Publish](https://github.com/Ficere/tianji/actions/workflows/publish.yml/badge.svg)](https://github.com/Ficere/tianji/actions/workflows/publish.yml)
[![Pages](https://github.com/Ficere/tianji/actions/workflows/pages.yml/badge.svg)](https://github.com/Ficere/tianji/actions/workflows/pages.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)

<!-- 各平台一键安装命令 / Per-platform one-liners -->

| 平台 / Platform | 一键安装 / One-liner |
|---|---|
| [ClawHub](https://clawhub.com) | `clawhub install tianji` |
| [skills.sh](https://skills.sh) | `npx skills add Ficere/tianji` |
| [agentskill.sh](https://agentskill.sh) | `/learn @Ficere/tianji` |
| [Smithery](https://smithery.ai) | Web UI 一键绑定 / one-click bind |
| [Coze 技能商店](https://www.coze.cn/skills?skill_share_pid=7629277828386947078) | Web UI 「获取」 / click "Get" |

## 安装 / Install
直接告诉你的agent（coze、hermes、openclaw等等）
```txt
请帮我安装这个技能https://github.com/Ficere/tianji
```

或者，如果你自诩专业：

```bash
npx skills add Ficere/tianji
```

> 需要 Node.js。安装后 Agent 会自动发现并按需加载该技能。
>
> Requires Node.js. Once installed, your agent will auto-discover and load this skill when relevant.

<details>
<summary>其他安装方式 / Alternative methods</summary>

**手动安装 / Manual install：**

```bash
git clone https://github.com/Ficere/tianji.git
# 将整个目录复制到你的 Agent 的 skills 目录下即可
# Copy the directory to your agent's skills folder:
#   Claude Code:  ~/.claude/skills/
#   Cursor:       .cursor/skills/
#   Copilot:      .github/skills/
#   Codex:        ~/.codex/skills/
#   Gemini CLI:   .gemini/skills/
```

**Coze 技能商店 / Coze Skill Store：**

直接访问 [技能商店页面](https://www.coze.cn/skills?skill_share_pid=7629277828386947078)，点击「获取」即可添加到你的 Coze Agent 中。

**Perplexity Computer：**

下载本仓库 zip → 在 [Skills 管理页面](https://www.perplexity.ai/computer/skills) 上传。

</details>

## 使用 / Usage

### 固定报告与 PDF / Editorial reports

最终报告默认采用金墨编辑式结构：基础信息与置信度 → 个人命盘 → 场景合盘 → 场景协作 → 当前阶段与三年时间线 → 和解命题 → 紫微十二宫附录。准备结婚时增加钱与债务、居住工作、家务照护、双方父母边界、生育亲密、冲突安全及双向沟通，不强制六维倾向分或总体预测置信度百分比。

出生时辰未知时，不会自动填中午。只有用户明确指定假设时刻，才通过 `birth_time_source: "assumed"` 与 `birth_time_note` 生成完整条件报告；相关标签进入正文、表格及 PDF 页眉，得分不代表婚姻成功率。公开仓库只保留通用模板和虚构案例，不存放真实私人合盘。

```bash
pip install -r requirements-report.txt
python scripts/tianji.py --input input.json --narrative narrative.json --output-dir out --pdf
```

输出同内容的 `tianji_report.md/.html/.pdf`。模板与完整运行规则见 [编辑式报告规范](references/editorial-report.md) 与 [叙事字段片段](templates/editorial-narrative.json)；不需要 PDF 时仅安装 `requirements.txt`，省略 `--pdf`。旧版可显式选择 `--report-style legacy`，原 Python API 默认值保留，调用新格式请传 `report_style="editorial"`。

安装后直接用自然语言触发，无需任何配置：

```
帮我算一下，张三 1990年5月20日 08:30 出生，男
```

```
张三 1990-05-20 08:30 男，李四 1992-08-15 14:00 女，做个合盘分析
```

```
帮我测一下"刘德华"这个名字的三才五格
```

```
帮我排个紫微命盘
```

```
天秤座和白羊座配不配
```

## 测算能力 / Features

| 模块 | 说明 |
|------|------|
| **八字五行** | 四柱全自动计算（天文算法精确节气）、五行分布、十神、纳音、藏干、日主旺衰 |
| **袁天罡称骨** | 年月日时骨重查表、52 首歌诀、等级评定 |
| **紫微斗数** | 命宫/身宫、十二宫、五行局、14 主星、12 常用辅星、四化与大限 |
| **西洋星座** | 太阳/月亮/上升三星；境外出生时间按当地时区换算 UT |
| **三才五格** | 康熙字典笔画（48700+ 字）、天格/人格/地格/外格/总格、81 数理吉凶、三才生克配置、综合评分与评级 |
| **合盘评分** | 五行互补 + 生肖关系 + 星座 + 日主生克 + 称骨 + 姓名合盘，100 分制综合评定 |

### 结构化输出与 HTML 报告 / Structured output & HTML report

除自然语言报告外，本技能还输出受 JSON Schema 约束的 `reading.json`，并可一条命令完成输入校验、排盘、结构转换和静态 HTML 渲染：

```bash
python scripts/tianji.py \
  --input tests/fixtures/input_three_people.json \
  --output-dir tianji-output \
  --scenario 团队协作
```

- `schemas/input_v1.schema.json` —— 1–8 人输入契约，严格校验日期、时间和未知字段
- `schemas/reading_v8.schema.json` —— 解读结果的结构契约，CI 会校验所有 examples
- `scripts/reading_contract.py` —— v8.0–v8.2 兼容迁移与统一验证入口
- `prompts/` —— 叙事生成提示词（个人 / 合盘）
- `examples/` —— 个人与合盘两份完整示例，可直接渲染预览

### GitHub Pages 匿名 Demo + OrcaRouter

仓库内置 `.github/workflows/pages.yml`，可用 GitHub Actions 构建并发布匿名、虚构数据的三人团队合盘页面。工作流先运行本地确定性计算，再用 OrcaRouter 免费模型润色合盘文字；模型不可用或返回 429 时，自动保留离线文案并继续部署。

安全边界：

- `ORCA_AK` 只在 Actions 的模型调用步骤中读取，不会注入浏览器 JavaScript，也不会进入 Pages 产物。
- 发给模型的上下文不含姓名、生日、城市、性别和四柱，只保留 P1/P2/P3、派生特征与确定性分数。
- 模型只能覆盖六个叙事字段，不能修改任何分数；模型输出会再次通过 `reading_v8` 契约校验和 HTML 转义。
- Pages 发布的固定 Demo 使用 `tests/fixtures/input_three_people.json` 中的别名和虚构数据，不发布真实团队资料。

首次启用：

1. 在仓库 `Settings → Secrets and variables → Actions` 添加 `ORCA_AK`。
2. 在 `Settings → Pages → Build and deployment` 中把 Source 设为 **GitHub Actions**。
3. 打开 Actions 的 **Deploy Anonymous Demo to GitHub Pages**，点击 **Run workflow**。可选 `orcarouter/free` 或明确的 DeepSeek `-free` 模型。

> GitHub Pages 是纯静态托管，Repository Secret 只能在 Actions 构建时使用。因此这个部署是“构建时生成的匿名报告”，不是让访客在页面中实时提交出生资料。如果以后需要实时交互，应增加带服务端密钥托管的 API，并另行设计鉴权、滥用控制与隐私同意。

### 版本要点 / Release highlights

| 版本 | 要点 |
|------|------|
| **v8.5** | 固定编辑式章节与金墨 A4 PDF；用户明确指定的假设时刻进入输入契约、个人/合盘标签与页眉；婚前六项协作模板；可省略六维信号分与总体置信度百分比；保留 legacy API，新增安全渲染与 PDF 回归 |
| **v8.4** | 时柱、日柱、农历日、称骨与紫微时辰默认按真太阳时，年柱/月柱按出生瞬间；修复中国 1986–1991 年夏令时被忽略；支持 Agent 传入区县级 `birth_lat`/`birth_lon`；新增 `render_report.py` 固定格式 Markdown + HTML 报告；合盘生肖补充辰午酉亥自刑；新增真太阳时独立引擎对照测试 |
| **v8.3** | 统一输入/输出契约与一站式 CLI；支持 1–8 人报告；修复境外出生时间硬编码 UTC+8 与紫微漏算天马；HTML 全量转义；加入 lunar-python、Swiss Ephemeris、iztro 固定版本交叉验证 |
| **v8.2** | 深层分析层 `deep`：人元司令藏干十神、刑冲合会、用神喜忌（含流派声明与置信度）、跨系统一致性检测。**纯计算层增强，报告篇幅与 v8.1 持平** |
| **v8.1** | 合盘计分改为人对均值制（修复 5 人组可得 105 分的量纲缺陷）；补齐姓名合盘计分；schema 单一真源约束 |
| **v8.0** | `reading.json` 结构化输出 + JSON Schema 约束 + 静态 HTML 报告渲染器 |
| **v7.x** | 全球任意城市真太阳时校正与上升星座；中国全境强制 UTC+8 但按实际经度修正 |
| **v6.x** | 紫微四化飞星、大限序列、格局识别；月亮星座（Meeus Ch.47） |
| **v5.x** | 多场景合盘（情侣/亲子/团队/管理者）与三层叙事整合 |
| **v4.x** | 四柱全自动计算（立春精确时刻 Meeus VSOP87 + 节气月柱 + JDN 日柱）；姓名综合评级与三才评级分离 |

> 交叉验证用于确认代码计算的一致性，不证明命理具有科学预测效度。四柱对照固定版本的 [`lunar-python`](https://github.com/6tail/lunar-python)，太阳/月亮/上升对照 [Swiss Ephemeris](https://github.com/aloistr/swisseph)，紫微离散排盘对照固定版本的 [`iztro`](https://github.com/SylarLong/iztro)。版本、样本和容差见 `references/validation-sources.md`。

**关于 v8.2 的深层分析**：`analyze_person()` 返回值新增 `deep` 区块，内含用神喜忌、藏干十神、刑冲合会与跨系统一致性检测。
设计原则是**只增加解读深度、不增加输出篇幅** —— schema 对 `overall_analysis`（≤260 字）等字段设有硬性长度上限，
深层结论须溶进既有段落，不得新开章节。用神取法各家分歧极大，脚本因此显式输出所依流派、取用依据链与置信度（0.1–0.95），
并在扶抑与调候结论相反时标注另一流派的相反结论，而非伪装成唯一定论。
> 晚子时（23:00–24:00）采用「不换日柱」派，与部分排盘工具的「换日柱」派结果不同，属门派选择而非计算误差。
>
> Four-pillar results are cross-verified against an independent implementation (`lunar-python`) on boundary cases.
> Late Zi hour (23:00–24:00) follows the "keep the same day pillar" school — a documented convention choice, not an error.

<details>
<summary>合盘评分细则 / Scoring breakdown</summary>

| 维度 | 分值 | 评估内容 |
|------|------|----------|
| 五行平衡 | 20 | 合计五行平衡度、互补关系 |
| 五行俱全 | 5 | 是否五行齐全 |
| 生肖关系 | 20 | 六合 / 三合 / 六冲 / 相害（**人对均值**） |
| 星座合盘 | 15 | 相位角度匹配度（**人对均值**） |
| 日主生克 | 20 | 天干合 / 相生 / 相克（**人对均值**） |
| 称骨对比 | 15 | 平均骨重 |
| 姓名合盘 | 5 | 人格五行互补 + 三才配置（仅全员提供姓名时） |
| **总分** | **100** | ★ ~ ★★★★★ |

**两个关键约定（v8.1）**

1. **人对均值，不累加。** 生肖 / 星座 / 日主三项取两两人对得分的均值，
   使 2 人组与 5 人组处于同一量纲、可直接比较。
   （v8.1 之前为累加式，5 人组最高可得 **105** 分、2 人组最高仅 **77** 分，且姓名项从不参与计分。）
2. **未提供全员姓名时，姓名项计 0 分且满分降为 95**（见输出的 `max_possible`），
   评级基于 `total / max_possible` 百分比，避免无姓名组合被系统性压低。

> 本表、`SKILL.md` §9.1、`schemas/reading_v8.schema.json` 与 `analyze_synastry` 的**真实计算输出**
> 由 CI 四方回归校验（`tests/test_suite.py` 对 2/3/5 人随机组合抓挡位与总分），不仅校验示例文件。

</details>

<details>
<summary>三才五格计算说明 / Sancai Wuge details</summary>

**五格计算公式：**

| 类型 | 天格 | 人格 | 地格 | 外格 | 总格 |
|------|------|------|------|------|------|
| 单姓复名 | 姓+1 | 姓+名₁ | 名₁+名₂ | 总-人+1 | 全部之和 |
| 单姓单名 | 姓+1 | 姓+名 | 名+1 | 2 | 全部之和 |
| 复姓复名 | 姓₁+姓₂ | 姓₂+名₁ | 名₁+名₂ | 总-人 | 全部之和 |
| 复姓单名 | 姓₁+姓₂ | 姓₂+名 | 名+1 | 总-人+1 | 全部之和 |

**数理五行映射：** 尾数 1-2 木、3-4 火、5-6 土、7-8 金、9-0 水

**81 数理：** 超过 81 减去 80 后查吉凶表

**笔画标准：** 康熙字典（非现代简体），内置 48700+ 字查找表

---

**⚠️ 三才评级 vs 综合评级（v4.1）**

姓名测算输出包含两个独立的评级，请注意区分：

| 评级 | 含义 | 示例 |
|------|------|------|
| **三才评级** | 仅评价三才配置（天格·人格·地格的五行生克关系） | "金金金" → 三才评级「大吉」 |
| **综合评级** | 基于五格数理吉凶 + 三才配置的加权综合评分 | 综合 66 分 → 综合评级「平·中等」 |

一个姓名可能三才配置极佳（如三才同属，评级「大吉」），但五格数理偏弱（如多为「半吉」），导致综合评分不高。反之，五格数理全为「大吉」的姓名即使三才仅为「吉」，综合评分仍可达 95+。

**综合评级标准 / Overall Rating Scale：**

| 综合评分 | 综合评级 | Score | Overall Rating |
|----------|----------|-------|----------------|
| ≥ 90 | 大吉 · 上上等 | ≥ 90 | Excellent |
| ≥ 80 | 吉 · 上等 | ≥ 80 | Good |
| ≥ 70 | 半吉 · 中上 | ≥ 70 | Above Average |
| ≥ 60 | 平 · 中等 | ≥ 60 | Average |
| ≥ 50 | 偏弱 · 中下 | ≥ 50 | Below Average |
| < 50 | 凶 · 下等 | < 50 | Poor |

**综合评分权重 / Score Weights：** 人格 35% + 地格 20% + 总格 20% + 三才 15% + 天格 5% + 外格 5%

</details>

## 使用案例 / Use Cases

> 以下案例均使用虚拟人物与虚拟信息，仅供演示参考。详细内容见 `references/use-cases.md`。

### 案例一：个人完整命理分析

**输入**：陈明远，男，1992-03-15 14:30，出生城市武汉。

**输出**：八字排盘 + 称骨算命 + 紫微斗数（命宫、主星、四化飞星、大限）+ 星座分析（太阳、月亮、上升三星）+ 姓名五格（人格、地格、总格、三才、综合评级）。

### 案例二：夫妻合盘分析

**输入**：王志远（男，1988-11-23 09:15，成都）+ 李雨薇（女，1990-06-08 19:40，杭州）。

**输出**：两人分别排盘后，计算五行平衡（15/20）+ 五行俱全（5/5）、生肖关系（12/20）、星座相位（5/15）、日主生克（16/20）、称骨对比（12/15）、姓名合盘（3.7/5），总分 68.7/100 → “中等组合”，并给出具体改善建议。

### 案例三：团队/合伙人多人合盘

**输入**：张子安（男，1985-07-12 06:30，北京）+ 陈伟（男，1987-09-05 11:00，广州）+ 刘芳（女，1991-12-20 16:20，深圳）。

**输出**：团体五行分布分析（火行显著不足）、三对关系检查（牛羊冲作为冲突点）、合盘总分 72/100 → “良好组合”，并给出分工建议。

### 案例四：姓名五格单人测算

**输入**：单一姓名 "赵子涵"。

**输出**：五格笔画数理、吉凶、五行、三才配置（土金土 → 大吉）、综合评分 82 分 → “吉·上等”，给出性格与发展建议。

## 独立脚本 / Standalone Scripts

核心脚本均可脱离 Agent 平台独立运行（Python 3.10+）。

### 依赖安装 / Dependencies

```bash
pip install -r requirements.txt
```

| 依赖 | 必需性 | 缺失时的降级行为 |
|------|--------|----------------|
| `lunar-lite` | **必需** | 农历退化为「正月初一」，**称骨结果不可用** |
| `timezonefinder` + `pytz` | 境外出生地必需 | 时区按经度粗略估算，遇夏令时/历史时区变更时上升星座可能偏差约 1 小时 |
| `jsonschema` | **必需** | 输入、reading 和 HTML 渲染会拒绝继续执行 |

> 任何因依赖缺失而降级的结果，都会写入输出 JSON 的 `warnings` 字段（包含 `code` / `field` / `severity`），
> 供调用方判断是否可信。`warnings: []` 才代表全部模块按完整精度计算。
>
> Any dependency-related degradation is reported in the `warnings` array of the output JSON — an empty array means full precision.

**推荐的一站式入口：**
```bash
python scripts/tianji.py --input data.json --output-dir tianji-output
```

**只运行命理计算引擎：**
```bash
python scripts/fortune_calc.py --input data.json --output result.json
```

**三才五格姓名测算：**
```bash
# 复姓（欧阳/司马/诸葛等 90+ 个）自动识别，无需手工指定
python scripts/name_wuge_calc.py --name "欧阳娜娜"
# 也可显式覆盖自动识别
python scripts/name_wuge_calc.py --name "张三" --surname-len 1
python scripts/name_wuge_calc.py --input names.json --output result.json
```

**HTML 报告渲染：**
```bash
python scripts/generate_html.py --reading reading.json --output report.html
```

**运行测试：**
```bash
pip install -r requirements-dev.txt
npm ci
python -m unittest discover -s tests -p 'test_*.py'
```

<details>
<summary>命理测算输入 JSON 示例 / Sample input for fortune_calc</summary>

```json
{
  "members": [
    {
      "name": "张三",
      "gender": "男",
      "solar_date": "1990-05-20",
      "birth_time": "08:30",
      "lunar": {"month": 4, "day": 26},
      "surname_len": 1
    },
    {
      "name": "李四",
      "gender": "女",
      "solar_date": "1992-08-15",
      "birth_time": "14:00",
      "lunar": {"month": 7, "day": 17},
      "surname_len": 1
    }
  ]
}
```

> `bazi` 字段可省略，脚本基于天文算法自动计算完整四柱。若提供了 bazi，脚本会自动校验并修正。
> `lunar` 字段可省略（需 `lunar-lite`）。`surname_len` 也可省略，复姓会自动识别；仅在自动识别不符预期时才需手工指定。
> 推荐填写 `birth_city` 以启用真太阳时校正与上升星座。

</details>

<details>
<summary>姓名测算输入 JSON 示例 / Sample input for name_wuge_calc</summary>

```json
{
  "names": [
    {"name": "张三", "surname_len": 1},
    {"name": "欧阳明华", "surname_len": 2}
  ]
}
```

</details>

## 目录结构 / Structure

```
tianji/
├── SKILL.md                           # 技能入口（Agent 自动读取）
├── requirements.txt                   # Python 依赖
├── requirements-dev.txt               # 固定版本的第三方验证依赖
├── package.json / package-lock.json    # iztro 测试依赖锁
├── scripts/
│   ├── fortune_calc.py                # 命理测算引擎（八字/称骨/紫微/星座/合盘）
│   ├── name_wuge_calc.py              # 三才五格姓名测算引擎（含复姓自动识别）
│   ├── reading_contract.py             # 输入/输出契约校验与旧版迁移
│   ├── build_reading.py                # chart → schema-valid reading 骨架
│   ├── orcarouter_narrative.py          # 脱敏叙事增强；失败自动离线回退
│   ├── generate_html.py                # reading.json → 静态 HTML 快速预览
│   ├── render_report.py                # chart + narrative → 固定格式 Markdown/HTML 报告
│   └── tianji.py                       # 一站式流水线入口
├── schemas/
│   ├── input_v1.schema.json           # 输入 JSON Schema 契约
│   ├── reading_v8.schema.json         # 解读结果 JSON Schema 契约
│   └── narrative_v1.schema.json       # 固定报告解读层契约
├── prompts/
│   ├── reading_json_prompt.md         # 叙事生成提示词
│   └── synastry_addendum.md           # 合盘场景补充提示词
├── examples/
│   ├── example_personal.json          # 个人报告示例（CI 校验）
│   ├── example_synastry.json          # 合盘报告示例（CI 校验）
│   └── report/                        # 固定格式报告示例输入与解读（虚构人物）
├── tests/
│   ├── test_suite.py                  # 计算单元测试
│   ├── test_contract_pipeline.py      # 契约、安全与多人端到端测试
│   ├── test_third_party.py            # 三个独立引擎交叉验证
│   ├── test_true_solar.py             # 真太阳时排盘与独立引擎对照
│   └── test_render_report.py          # 固定报告格式渲染测试
├── references/
│   ├── kangxi_strokes.json            # 康熙字典笔画查找表（48708 字）
│   ├── city_coords.json               # 城市经纬度表（中国全境 + 全球主要城市）
│   ├── weight-tables.md               # 称骨对照表（52 首歌诀）
│   ├── use-cases.md                   # 使用案例
│   └── report-format.md               # 固定报告格式（chart + narrative → MD/HTML）
├── LICENSE
└── README.md
```

## 发布与分发 / Publishing

本仓库配置了 CI 自动发布流程，push tag `v*` 即可一键分发到以下主流平台：

| 平台 | 类型 | 安装命令 |
|------|------|----------|
| [ClawHub](https://clawhub.com) | OpenClaw 官方注册表 | `clawhub install tianji` |
| [agentskill.sh](https://agentskill.sh) | 社区目录 | `/learn @Ficere/tianji` |
| [skills.sh](https://skills.sh) | 多平台索引 | `npx skills add Ficere/tianji` |
| [Smithery](https://smithery.ai) | MCP 大市场 | Web UI 一键安装 |
| [Coze 技能商店](https://www.coze.cn/skills?skill_share_pid=7629277828386947078) | 字节 Coze | Web UI「获取」 |

发布流程与凭证配置见 [.github/PUBLISHING.md](.github/PUBLISHING.md)。

## 免责声明 / Disclaimer

本项目仅供学习和娱乐。命理学并非精确科学，人生命运取决于个人努力和选择。三才五格姓名学源自日本熊崎健翁的"五格剖象法"，属于民俗文化范畴，不应作为决策依据。

For educational and entertainment purposes only. Name numerology (Sancai Wuge) originates from Kumazaki Keno's "Five-Grid Method" and belongs to folk culture — it should not be used for life decisions.

## License

MIT
