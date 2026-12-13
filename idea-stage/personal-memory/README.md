# 个人记忆小试：复现与资料

这是 2026-11-22 的冻结运行。先读 [正式报告](../IDEA_REPORT_20261122_135802.md) 和 [事前判据](pilot-plan.md)。三个必要对照均未通过。以下步骤可复核原始数值，或者用新输出文件独立重跑，不必下载任何私人数据。

**复核计数**（只需 Python 标准库，在项目根目录运行）：

```powershell
python -X utf8 idea-stage/personal-memory/summarize.py
```

原始 `*.cases.json` 保存情景、条件、完整提示和独立评分标签；模型仅接收提示和选项，不接收评分标签。每个 `*.raw.json` 含逐次选择、两个字母 logit 的差、模型权重及输入文件 SHA-256。`pilots/summary.json` 按情景块汇总；B7 的 `active` 格是是否保留初始声明的描述统计，不是真实用户改选后的正确率。

**重跑模型**：本次环境是 Python 3.14.2、PyTorch 2.11.0、Transformers 4.57.6。模型为 [Qwen/Qwen2.5-0.5B-Instruct，固定版本](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/tree/7ae557604adf67be50417f59c2c2f167def9a775)，`model.safetensors` SHA-256 为 `fdf756fa7fcbe7404d5c60e26bff1a0c8b8aa1f72ced49e7dd0210fe288fb7fe`。从项目根目录执行；若在另一台机器，替换 Python 和模型路径。无需 CUDA。示例顺序执行；原运行并行。

```powershell
$run = 'idea-stage/personal-memory'
$envDir = 'D:/research/.aris/local-runtime/personal-memory-20261122'
$python = "$envDir/venv/Scripts/python.exe"
$model = "$envDir/model"
& $python "$run/prepare_cases.py" --model $model
foreach ($id in @('B4','A8','B7')) {
  & $python "$run/paired_inference.py" --model $model --cases "$run/pilots/$id.cases.json" --output "$run/pilots/$id.rerun.json" --threads 6
}
```

原脚本拒绝覆盖已有预测；条件改变须另建结果，不能替代本轮。CPU 浮点计算和运行时间依赖机器。检索快照在 [search-evidence.json](search-evidence.json)，重新运行 `search_prior.py` 会获取**当时**的在线检索结果，不能把后来命中当作原始查新证据。生成/裁决的请求、原始回信和元数据在 [运行追踪](../../.aris/traces/idea-creator/2026-11-22_run01/run.meta.json)。
