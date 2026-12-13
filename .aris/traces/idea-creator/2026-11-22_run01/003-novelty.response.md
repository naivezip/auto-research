首轮完成：已读两份原始提案、15项证据及补充论文摘要。5=可辩护 pilot 增量；分数针对新颖性而非预期胜率。
A1 | CAUTION 5 | HabitusMem/STALE已有范围与失效处理；到期恢复中间层是独立切片，但给定有效区间后弹栈对最新值算不上机制发现。
A2 | CAUTION 3 | TOKI (2606.06240) 已将双时间用于 agent 持久记忆；尚可测同到达日、不同生效日的配对偏好误判，不能重报双时间索引。
A3/B3 | CAUTION 5 | Dong等PVLDB 2009已经消解复制证据；只换来源边、测同一记忆写入器是否有选择地降权是增量，oracle 去重胜计票不是。
A4 | PROCEED 7 | SAFE-Mem已有权限匹配，ConCI已有配对披露，AgentTell(2609.32915)已有动作泄密；同一受众下以内部排序检验禁用不变、许可可变，区别于保密。
A5 | PROCEED 6 | Ask Early, Ask Late (2605.07937)强制注入澄清，VibeLifeBench有自主时钟；固定不确定性仅翻转免费到达与截止顺序，问/等与逾期联测是增量。
A6 | CAUTION 4 | Value of Information (2601.06407)已用行动效用而非信心选择提问；同熵、共同最优项翻转可诊断代理，却不是新决策规则。
A7 | CAUTION 5 | Schnabel等ICML 2016已处理选择性曝光；同点击、异菜单、共用新菜单测记忆外推有区分力，但理性模拟器加点击计数只会复现构造。
A8 | PROCEED 7 | CompAct-Bench已发现未决变已决，CONPACT已有独立约束通道，StateComp已有状态化压缩；同一份冻结压缩记忆须兼容相反未来，两支均正确是可证伪增量。
B1 | PROCEED 6 | HabitusMem/STALE均非专测遮蔽期间更新默认；到期取新默认而非旧快照不同于A1，但人工区间只适合作oracle。
B2 | CAUTION 5 | PERMA以事件驱动变化，MPT测个性化调用；下单/履约锚点在改期跨界才分歧，但显式锚点本身即答案，需与无记忆事件推理解耦。
B4 | PROCEED 8 | Bemula有匹配撤回，SAFE-Mem有权限检索，Lineage-Aware Memory Governance(2610.07258)按所有输入权限拒绝缓存；按用途撤回一源后让独立授权源继续支持同一衍生选择，是三者未展示的联合检验。
B5 | ABANDON 1 | Learning What to Ask for Tomorrow (2610.31107)原文已按未来任务复用选择偏好问题，在预算下与当前任务VoI比较并显式量化跨任务摊销收益；核心结果重复。
B6 | CAUTION 2 | Boutilier等AIJ 2006已有可行效用集合、最小最大后悔和询问；仅误选/打扰的个人助手测量尚可区分，给定效用表的结果由定义保证。
B7 | PROCEED 6 | Johnson & Goldstein 2003的默认效应、Schnabel等的曝光偏差已知；随机预选日志是否污染写入器并伤害无默认留出决策是新的下游诊断，模拟接受率不代表真人。
B8 | CAUTION 5 | CONPACT已有约束槽，StateComp已有适时释放，VibeLifeBench测长期承诺；剩余增量是紧/宽预算下同时测遗漏与已完成误重启，而非另设槽本身。
暂优先 B4、A8、B7（最后一项是高风险负结果位；隔离由模拟器制造的错误）。未写文件，运行时未披露模型ID。可继续做第二轮全序。
