独立检索覆盖 2026-06-01 至 12-01 的 arXiv、OpenAlex、系统工程资料及所列近邻的方法章节。部分追加查询遇到限流。**本项目实证为 0。**

**A1 · 6/10 · PROCEED。** MemScope 最接近。它已在局部代码升级时继承记忆，并在相同任务序列上比较原版与演化版。其对照从各自空库起步，代码与记忆同时变化。MemTools 已用混搭的记忆形成、存储和检索组件测 ALFWorld 成功率。旧代码读取新版数据也是成熟的部署测试。ChronoMem 测恢复快照后的问答，EvoUndo 测修改的反事实撤销。[MemScope §3–4](https://arxiv.org/html/2610.21170v1) · [MemTools §4.1](https://arxiv.org/html/2607.21404v1) · [AWS 回滚测试](https://aws.amazon.com/builders-library/ensuring-rollback-safety-during-deployments/) · [ChronoMem](https://arxiv.org/abs/2607.27773v2) · [EvoUndo](https://arxiv.org/abs/2608.28363v2)

可核验的增量是，同一自然修改的父子代码从**相同观察**分别写库，再互换两库，测旧代码降级后完成独立后续任务的能力。最低证据是四格客观成败、前缀配对区间、格式可读及实际取用记录。旧代码使用子库变差即可证明条件性遗留损害。若要归因为版本特有的不兼容，还须检验两个读取版本之间的写库效应差。实用等价结论需要区间落在预设界内。

**A3 · 5/10 · PROCEED WITH CAUTION。** HarnessLens 已按行为选题。轨迹子集研究已用历史成败分层，在真实代理更新上与全量结果比较，报告正确率估计的均方根误差及最大误差。Active Testing 已处理非均匀选样造成的估计偏差。剩余增量很窄，即排除集合中原先成功的任务究竟使哪一次发布决策翻转，代价多大。[HarnessLens](https://arxiv.org/abs/2608.27311v1) · [轨迹子集研究 §5.3](https://arxiv.org/html/2609.24928v2) · [Active Testing](https://proceedings.mlr.press/v139/kossen21a.html)

最低证据是冻结修改、预算、发布阈值和错发错拒损失，在全量配对结果上重演决策。给排除层已知正入样概率，另估新增成功，与纯定向、均匀和按历史成败分层逐项比较。四个修改的重复抽样只刻画这四次决策的不确定性。

**首选 A1 终判：PROCEED。**