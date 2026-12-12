---
title: "Math-for-AI：把梯度、矩阵与损失函数跑明白"
titleEn: "Math-for-AI: Learn Gradients, Matrices and Losses"
description: "Math-for-AI是Jiangbo Qiu面向转向AI的软件工程师编写的开放数学教材，七章覆盖函数、梯度、线性代数、概率、估计和信息论。本文核对固定提交的LaTeX章节，实际运行8组NumPy与PyTorch数值检查，给出从公式到代码的学习路线，同时说明示例依赖、构建条件及有限验证范围。"
descriptionEn: "Explore Math-for-AI's seven chapters with eight selected NumPy and PyTorch numerical checks, a practical study route, and clear limits on what was verified."
wechatTitle: "Math-for-AI：用代码读懂AI数学"
wechatDigest: "核对七章教材并运行八组数值检查，给出适合软件工程师的学习路径。"
pubDate: "2026-12-12"
updatedDate: "2026-12-12"
category: "Tech-News"
tags: ["AI Research", "Python", "机器学习", "数学", "开源教材"]
heroImage: "../../assets/images/math-for-ai-python-learning-guide-banner.jpg"
lastPublishedAt: "2026-12-12T01:05:28Z"
---

> **一句话结论**：Math-for-AI把常见AI数学概念连到小规模、可运行的代码，适合软件工程师补齐公式与实现之间的理解；本文核对七章源码并通过8组数值检查，验证范围限于选定示例。

Practical Math for AI 是 Jiangbo Qiu 编写的英文教材，仓库名为 Math-for-AI。它把数学符号、直觉解释和Python代码放在同一章里，目标读者是已经能写程序、希望读懂模型与训练代码的工程师。

源码：https://github.com/jiangboq/Math-for-AI

本文固定核对提交：cb6a0f10d46dd3f26b42e21a4e6a810eeeb075e6。后续章节与示例可能变化，运行结果应与版本一起阅读。

## 七章具体覆盖什么？

我们检查了主文件的章节引用、七个章节文件和代码清单。这个版本包含3个部分、7章、68个内嵌代码清单；数量来自源码结构统计，不代表68项测试全部通过。示例写在LaTeX的代码环境中，仓库没有为每个清单提供独立Python脚本。

| 部分 | 章节 | 对工程问题的帮助 |
|---|---|---|
| 函数与导数 | 1.凸函数；2.导数与梯度 | 理解函数形状、更新方向与学习率 |
| 线性代数 | 3.向量与矩阵；4.特征分解、SVD与PCA | 读懂维度、线性变换和低秩表达 |
| 概率与统计 | 5.概率基础；6.MLE与MAP估计；7.信息论 | 解释似然、先验、熵、交叉熵与KL散度 |

前言明确把重点放在AI工作中反复出现的数学概念上。读者仍需愿意慢慢读公式、手算小例子，再运行代码；Adam、泛化与Transformer架构等主题需要继续学习机器学习材料。这里更适合作为阅读这些材料时的数学参照。

![小M把同一问题的公式、小数字和Python代码逐个对齐](../../assets/images/math-for-ai-python-learning-guide-fig-01.png)

## 它为什么适合工程师补基础？

我更看重它把概念变成了可以反问的问题。看到梯度时，可以检查“某个坐标微小移动，函数值如何变化”；看到SVD时，可以检查“分解后的矩阵乘回去，还能否得到原矩阵”。这种反馈比记住一个函数名更接近实际调试。

例如，源码第2章使用中心差分检查梯度。读者既能看到解析表达式，也能改变步长，观察近似误差。它让“导数”从公式符号变成可比较的两个计算结果，但数值接近仍只说明这些输入与精度条件下相符。

第4章则把特征向量、奇异值分解和PCA放在一起。对读模型代码的人来说，一个有用的练习是先标注每个矩阵的形状，再解释为什么某个乘法成立。不要只比较库函数打印出的向量是否与书中同号：特征向量和奇异向量存在符号自由，应该检查重建或残差关系。

## 实际运行了哪些检查？

本次使用已有本地环境，Python 3.12.15、NumPy 2.5.3、PyTorch 2.14.0，运算在CPU执行。我们从固定版本抽出选定清单，保留来源路径与内容哈希，并另加数值断言。没有用输出注释代替实际运行结果。

| 检查 | 实际结果 | 这项结果说明什么 |
|---|---|---|
| Sigmoid中心差分，x=1、h=0.001 | 与解析导数绝对误差约5.89×10⁻⁹ | 该输入下近似结果吻合 |
| 二元函数梯度 | 最大绝对误差约1.48×10⁻¹¹ | 坐标差分与解析梯度吻合 |
| 一元二次函数梯度下降 | 23步到x≈2.999999642 | 指定初值与学习率下接近极小点3 |
| 对称矩阵特征分解 | 最大残差0 | 检查Av=λv关系 |
| SVD重建 | 最大绝对误差约4.44×10⁻¹⁶ | 分解后乘回得到原矩阵 |
| PCA函数 | 秩一小样本重建误差约8.88×10⁻¹⁶ | 原函数对本文构造的数据工作正常 |
| 离散熵 | 1.75 bits | 指定分布的熵值吻合 |
| 交叉熵反向传播 | 与softmax减one-hot梯度最大误差约1.49×10⁻⁸ | 核对指定logits的梯度关系 |

PCA使用本文构造的四行秩一数据，并未复跑书中的手写数字数据集。PyTorch清单原本承接前一段SciPy示例的批量变量；我们提供了一个小批量输入，清单自身的单样本logits与反向传播代码保持原样。它们应当被理解为有限函数检查。

源码也提醒了一个很有工程价值的细节：计算交叉熵时，先求概率再取对数可能遇到数值下溢。读者可以沿第7章追踪稳定计算方式。本次验证的是上述PyTorch梯度关系，没有把整个SciPy数值稳定性示例也列为已通过。

![小M用尺子核对矩阵重建与梯度，旁边留下没有检查的章节清单](../../assets/images/math-for-ai-python-learning-guide-fig-02.png)

## 怎样开始阅读和运行？

最省事的入口是仓库已有的main.pdf。本次用PDFKit确认固定版本中的138页PDF能够打开并提取文字，未逐页目视审查。想修改教材或参与排版，再准备MacTeX或TeX Live等TeX环境以及latexmk。项目Makefile提供：

```bash
make        # 构建 main.pdf
make watch  # 保存后重新构建
make clean  # 清理构建产物
```

本机没有latexmk，因此没有重建PDF。上面的构建方法来自仓库说明与Makefile，不是本次成功执行的构建记录。

只想学数学，可以先把一个完整代码清单复制到临时脚本或Notebook单元中。后面的清单可能依赖前面的导入、函数与变量，最好保持该节的执行顺序。若只复制一个末尾表达式，出现变量未定义，并不直接说明数学例子有问题。

不同示例涉及NumPy、SciPy、scikit-learn和PyTorch。本次选用环境只有其中的NumPy与PyTorch，因此范围限制在相应代码；没有为了测试修改全局依赖。读者可以为学习单独建立环境，并记录自己实际使用的版本。

## 一条能用于工作的学习路线

下面是我的学习建议。教材原有顺序是函数与导数、线性代数、概率与统计；若工作中已有具体问题，可以先定位相关章节，再回补前置知识。

1. **先写清形状与变量含义。** 一个向量代表样本、特征还是类别？矩阵的行列分别是什么？尺寸对上之后，再解释公式。
2. **为公式准备小输入。** 先用二元函数、2×2矩阵或四类分布手算；如果小例子都解释不清，直接扩大规模通常只会增加排查成本。
3. **检查不依赖外观的关系。** 梯度看差分误差，矩阵分解看残差与重建，概率看归一化与支持集，避免只对照四舍五入后的打印文本。
4. **改变一个条件并解释结果。** 换步长、学习率、矩阵秩或类别概率，先预测变化再运行。如果结果不同，记录假设和实际输出。
5. **回到一个真实代码位置。** 例如解释训练循环里的loss，或模型里一次矩阵乘法。把读过的概念写成几句自己的说明，再决定是否继续下一章。

对于“训练为什么发散”，我会先查第2章的梯度下降与第4章的矩阵性质；对于“为什么分类使用负对数似然”，再连读第5—7章。这样的阅读任务应当能够以解释一段代码结束，而不是以看完页数结束。

![小M在小样本上预测、运行、核对，再带着解释回到真实训练代码](../../assets/images/math-for-ai-python-learning-guide-fig-03.png)

## 可以怎样向项目反馈？

作者提供了GitHub Discussions入口。若准备反馈，我建议给出固定提交、章节和具体清单、运行环境、预期结果与实际输出；涉及数值误差时，还应说明数据类型与容差。这样的材料比一句“代码跑不通”更容易复现。

讨论入口：https://github.com/jiangboq/Math-for-AI/discussions

本次只读取资料，没有代替用户在Discussions发帖。教材的MIT许可在README中明确覆盖文字、图和示例代码，使用与分发时应保留相应作者和许可声明；本文保存的抽样代码也附带原LICENSE。

## 常见问题

### 零基础读者可以直接把它当完整数学课程吗？

前言面向愿意动手的软件工程师，按AI需求组织数学内容。若代数、函数等前置概念仍陌生，建议结合基础课程使用；本文没有评估所有读者的学习效果。

### 8组检查通过，是否说明全书没有错误？

不能。它们覆盖选定数值例子和输入，未覆盖全部68个清单、所有证明、SciPy/scikit-learn示例及PDF构建，也没有进行模型训练或性能测试。

### 仓库没有独立Python文件，怎么跟着练？

代码嵌在章节LaTeX中，也会显示在已有PDF里。按节复制完整清单、保留前置变量，再把自己检查的数值关系写成断言，是一个可行的起点。

## 来源与核验范围

仓库与现成PDF：https://github.com/jiangboq/Math-for-AI

固定版本：https://github.com/jiangboq/Math-for-AI/tree/cb6a0f10d46dd3f26b42e21a4e6a810eeeb075e6

教材作者为Jiangbo Qiu，原文、图与代码许可按仓库MIT声明处理；本文评论与自制配图另见文末授权。

本次未找到agent-reach skill或命令，无法运行doctor；Jina Reader请求返回403，随后直接抓取固定版本GitHub原文件成功。assets只有占位文件，没有独立源配图可下载；本文使用自制配图。数值记录、抽样代码、许可与核验脚本保存在随文研究记录中。

---

> © 2026 Author: Mycelium Protocol. 本文采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh) 授权——欢迎转载和引用，须注明作者姓名及原文链接，不得去除署名后以原创发布。

<!--EN-->

> **TL;DR**: Math-for-AI connects common AI mathematics to small executable examples. We inspected seven chapters and passed eight selected numerical checks; this supports a practical learning route, not a claim that the entire book was validated.

Practical Math for AI is an English book by Jiangbo Qiu for software engineers moving into AI. It connects notation and intuition to Python examples and applications.

Repository: https://github.com/jiangboq/Math-for-AI

Inspected revision: cb6a0f10d46dd3f26b42e21a4e6a810eeeb075e6. Results should be read with that version, since later material may change.

## What do the seven chapters cover?

We checked the chapter includes, all seven chapter files and their listings. The snapshot has three parts and 68 inline code listings. That count is a structural inventory, not a count of passing tests. Examples live inside LaTeX rather than separate Python scripts.

| Part | Chapters | Engineering connection |
|---|---|---|
| Functions and derivatives | Convex functions; derivatives and gradients | Function shape, update direction and learning rates |
| Linear algebra | Vectors and matrices; eigenvalues, SVD and PCA | Dimensions, transformations and low-rank representations |
| Probability and statistics | Probability; MLE and MAP; information theory | Likelihood, priors, entropy, cross-entropy and KL |

The preface focuses on mathematics that recurs in AI work. Readers still need to read formulas patiently, calculate small examples and execute code. Topics such as Adam, generalization and Transformer architectures require further machine-learning study; this book supplies mathematical context for that reading.

![Little M aligns a formula, small numbers and Python code for the same question](../../assets/images/math-for-ai-python-learning-guide-fig-01.png)

## Why is this useful for engineers?

I value the way concepts become testable questions. A gradient can be checked by moving one coordinate and observing the function. A decomposition can be checked by multiplying its factors back together. Those questions are useful debugging habits.

Chapter 2's central-difference example makes analytic derivatives comparable with a numerical approximation. Agreement still applies to the chosen inputs and precision. Chapter 4 similarly makes it useful to annotate matrix dimensions before interpreting a decomposition. Eigenvectors and singular vectors have sign freedom: residuals and reconstruction matter more than reproducing the exact signs in printed output.

## What actually ran?

The existing local environment used Python 3.12.15, NumPy 2.5.3 and PyTorch 2.14.0 on CPU. Selected source listings were extracted with file locations and hashes, then checked with additional numerical assertions. Printed comments were not treated as execution evidence.

| Check | Observed result | Scope |
|---|---|---|
| Sigmoid central difference, x=1, h=0.001 | Absolute error about 5.89×10⁻⁹ | Approximation against analytic derivative |
| Two-variable gradient | Maximum error about 1.48×10⁻¹¹ | Coordinate differences against analytic gradient |
| Quadratic gradient descent | 23 steps to x≈2.999999642 | Specified initialization and learning rate |
| Symmetric eigenpairs | Maximum residual 0 | Av=λv relationship |
| SVD reconstruction | Maximum error about 4.44×10⁻¹⁶ | Factors reconstruct the input |
| Source PCA function | Error about 8.88×10⁻¹⁶ | Our four-row rank-one fixture |
| Discrete entropy | 1.75 bits | The specified distribution |
| Cross-entropy backward | Maximum gradient error about 1.49×10⁻⁸ | Specified logits against softmax minus one-hot |

The PCA fixture was constructed for this review; we did not rerun the book's digits dataset. The PyTorch listing expects batch variables from a preceding SciPy listing. We supplied a small batch fixture while keeping its own single-example logits and backward code unchanged.

Chapter 7 also discusses numerical underflow when probabilities are computed before logarithms. Our check covered the PyTorch gradient relationship above; it does not establish that the full SciPy stability example was executed.

![Little M measures gradient and matrix reconstruction checks while leaving unchecked material visible](../../assets/images/math-for-ai-python-learning-guide-fig-02.png)

## How can readers start?

Read the existing main.pdf in the repository first. PDFKit opened the pinned 138-page PDF and extracted text; we did not visually audit every page. Editing and building the book requires a TeX distribution such as MacTeX or TeX Live, plus latexmk. The Makefile provides:

```bash
make        # build main.pdf
make watch  # rebuild on save
make clean  # remove build artifacts
```

latexmk was unavailable locally, so we did not rebuild the PDF. These commands were inspected in the source, not successfully executed here.

For numerical practice, copy a complete listing into a scratch script or notebook. Later listings may depend on earlier imports, functions and variables. An undefined variable after copying only a trailing expression does not establish a mathematical error.

Examples across the book use NumPy, SciPy, scikit-learn and PyTorch. The chosen environment had NumPy and PyTorch, so our execution scope was limited accordingly. No global dependencies were changed. A separate learning environment with recorded versions is a sensible starting point.

## A study route tied to real work

The following is my recommendation. The book's sequence is functions and derivatives, linear algebra, then probability and statistics. A reader with a concrete problem can locate the relevant chapter and revisit prerequisites.

1. Identify shapes and meanings: sample, feature, coordinate or class.
2. Choose inputs small enough to calculate by hand.
3. Check meaningful invariants: gradient differences, reconstruction residuals, normalization and support.
4. Change one condition, predict the outcome, then execute and explain any discrepancy.
5. Return to an actual loss calculation or matrix operation and explain it in your own words.

For divergent training, I would begin with gradient descent and matrix properties. For negative log-likelihood in classification, I would connect Chapters 5–7. Finish each reading task with an explanation of a real code location, rather than a page count.

![Little M predicts, executes and checks a small example before returning to real training code](../../assets/images/math-for-ai-python-learning-guide-fig-03.png)

## How can readers contribute feedback?

The repository offers Discussions. My recommendation is to include the commit, chapter and listing, environment, expected output and observed output. For numerical disagreements, include dtype and tolerance. We did not post a discussion on the user's behalf.

Discussions: https://github.com/jiangboq/Math-for-AI/discussions

The README explicitly applies MIT licensing to the book's text, figures and code. Preserve the required notices when using or distributing material; our saved listing excerpts include the original LICENSE.

## FAQ

### Is this a complete mathematics course for absolute beginners?

The preface addresses engineers willing to work through examples and selects mathematics for AI needs. Readers unfamiliar with prerequisites may benefit from a foundational course alongside it. We did not evaluate learning outcomes across readers.

### Do eight passing checks establish that the book is error-free?

No. They cover selected examples and inputs, not all 68 listings, proofs, SciPy/scikit-learn examples or PDF builds. No model training or performance benchmark was performed.

### How do I practice without separate Python files?

Listings are embedded in chapter LaTeX and appear in the existing PDF. Copy complete listings in section order, retain prerequisites and add assertions for the relationship you are checking.

## Sources and verification limits

Repository and existing PDF: https://github.com/jiangboq/Math-for-AI

Pinned revision: https://github.com/jiangboq/Math-for-AI/tree/cb6a0f10d46dd3f26b42e21a4e6a810eeeb075e6

Original textbook material is by Jiangbo Qiu under the repository's MIT terms. Our commentary and generated illustrations use the license below.

agent-reach's skill and command were not found, so its doctor could not run. Jina Reader returned HTTP 403; direct retrieval of pinned GitHub source files succeeded. The assets directory contains only a placeholder, so no separate source illustrations were downloaded. Illustrations here were created for this article. Source inventory, selected listings, license, execution results and checks are saved with the research records.

---

> © 2026 Author: Mycelium Protocol. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — free to share and adapt with attribution. You must credit the author and link to the original; removing attribution and republishing as original is not permitted.
