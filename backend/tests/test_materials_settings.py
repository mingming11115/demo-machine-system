"""物料库与系统设置回归测试。"""


class TestMaterials:
    def test_list_filter_search(self, client):
        assert client.get("/api/materials").json()["total"] == 13
        r = client.get("/api/materials", params={"cat": "真空件"})
        assert r.json()["total"] == 4
        r = client.get("/api/materials", params={"q": "射频"})
        assert r.json()["total"] == 2
        cats = client.get("/api/materials/categories").json()
        assert cats["counts"]["真空件"] == 4

    def test_create_unique(self, client):
        """TC-API-102 料号唯一"""
        r = client.post("/api/materials", json={"pn": "RD-V-2041", "name": "x", "cat": "真空件"})
        assert r.status_code == 422
        r = client.post("/api/materials", json={
            "pn": "RD-E-4999", "name": "测试物料", "cat": "电气件", "stock": 5})
        assert r.status_code == 201
        assert r.json()["status"] == "在库"

    def test_detail_reverse_lookup(self, client):
        """TC-API-102b 物料详情反查装机机台与相关变更"""
        d = client.get("/api/materials/RD-V-2041").json()
        assert any(u["machine_id"] == "DEMO-001" for u in d["used_by"])
        assert any(c["no"] == "ECR-2026-0147" for c in d["changes"])
        assert client.get("/api/materials/RD-X-0000").status_code == 404


class TestSettings:
    def test_roles_and_perm_cycle(self, client):
        """TC-API-104 权限矩阵三级修改可持久"""
        data = client.get("/api/settings/roles").json()
        assert len(data["roles"]) == 5 and len(data["modules"]) == 7
        r = client.put("/api/settings/perms",
                       json={"role_id": "viewer", "module": "变更发起", "level": 2})
        assert r.status_code == 200
        data = client.get("/api/settings/roles").json()
        viewer = next(x for x in data["roles"] if x["id"] == "viewer")
        assert viewer["perms"][data["modules"].index("变更发起")] == 2
        r = client.put("/api/settings/perms",
                       json={"role_id": "viewer", "module": "不存在的模块", "level": 1})
        assert r.status_code == 422

    def test_flow_nodes_edit_and_toggle(self, client):
        flows = client.get("/api/settings/flows").json()["items"]
        assert len(flows) == 3
        # 添加节点（插入末节点之前）
        r = client.post("/api/settings/flows/std/nodes", json={"name": "安全委员会审批"})
        assert r.status_code == 201
        nodes = r.json()["nodes"]
        assert nodes[-2] == "安全委员会审批" and len(nodes) == 6
        # 删除该节点
        r = client.delete("/api/settings/flows/std/nodes/4")
        assert r.status_code == 200 and len(r.json()["nodes"]) == 5
        # 首末节点不可删
        assert client.delete("/api/settings/flows/std/nodes/0").status_code == 422
        assert client.delete("/api/settings/flows/std/nodes/4").status_code == 422
        # 启停
        r = client.post("/api/settings/flows/urgent/toggle", json={"enabled": True})
        assert r.json()["enabled"] is True


class TestDashboard:
    def test_aggregation(self, client):
        d = client.get("/api/dashboard").json()
        assert d["machine_total"] == 6
        assert d["pending_approval"] == 1
        assert d["pending_implement"] == 1
        assert d["material_total"] == 13
        assert len(d["recent_changes"]) == 5
