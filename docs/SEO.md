# SEO 说明：这个仓库如何被搜到

开源项目的流量几乎全部来自搜索。仓库名、Description、Topics、README 的前 100 个词，决定了别人搜"朱雀检测怎么过"时能不能看到你。

## 一、关键词分层

### 主关键词（搜索量最大、竞争最高，必须出现在标题里）

- 朱雀检测 / 朱雀AI检测 / 腾讯朱雀
- AI检测 / 降AI率 / 去AI味
- AI生成检测

### 长尾关键词（转化最高，用 H2 和 FAQ 承接）

| 长尾词 | 承接位置 |
|---|---|
| 朱雀检测怎么过 | 标题 |
| 朱雀检测多少分算过 | FAQ 第 1 条 |
| AI味太重怎么改 | 三条红线 |
| 公众号文章被判AI生成怎么办 | 这个项目解决什么问题 |
| 为什么改了词分数更低 | FAQ 第 2 条 |
| 朱雀人工特征100% | 实测截图 |
| 朱雀检测免费次数 | FAQ 第 6 条 |
| 去AI味的提示词 | 关键词段 + SKILL.md |
| humanize AI text 中文 | 英文关键词行 |

### 英文关键词（承接 Google / 海外搜索）

`zhique detector` `Tencent AI detection` `AI text humanizer Chinese` `reduce AI detection score` `humanize AI writing`

### 竞争性说明

"降AI率""去AI味"这类词搜索量大但行业噪音重，单靠 README 很难排上去。这个项目真正的机会在长尾：**"朱雀检测多少分算过""为什么改了词分数更低"**——这类问题是具体的、有明确答案的，而且现有内容大多是营销文，没有数据。

## 二、仓库基本信息

**Repository name**

```
zhique-humanize
```

短、可拼、含品牌词，方便口口相传。

**Description（160 字符内，含主关键词）**

```
朱雀AI检测怎么过：九道闸提前算分，写前判题型、写后查红线，附 19 篇真实检测样本与四组对照数据。Tencent Zhuque AI detector humanizer for Chinese writing.
```

**Topics（GitHub 搜索会索引，最多 20 个，全部填满）**

```
ai-detection chinese-nlp humanize-ai-text zhique tencent-ai prompt-engineering
writing-tools wechat wechat-official-account content-creation copywriting
ai-writing nlp chinese-writing text-analysis skill doubao-skill llm
seo-tools markdown
```

**Website**：留空，或填检测站链接。**Social preview**：用 `docs/images/cover.png`（1280×640 需重新导出，见下）。

## 三、README 的 SEO 处理（已落地）

1. **一级标题含主关键词 + 一个长尾问句**：`朱雀 AI 检测怎么过？一个能提前算分的开源改稿 Skill`
2. **前 100 个词出现 3 次主关键词**：摘要段里"朱雀 AI 检测""AI 味""九道闸"各一次
3. **独立关键词行**：放在摘要之后，集中列 12 个词，便于抓取，同时不破坏可读性
4. **H2 全部用问句或含关键词**：`朱雀 100% 人工特征长什么样`、`为什么"改词"没有用`
5. **FAQ 用真实搜索问句**：9 条，每条都是有人真会去搜的一句话
6. **图片 alt 全部写成描述句**，含"朱雀检测 100%""0% 全篇疑似AI"等词
7. **表格化数据**：搜索引擎对表格和短句的抽取效果优于长段落
8. **内部链接**：目录跳到各节，正文链到 references 与 examples，降低跳出率

## 四、Social preview 规格

GitHub 的社交预览图是 **1280×640**。现有 `docs/images/cover.png` 是 1080×1440（3:4 竖版），需要单独导一张横版：

- 左半：标题「朱雀 AI 检测怎么过？」白字黑描边 + 红字「提前算分」
- 右半：100% 绿环截图
- 右下角小字：`github.com/<user>/zhique-humanize`

## 五、发布后的引流动作（决定前两周能不能起量）

1. 首版 Release 标题写成 `v8.1 朱雀检测过检规则开源`，Release 正文用四组数据表——Release 页面也会被索引
2. 在 README 里加 Shields badges（已加：License / Python / Version / No Dependencies），提高"这是个正经项目"的第一印象
3. 中文社区分发时**标题不要写"我开源了一个项目"**，写结论：`同一篇稿子测了 5 次：朱雀给 43.76%，改细节反而 0%`
4. 每条分发都链回具体小节（如 `#实测截图`），而不是首页，降低跳出
5. 有人提 issue，回复里带上小节链接——issue 页面同样被索引，且长尾词密度高

## 六、不要做的

- 不要在 README 里堆关键词列表超过一行，会被判低质
- 不要写"最强""100% 保证过"，既不可信也伤搜索质量评分
- 不要把仓库名改成 `ai-detection-bypass-tool` 这类词——短期有量，长期会被平台风控，也不符合项目本意