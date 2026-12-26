"""Suggest guides for a figure brief. Pure task routing, separate from arrow routing."""
import re
import sys
import unicodedata

# Explicit deliverables. A diagram of the experimental setup is still a system diagram.
_FRAME = re.compile(
    r"框架|架构|系统(?:结构|部署|拓扑|图)|部署图|拓扑图|技术路线|组织结构|结构图|流程图|"
    r"(?:总体|总览|整体|完整|端到端|全局|整套)(?:方法|模型|网络|系统|流程|管线|方案)|"
    r"(?:方法|模型|系统|算法|网络)(?:总览|全貌|整体|流程|概览)|全流程|"
    r"\b(?:framework|architecture|pipeline|workflow|overview|flowchart|topology|"
    r"system diagram|block diagram|experimental setup)\b")
_CONCEPT = re.compile(
    r"机制图|机制示意|原理图|原理示意|示例图|算例|概念图|局部放大|示意算|演算示意|"
    r"\b(?:concept|conceptual diagram|mechanism diagram|worked example|toy example|"
    r"illustrative example|principle diagram|close[- ]up)\b")
_EVIDENCE = re.compile(
    r"(?:实测|观测|测量|实验|试验|统计)(?:数据|结果|数值|记录|曲线|图|点|分布|值|表|对比|性能)|"
    r"(?:性能|指标|效果|误差|耗时|吞吐量|准确率|召回率|精度|损失|时延)(?:对比|比较|分布|曲线|变化|趋势|图)|"
    r"(?:实测|测得|观测到的)(?:的)?(?:准确率|性能|耗时|延时|延迟|误差|时延|频率|曲线|概率|分数)|"
    r"数据图|结果图|实验对照|消融(?:图|实验|结果|对比)|混淆矩阵|置信区间|箱线图|误差棒|"
    r"\b(?:evidence|measured|measurements?|empirical|observed data|ablation|"
    r"experimental (?:data|results?)|results? (?:plot|chart|figure)|performance (?:plot|comparison)|"
    r"confusion matrix|confidence intervals?|box ?plots?|error bars?)\b")

# Fallback when a user describes what to explain without naming a figure.
_HINTS = {
    "framework": r"从输入到输出|各模块|模块间|数据流|部署|端到端|全链路|输入.{0,16}分支.{0,16}输出|"
                 r"\bend[- ]to[- ]end\b|from input to output",
    "concept": r"示意|机制|原理|为何|为什么|如何(?:计算|选择|匹配|加权|分配|变换)|"
               r"前后状态|举例|用.{1,6}例子|单步|"
               r"\b(?:why|mechanism|schematic|illustrate how|show how|step by step)\b",
    "evidence": r"实测|统计量|csv|绘制.{0,12}分布|散点图|折线图|柱状图|直方图|"
                r"\b(?:histogram|scatter ?plot|line chart|bar chart|plot the data)\b",
}
_NEGATED = re.compile(
    r"(?:不需要|不含|不画|无需|不要|别画|不做|不涉及|不用|不展示|而非|不是|"
    r"\b(?:without|omit|exclude|not|no|do not)\b)"
    r"[^,。！!？?、；;\n]{0,80}?(?=,|。|！|!|？|\?|、|；|;|\n|只画|仅画|而是|但|\bbut\b|$)")


_SPLIT = re.compile(
    r"[,。!?、;\n+]|\b(?:and|plus|alongside)\b|"
    r"(?<=图)(?:和|与|附|配|及|并|以及|加)|(?:另画|再画|右图|下图|右边|右侧)")


def route(prompt: str) -> str:
    """Suggest framework, concept, evidence, mixed, or unknown for a short request."""
    brief = unicodedata.normalize("NFKC", prompt).casefold()
    brief = _NEGATED.sub(" ", brief)
    kinds, hints = set(), set()
    for clause in _SPLIT.split(brief):
        found = {key for key, pattern in (("framework", _FRAME), ("concept", _CONCEPT),
                                         ("evidence", _EVIDENCE)) if pattern.search(clause)}
        kinds.update(found)
        if found:
            continue
        # A graph type or a mention of a module does not establish a new panel.
        if "示意图" in clause or re.search(r"\b(?:schematic|mechanism)\b", clause):
            kinds.add("concept")
        elif re.search(r"实测|依据.{0,6}csv|from (?:a )?csv", clause):
            kinds.add("evidence")
        elif re.search(r"(?:说明|演示|解释).{0,12}(?:机制|原理|为什么|为何)", clause):
            kinds.add("concept")
        else:
            for key in ("concept", "evidence", "framework"):
                if re.search(_HINTS[key], clause):
                    hints.add(key)
                    break
    kinds = kinds or hints
    if len(kinds) > 1:
        return "mixed"
    return next(iter(kinds), "unknown")


if __name__ == "__main__":
    print(route(" ".join(sys.argv[1:]) if len(sys.argv) > 1 else sys.stdin.read()))
