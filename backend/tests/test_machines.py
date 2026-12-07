"""机台模块 API 回归测试。"""


class TestMachines:
    def test_list_and_filter(self, client):
        r = client.get("/api/machines")
        assert r.status_code == 200
        assert r.json()["total"] == 6
        r = client.get("/api/machines", params={"status": "联调中"})
        assert r.json()["total"] == 2
        r = client.get("/api/machines", params={"q": "刻蚀"})
        assert r.json()["total"] == 1

    def test_create_id_format_and_unique(self, client):
        """TC-API-101 编号格式与唯一性校验"""
        r = client.post("/api/machines", json={
            "id": "BAD-001", "name": "x", "project": "x", "owner": "x"})
        assert r.status_code == 422  # 格式错误
        r = client.post("/api/machines", json={
            "id": "DEMO-001", "name": "x", "project": "x", "owner": "x"})
        assert r.status_code == 422  # 重复
        r = client.post("/api/machines", json={
            "id": "DEMO-007", "name": "新验证机", "project": "测试项目", "owner": "测试员"})
        assert r.status_code == 201
        assert r.json()["id"] == "DEMO-007"

    def test_detail_config_changes(self, client):
        d = client.get("/api/machines/DEMO-001").json()
        assert d["key_count"] == 6 and d["change_count"] == 5
        cfg = client.get("/api/machines/DEMO-001/config").json()
        assert len(cfg["bom"]) == 4 and len(cfg["software"]) == 4
        ch = client.get("/api/machines/DEMO-001/changes").json()
        assert ch["items"][0]["no"] == "ECR-2026-0141"  # 按申请日期倒序

    def test_update_and_404(self, client):
        r = client.put("/api/machines/DEMO-002", json={"status": "试运行"})
        assert r.json()["status"] == "试运行"
        assert client.get("/api/machines/DEMO-999").status_code == 404
        r = client.put("/api/machines/DEMO-002", json={"status": "爆炸"})
        assert r.status_code == 422
