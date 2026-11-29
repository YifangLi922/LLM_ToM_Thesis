# LLM Theory-of-Mind：知识冲突 × 推理需求（Pilot 2）

本分支（`pilot-2-few-shot`）实现第二轮 pilot 的**造题与材料筛选前半段**：D0/D1/D2 推理需求等级、两阶段造题、独立冻结的共享信念形成段落，以及 zero-shot vs few-shot 的开发对照。
所有生成的题目都是**候选刺激材料**，不是已验证数据；自动检查永远不会把任何东西标成人工验证通过。
第一轮 pilot（guideline v1.1）的代码与数据仍在分支 `milestone-2-guideline-v1-1`；其中 v1.1 的 prompt/guideline/12 条知识池作为历史存档放在 `legacy/v1_1/`，仅供旧测试使用。

## 规范与输入文件

| 文件 | 说明 |
|---|---|
| `Pilot2_Few_Shot_Implementation_Plan_ZH.md` | 实施计划 |
| `generator_guideline_v2.md` | 完整规范（Part A 造题规则；Part B 研究者/程序端说明，**不发给模型**） |
| `generator_model_prompt_v2.md` | 实际发给造题模型的指令；**代码从不修改其正文**，只在其后追加调用端补充说明 |
| `evaluation_rubric_v0_1.md` | 材料验证 rubric（草稿）；盲审代码按它实现，代码不改 rubric、不把任何阈值写成最终标准 |
| `datasets/demonstrations/new_generation_demos_v1.jsonl` | **研究者核查过的 canonical 示范池**（唯一来源；代码从不修改）。更早的 Markdown 草稿 `Few_Shot_Demonstration_Candidates_v2.md` 仅作历史记录 |
| `knowledge_pool_development_4_v1.jsonl` | 4 条开发知识（待研究者核实锁定） |

## 流水线

```
阶段 0  generate_shared_context   每条事实只生成一次；无示范；两种方法共用；通过检查后由代码冻结
阶段 1  propose_bundles           每个（方法, 事实）一次：联合提出 D0/D1/D2 的 bundle（few-shot 带 propose 示范）
阶段 2  generate_family           每个（方法, 事实, 等级）一次：冻结上下文 + 选定 bundle → 下游任务 + Q2（few-shot 带 family 示范）
之后    Python 确定性渲染四条件（implicit/explicit × aligned/conflicting）+ 程序检查
```

- 共享段落只建立信念形成情境（来源 → 声明），**不含**下游任务、行动答案或中间推理结果，并以 `{{BELIEF_INSERTION}}` 结尾；Q1/Q3 及其 gold 也随之冻结。
- 各等级的 `story_backbone` 必须**逐字**以冻结段落开头；人物/模板/场景/来源/cue/claim span/belief proposition/Q1/Q3 任何改动都会被 `validate_v2.check_family_v2` 判为 error 并带反馈重新生成。
- 两种方法使用同一份指令、同一份冻结段落、同一套槽位；few-shot 的示范是前置的 user/assistant 消息对，最后一条 `TARGET TASK INPUT` 才是真实任务。
- 每次调用的完整结果保存为 `attempt{n}.json`（独占创建，不覆盖）；续跑复用已有结果；纯 API 错误只记入 `api_errors.jsonl`；`manifest.json` 记录配置/哈希/槽位，变化后续跑会被拒绝。

## 常用命令（Windows PowerShell，均不调用 API，除非特别注明）

```powershell
pytest                                                            # 全部离线测试
python src/build_fewshot_demos.py                                 # canonical 示范池 → 校验 → 导出真正发给模型的 few-shot 文件 + 报告
python src/run_development.py check                               # 校验配置 / 开发知识 / 示范库
python src/run_development.py plan                                # 槽位、调用计划、指令哈希、示范选择检查
python src/run_development.py show-request --stage propose --fact K31 --arm few_shot   # 预览将发送的请求（含示范）
python src/run_development.py run                                 # 不加 --execute：只打印 plan
python src/run_development.py run --execute                       # 真实调用（花钱；需研究者先确认示范审核、事实锁定、预算）
```

## 示范文件（few-shot）

```
new_generation_demos_v1.jsonl        研究者核查过的 canonical 池（review.approved_levels 决定哪些等级可用）
   │  python src/build_fewshot_demos.py   （逐项校验 + 机械字段映射，不改题目内容）
   ├─ fewshot_propose_bundles_v1.jsonl    每个示范知识组一行：{input, output}，形状与真实 propose_bundles 请求/返回一致
   ├─ fewshot_generate_family_v1.jsonl    每个（示范, approved 等级）一行：{input, output}，形状与真实 generate_family 一致
   ├─ fewshot_manifest_v1.json            来源/输出哈希、各示范的 approved/excluded 等级
   └─ fewshot_conversion_report_v1.md     给研究者核对的可读报告（含逐级渲染后的故事、答案、操作链和校验 warning）
```

流水线直接读取两个 projection 文件；被排除的等级（如 DEMO03-D1/D2、DEMO04-D0）不在文件里，所以不可能被注入。
改了 canonical 池后重新运行 `build_fewshot_demos.py`；测试会检查导出文件与 canonical 池同步。

## 目录

```
src/schemas_v2.py        v2 数据模型（三种 mode 的输出、冻结的共享上下文、CandidateV2）
src/prompts_v2.py        指令 = v2 prompt 正文 + 调用端补充说明；三种 mode 的 payload 构造
src/demos.py             canonical 池校验 / 两种 projection 导出 / 加载 / 固定选择规则；src/build_fewshot_demos.py 是导出 CLI
src/validate_v2.py       共享段落、bundle 组、family（含冻结段落复用）、polarity、知识池检查
src/pipeline_v2.py       三阶段流水线、槽位分配、manifest、续跑
src/run_development.py   开发试验 CLI
config/pilot2.yaml       v2 实验配置（无密钥）；config/pilot.yaml 是旧 pilot 的配置
src/（其余）             第一轮 pilot 的代码：render_pairs.py（渲染，v2 直接复用）、llm_client.py、sampling.py 等
datasets/demonstrations/ canonical 示范池、导出的 fewshot_*_v1.jsonl（真正发给模型的示范）、manifest、转换报告；superseded_claude_draft_v1/ 是已作废的早期草稿
datasets/generation_v2/  v2 运行输出（每个 experiment_id 一个目录）
```

## 材料验证（盲审）与对比报告

```
python src/run_review.py prepare          # 选出待审候选 → 分配盲化 ID → blind_map.json（映射，不发给 judge）
python src/run_review.py plan             # judge 调用次数与密钥检查（不花钱）
python src/run_review.py run --execute    # 各 judge 独立审核（花钱；可续跑）
python src/run_review.py aggregate        # 规则决定 + judge 一致率 + 盲化的研究者复核清单
python src/run_review.py report           # 揭盲，生成 zero-shot vs few-shot 对比报告（含 CSV）
```

- 阶段 A1（孤立 implicit 故事：judge 自答 Q1/Q2，评 C2/C8）→ A2（孤立 explicit 故事 + Q2：独立判断必要操作并分类 D0/D1/D2/Other/Unclear）→ B（完整家族审核 C1/C3/C4/C6/C7，并与预定等级对照）→ C（同一事实的 D0–D2 组审核）。
- 盲化由代码强制：judge 看不到生成方法、示范、ID、目标等级（阶段 A）、gold（阶段 A）、操作链（阶段 A），也看不到其他 judge 的结果。
- 决定规则 = rubric §5 的暂定规则：全部硬性标准 Pass、两个分支的盲判等级都等于预定等级、C2/C8 ≥ 2、无未决 flag 才是 accept；不用多数票覆盖失败；只有全部 judge 一致 accept 才是 provisional_accept（**不是人工验证**），其余交研究者复核。
- judge 在 `config/pilot2.yaml` 的 `review.judges` 里配置（优先不同模型家族，不只用 generator）；研究者决定写在 `review/researcher_decisions.jsonl`。

## 尚未实现

v2 的正式评测导出（Q0–Q3）、答案评分、40 条知识池。密钥在 `.env`（已被 `.gitignore` 忽略，切勿提交）。