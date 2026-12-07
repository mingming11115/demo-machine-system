"""变更状态机回归测试。

TC-REG-001：原型阶段缺陷复现——逐级审批到末节点时状态曾停留在「审批中」，
导致实施确认入口永不出现。修复后到达末节点必须转「待实施」。
"""


def _walk_approvals(client, no, times):
    for _ in range(times):
        r = client.post(f"/api/changes/{no}/approve", json={})
        assert r.status_code == 200, r.text
    return r.json()


class TestChangeLifecycle:
    """ECR-2026-0147：5 节点标准流程，当前在第 2 节点（研发负责人审批）。"""

    def test_reg001_reach_last_node_becomes_pending_implement(self, client):
        """TC-REG-001 到达末节点必须转待实施（原型缺陷回归）"""
        data = _walk_approvals(client, "ECR-2026-0147", 3)  # 通过节点2/3/4 → 节点5(末)
        assert data["status"] == "待实施"
        assert data["implemented"]["planned"] is not None
        assert data["flow"][-1]["state"] == "current"

    def test_reg002_implement_syncs_config(self, client):
        """TC-REG-002 实施确认后配置基线同步：BOM Rev 进位"""
        _walk_approvals(client, "ECR-2026-0147", 3)
        r = client.post("/api/changes/ECR-2026-0147/implement",
                        json={"result": "更换完成，放电测试通过。"})
        assert r.status_code == 200
        data = r.json()
        assert data["status"] == "已实施"
        assert data["implemented"]["actual"] is not None
        assert data["flow"][-1]["state"] == "done"

        cfg = client.get("/api/machines/DEMO-001/config").json()
        rf = next(i for g in cfg["bom"] for i in g["items"] if i["pn"] == "RD-V-2041")
        assert rf["rev"] == "D"  # C → D
        assert rf["spec"] == "Comet Cito Plus 1330"

    def test_reg002b_implement_syncs_software_version(self, client):
        """TC-REG-002b 软件类实施确认后版本更新（用待实施的种子单 ECR-2026-0139）"""
        r = client.post("/api/changes/ECR-2026-0139/implement",
                        json={"result": "固件烧录完成，循环测试复测通过。"})
        assert r.status_code == 200
        assert r.json()["status"] == "已实施"
        cfg = client.get("/api/machines/DEMO-003/config").json()
        fw = next(s for s in cfg["software"] if s["name"] == "机械手固件")
        assert fw["ver"] == "FW4.0.2"

    def test_reg003_reject_is_terminal_and_requires_comment(self, client):
        """TC-REG-003 驳回必填意见且为终态"""
        r = client.post("/api/changes/ECR-2026-0147/reject", json={"comment": ""})
        assert r.status_code == 422
        r = client.post("/api/changes/ECR-2026-0147/reject",
                        json={"comment": "测试数据不足，驳回。"})
        assert r.status_code == 200
        data = r.json()
        assert data["status"] == "已驳回"
        assert data["flow"][1]["state"] == "rejected"
        # 终态后不可再审批
        r = client.post("/api/changes/ECR-2026-0147/approve", json={})
        assert r.status_code == 422

    def test_approve_guard_wrong_status(self, client):
        r = client.post("/api/changes/ECR-2026-0125/approve", json={})  # 已驳回
        assert r.status_code == 422
        r = client.post("/api/changes/ECR-2026-0131/implement",
                        json={"result": "x"})  # 已实施不可重复实施
        assert r.status_code == 422


class TestChangeCreate:
    def test_submit_flow_instantiation(self, client):
        """TC-API-103 直接提交：节点实例化，第1节点done、第2节点current"""
        r = client.post("/api/changes", json={
            "title": "测试变更单", "machine_id": "DEMO-002", "type": "软件升级",
            "reason": "回归测试构造", "sw": {"name": "上位机控制软件", "before": "V1.0", "after": "V1.1"},
            "submit": True})
        assert r.status_code == 201, r.text
        data = r.json()
        assert data["status"] == "审批中"
        assert data["no"].startswith("ECR-")
        assert data["flow"][0]["state"] == "done"
        assert data["flow"][1]["state"] == "current"
        assert len(data["flow"]) == 4  # 软件发布流程

    def test_draft_then_submit(self, client):
        r = client.post("/api/changes", json={
            "title": "草稿单", "machine_id": "DEMO-002", "type": "物料替换",
            "reason": "草稿测试",
            "items": [{"pn": "RD-E-4110", "name": "伺服驱动器", "before": "A", "after": "B"}],
            "submit": False})
        assert r.status_code == 201
        no = r.json()["no"]
        assert r.json()["status"] == "草稿"
        r = client.post(f"/api/changes/{no}/submit")
        assert r.status_code == 200
        assert r.json()["status"] == "审批中"

    def test_create_validation(self, client):
        r = client.post("/api/changes", json={
            "title": "缺物料", "machine_id": "DEMO-002", "type": "物料替换",
            "reason": "x", "items": [], "submit": True})
        assert r.status_code == 422
        r = client.post("/api/changes", json={
            "title": "机台不存在", "machine_id": "DEMO-999", "type": "物料替换",
            "reason": "x", "items": [{"pn": "RD-E-4110", "after": "B"}], "submit": True})
        assert r.status_code == 404
