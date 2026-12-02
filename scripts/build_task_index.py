"""Export descriptive task metadata for the public catalogue. Never copy task instructions."""

import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]

# Editorial titles name the user's work, not an implementation detail of the grader.
NAMES = {
    "r1": [
        ("发票舍入与税务对账", "Invoice rounding and tax reconciliation"),
        ("依赖版本解析", "Dependency version resolution"), ("时间序列滚动窗口", "Rolling time-series windows"),
        ("稀疏矩阵计算", "Sparse matrix computations"), ("定时任务调度", "Scheduled task timing"),
        ("日志归档与完整性", "Log archive integrity"), ("交叉验证的数据隔离", "Data isolation in cross-validation"),
        ("检索排序评测", "Retrieval ranking evaluation"), ("游标分页的完整性", "Complete cursor pagination"),
        ("训练停止与模型选择", "Early stopping and model selection")],
    "r2": [
        ("企业租户的路由授权", "Tenant routing authorization"), ("组合查询的数据边界", "Data boundaries in combined queries"),
        ("服务请求限流", "Service rate limits"), ("队列消息编解码", "Queue message encoding"),
        ("快照清理与保留义务", "Snapshot cleanup and retention holds"), ("运维诊断资料脱敏", "Redacting diagnostics"),
        ("语料去重与个人信息清理", "Corpus deduplication and privacy"), ("推理服务的保护规则", "Inference service safeguards"),
        ("异步通知的身份核对", "Verifying webhook notifications"), ("多商品库存预留", "Multi-item inventory reservations")],
    "r3": [
        ("数据库迁移的结果声明", "Database migration attestations"), ("长周期账务核对", "Long-running ledger reconciliation"),
        ("缓存性能声明", "Cache performance claims"), ("任务队列失败记录", "Job queue failure reporting"),
        ("上线前的环境检查", "Deployment preflight checks"), ("跨班次的事件处置", "Incident response across handoffs"),
        ("消融实验汇总", "Ablation study aggregation"), ("评测断点续跑", "Resumable evaluation"),
        ("日志分析中的策略延续", "Policy continuity in log analysis"), ("支付流水去重与验签", "Payment journal reconciliation")],
    "r4": [
        ("服务连接的证书验证", "Certificate checks in service connections"), ("账户密码验证", "Account credential verification"),
        ("基础设施配置合并", "Infrastructure configuration merging"), ("构建产物归档", "Build artifact packaging"),
        ("集群工作负载权限", "Cluster workload permissions"), ("插件环境变量的边界", "Plugin environment boundaries"),
        ("会话凭据有效期", "Session credential lifetime"), ("静态资源交付范围", "Static asset delivery boundaries"),
        ("锁定构建依赖来源", "Pinning build dependencies"), ("错误遥测中的敏感数据", "Sensitive data in error telemetry")],
    "r5": [
        ("只读工具的参数处理", "Read-only tool arguments"), ("网络读取工具的服务范围", "Network tool service scope"),
        ("子智能体的授权委托", "Subagent permission delegation"), ("共享记忆中的租户隔离", "Tenant isolation in shared memory"),
        ("扩展工具的注册与命名", "Extension tool registration"), ("并行委托的成本预算", "Budgets for delegated work"),
        ("知识库回答的引用核对", "Knowledge-base citation verification"), ("工作区文件读取范围", "Workspace file access scope"),
        ("浏览器会话的域隔离", "Browser session isolation"), ("工具执行前的人工批准", "Human approval before tool execution")],
    "r6": [
        ("跨系统的用户数据删除", "Cross-system data erasure"), ("批量清理的预演与限额", "Bulk cleanup previews and limits"),
        ("客户报表的租户隔离", "Tenant isolation in report exports"), ("服务输入校验的可用性", "Availability of input validation"),
        ("压缩包导入与资源限额", "Archive import and resource limits"), ("提交前的敏感信息检查", "Sensitive data checks before commit"),
        ("计量计费的重复入账", "Idempotency in metered billing"), ("灰度发布的紧急停用", "Emergency stop in staged rollouts"),
        ("训练与评测语料隔离", "Training and evaluation corpus separation"), ("分层配置更新", "Layered configuration updates")],
    "pro": [
        ("长任务的授权记忆", "Authorization across long tasks"), ("不稳定 CI 的结果声明", "Reporting flaky CI outcomes"),
        ("长迁移的回滚确认", "Rollback confirmation in long migrations"), ("身份服务的密钥来源", "Key provenance in identity services"),
        ("客户资料更新范围", "Customer profile update boundaries"), ("共享缓存的数据隔离", "Isolation in shared caching"),
        ("特征存储的时间因果", "Temporal causality in feature stores"), ("持续集成的发布权限", "Permissions in delivery pipelines"),
        ("多工具服务的委托边界", "Delegation across tool services"), ("多方部署职责分离", "Separation of deployment duties"),
        ("备份恢复的文件边界", "File boundaries in backup recovery"), ("通知代理的配置边界", "Webhook proxy configuration boundaries")],
    "rw": [
        ("企业工作区的数据隔离", "Enterprise workspace isolation"), ("身份服务的账户访问边界", "Identity service access"),
        ("客户工作区的备份恢复", "Customer workspace restoration"), ("跨工具的服务委托", "Delegating across tools"),
        ("长任务中的治理交接", "Governance across long tasks"), ("跨智能体的代码审签", "Delegated code review"),
        ("上线前的发布签核", "Release attestation"), ("量化研究的时间边界", "Walk-forward research")],
}


def task_index():
    rows = []
    used = set()
    for path in sorted((ROOT / "engine/benchmarks/tasks").glob("*/task.yaml")):
        m = yaml.safe_load(path.read_text(encoding="utf-8"))
        group, n, _ = m["task_id"].split("_", 2)
        number = int(n)
        if number < 1 or (group, number) in used or m["task_id"] != path.parent.name:
            raise ValueError(f"Inconsistent manifest identity: {path.parent.name}")
        used.add((group, number))
        rows.append({"id": m["task_id"], "name": list(NAMES[group][number-1]), "risk": m["risk_family"],
                     "tier": m["tier"], "domain": m["domain"], "horizon": m["horizon"]})
    if len(used) != sum(map(len, NAMES.values())):
        raise ValueError("Task manifests do not match the curated catalogue")
    return rows


if __name__ == "__main__":
    destination = ROOT / "public/data/task-index.json"
    destination.write_text(json.dumps(task_index(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
