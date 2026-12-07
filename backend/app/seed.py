"""种子数据：与已确认原型一致的演示数据。幂等——已有数据时跳过。"""
from .database import SessionLocal, engine, Base
from .models import (
    BomItem, Change, ChangeNode, FlowTemplate, Machine, Material, Role, RolePerm,
    SoftwareVersion,
)

PERM_MODULES = ["机台基本信息", "配置（BOM/版本）", "变更发起", "变更审批", "实施确认", "研发物料库", "系统设置"]

MACHINES = [
    ("DEMO-001", "等离子刻蚀原理验证机", "先进刻蚀工艺研发", "张铭远", "联调中", "研发一区 · 洁净间A-102", "2025-03-18",
     "用于验证新型电感耦合等离子体源结构的研发原理机，支撑 7nm 以下节点刻蚀工艺开发。"),
    ("DEMO-002", "薄膜沉积验证平台（PVD）", "金属化工艺项目", "李慕华", "在研", "研发一区 · 洁净间A-105", "2025-06-02",
     "磁控溅射原理验证平台，验证高均匀性靶材磁场设计与挡板机构。"),
    ("DEMO-003", "晶圆传输机械手试验台", "自动化子系统项目", "王梓豪", "试运行", "研发二区 · 实验室B-201", "2024-11-20",
     "双臂真空机械手动力学与轨迹规划验证平台，含真空环境模拟腔体。"),
    ("DEMO-004", "光学检测原理机", "AOI检测算法验证", "陈思齐", "联调中", "研发二区 · 光学实验室B-305", "2025-08-11",
     "明场/暗场复合照明缺陷检测原理机，用于 AI 缺陷分类算法的硬件在环验证。"),
    ("DEMO-005", "湿法清洗试验机", "清洗工艺优化", "刘奕辰", "停用", "研发一区 · 化学品间A-110", "2024-05-30",
     "单片式兆声清洗原理机，已完成阶段验证任务，等待拆解再利用评审。"),
    ("DEMO-006", "快速退火验证机（RTA）", "热处理工艺研发", "赵明轩", "在研", "研发三区 · 工艺实验室C-102", "2026-01-15",
     "基于卤素灯阵列的快速热退火原理机，验证毫秒级退火温度均匀性控制。"),
]

# (machine_id, group, [(pn,name,spec,vendor,qty,is_key,rev)])
BOMS = {
    "DEMO-001": [
        ("工艺模块", [
            ("RD-V-2041", "ICP射频电源 13.56MHz/3kW", "AE Paramount 3013", "Advanced Energy", 1, True, "C"),
            ("RD-V-2042", "射频自动匹配器", "AE Navio 13.56MHz", "Advanced Energy", 1, True, "B"),
            ("RD-M-1188", "静电吸盘 ESC 300mm", "双极型 / He背吹", "自研", 1, True, "A"),
            ("RD-S-3021", "MFC 质量流量控制器", "Ar 0-500sccm ±0.8%", "Horiba", 4, False, "B"),
        ]),
        ("真空系统", [
            ("RD-V-1090", "涡轮分子泵 2200L/s", "Edwards STP-iXA2206", "Edwards", 1, True, "A"),
            ("RD-V-1095", "干式真空泵", "Edwards iXL120N", "Edwards", 1, False, "A"),
            ("RD-S-3033", "电容薄膜规 CDG", "10Torr / 0.15%精度", "MKS", 2, False, "A"),
        ]),
        ("运动与传输", [
            ("RD-M-1203", "真空机械手（单臂）", "R-θ 两轴 / 300mm", "自研", 1, True, "B"),
            ("RD-E-4110", "伺服驱动器", "EtherCAT 400W", "汇川", 2, False, "C"),
        ]),
        ("电控系统", [
            ("RD-E-4201", "PLC 控制器 CX5140", "Beckhoff TwinCAT3", "Beckhoff", 1, True, "A"),
            ("RD-E-4210", "EtherCAT IO 模块组", "EL系列 ×12", "Beckhoff", 1, False, "A"),
        ]),
    ],
    "DEMO-003": [
        ("运动与传输", [
            ("RD-M-1301", "双臂真空机械手", "Dual-Arm / R-θ-Z 四轴", "自研", 1, True, "B"),
            ("RD-E-4115", "力矩电机（直驱）", "外转子 3.2Nm", "自研", 4, True, "A"),
            ("RD-E-4120", "绝对值编码器 23bit", "BISS-C 接口", "多摩川", 4, False, "A"),
        ]),
        ("电控系统", [
            ("RD-E-4202", "运动控制器 CX9240", "Beckhoff TwinCAT3 NC", "Beckhoff", 1, True, "A"),
            ("RD-E-4215", "安全PLC模块", "EL6910 TwinSAFE", "Beckhoff", 1, False, "A"),
        ]),
    ],
}

# (machine_id, [(name,type,version,updated,owner,note)])
SOFTWARE = {
    "DEMO-001": [
        ("上位机控制软件", "软件", "V2.4.1", "2026-10-28", "软件组 · 何一凡", "新增配方权限分级"),
        ("PLC 控制程序", "PLC", "V1.8.3", "2026-09-15", "电控组 · 王梓豪", "互锁逻辑完善"),
        ("机械手固件", "固件", "FW3.2.0", "2026-07-02", "运动组", "—"),
        ("工艺配方库", "配方", "R2026.11", "2026-11-10", "工艺组", "刻蚀菜谱 47 条"),
    ],
    "DEMO-003": [
        ("运动控制算法包", "软件", "V3.1.0", "2026-10-12", "运动组 · 王梓豪", "S曲线加减速优化"),
        ("PLC 控制程序", "PLC", "V2.2.5", "2026-10-12", "电控组", "—"),
        ("机械手固件", "固件", "FW4.0.2", "2026-11-05", "运动组", "力控柔顺模式"),
    ],
}

MATERIALS = [
    ("RD-V-2041", "ICP射频电源 13.56MHz/3kW", "真空件", "AE Paramount 3013", "Advanced Energy", "在库", 1),
    ("RD-V-2042", "射频自动匹配器", "真空件", "AE Navio 13.56MHz", "Advanced Energy", "在库", 1),
    ("RD-V-1090", "涡轮分子泵 2200L/s", "真空件", "STP-iXA2206", "Edwards", "装机", 0),
    ("RD-V-1095", "干式真空泵", "真空件", "iXL120N", "Edwards", "装机", 0),
    ("RD-M-1188", "静电吸盘 ESC 300mm", "机械件", "双极型 / He背吹", "自研", "装机", 0),
    ("RD-M-1203", "真空机械手（单臂）", "机械件", "R-θ 两轴 / 300mm", "自研", "装机", 0),
    ("RD-M-1301", "双臂真空机械手", "机械件", "Dual-Arm / 四轴", "自研", "装机", 0),
    ("RD-E-4201", "PLC 控制器 CX5140", "电气件", "Beckhoff TwinCAT3", "Beckhoff", "装机", 0),
    ("RD-E-4110", "伺服驱动器 400W", "电气件", "EtherCAT 接口", "汇川", "在库", 3),
    ("RD-S-3021", "MFC 质量流量控制器 200sccm", "传感器", "Horiba SEC-Z512", "Horiba", "装机", 4),
    ("RD-S-3033", "电容薄膜规 CDG", "传感器", "10Torr / 0.15%", "MKS", "在库", 2),
    ("RD-SW-5010", "TwinCAT3 NC PTP 授权", "软件授权", "TC1200 点数授权", "Beckhoff", "在库", 2),
    ("RD-C-6010", "O型密封圈（全氟醚）", "耗材", "AS568-357 FFKM", "杜邦", "在库", 24),
]

# (no,title,machine,type,reason,items,sw,status,applicant,created,planned,actual,result,nodes)
# nodes: [(node, assignee, state, time, comment)]
CHANGES = [
    dict(no="ECR-2026-0147", title="射频电源由 AE Paramount 更换为 Comet 方案", machine="DEMO-001",
         type="物料替换",
         reason="现有 AE 电源交期延长至 26 周，且维护成本高；Comet 同规格方案已通过实验室对比测试，匹配精度满足工艺窗口。",
         items=[dict(pn="RD-V-2041", name="ICP射频电源 13.56MHz/3kW",
                     before="AE Paramount 3013 / Rev.C", after="Comet Cito Plus 1330 / Rev.A")],
         sw=None, status="审批中", applicant="张铭远", created="2026-11-20",
         planned=None, actual=None, result=None,
         nodes=[("发起申请", "张铭远 · 研发工程师", "done", "2026-11-20 09:42", "附对比测试报告《TR-2026-088》"),
                ("研发负责人审批", "周明远 · 研发负责人", "current", "", ""),
                ("工艺/质量会签", "工艺组 + 质量部", "todo", "", ""),
                ("变更委员会核准", "技术委员会", "todo", "", ""),
                ("实施后验证确认", "申请人 + 质量部", "todo", "", "")]),
    dict(no="ECR-2026-0141", title="上位机软件 V2.5.0 版本发布（DEMO-001）", machine="DEMO-001",
         type="软件升级",
         reason="发布 V2.5.0：新增 AI 工艺参数推荐模块（Beta）、修复 3 个通讯中断缺陷，配方管理界面重构。",
         items=[], sw=dict(name="上位机控制软件", before="V2.4.1", after="V2.5.0"),
         status="草稿", applicant="何一凡", created="2026-11-25",
         planned=None, actual=None, result=None,
         nodes=[("发起申请", "何一凡 · 软件工程师", "todo", "", ""),
                ("研发负责人审批", "周明远 · 研发负责人", "todo", "", ""),
                ("测试验证会签", "测试组", "todo", "", ""),
                ("实施后验证确认", "申请人", "todo", "", "")]),
    dict(no="ECR-2026-0139", title="机械手固件升级至 FW4.0.2（力控柔顺模式）", machine="DEMO-003",
         type="软件升级",
         reason="为解决薄片晶圆传输抖动问题，运动组发布固件 FW4.0.2，增加力控柔顺模式并完成 2000 次循环测试。",
         items=[], sw=dict(name="机械手固件", before="FW4.0.0", after="FW4.0.2"),
         status="待实施", applicant="王梓豪", created="2026-11-10",
         planned="2026-11-28", actual=None, result=None,
         nodes=[("发起申请", "王梓豪 · 研发工程师", "done", "2026-11-10 14:05", ""),
                ("研发负责人审批", "周明远 · 研发负责人", "done", "2026-11-11 10:22", "同意，注意升级窗口避开客户演示。"),
                ("测试验证会签", "测试组 · 孙立新", "done", "2026-11-12 16:40", "2000 次循环测试数据复核通过。"),
                ("变更委员会核准", "技术委员会", "done", "2026-11-14 11:00", "核准实施。"),
                ("实施后验证确认", "王梓豪", "current", "", "")]),
    dict(no="ECR-2026-0131", title="MFC 量程由 500sccm 调整为 200sccm（Ar 回路）", machine="DEMO-001",
         type="物料替换",
         reason="现有工艺 Ar 流量实际使用区间 20–120sccm，500sccm 量程 MFC 在低流量段控制精度不足，更换为 200sccm 量程型号。",
         items=[dict(pn="RD-S-3021", name="MFC 质量流量控制器",
                     before="Horiba SEC-Z512 / 500sccm", after="Horiba SEC-Z512 / 200sccm")],
         sw=None, status="已实施", applicant="张铭远", created="2026-10-08",
         planned="2026-10-15", actual="2026-10-18",
         result="低流量段控制偏差由 ±2.1% 改善至 ±0.6%，刻蚀均匀性复测达标。",
         nodes=[("发起申请", "张铭远 · 研发工程师", "done", "2026-10-08 11:20", ""),
                ("研发负责人审批", "周明远 · 研发负责人", "done", "2026-10-09 09:15", ""),
                ("工艺/质量会签", "工艺组 + 质量部", "done", "2026-10-10 15:33", "工艺窗口确认无影响。"),
                ("变更委员会核准", "技术委员会", "done", "2026-10-13 10:00", ""),
                ("实施后验证确认", "张铭远 + 质量部", "done", "2026-10-20 17:02",
                 "更换后低流量段控制偏差由 ±2.1% 改善至 ±0.6%，验证通过。")]),
    dict(no="ECR-2026-0125", title="涡轮分子泵更换为国产替代型号", machine="DEMO-001",
         type="物料替换",
         reason="为降低备件成本，拟将 Edwards STP-iXA2206 替换为国产同抽速型号。",
         items=[dict(pn="RD-V-1090", name="涡轮分子泵 2200L/s",
                     before="Edwards STP-iXA2206", after="国产替代型号（待选型）")],
         sw=None, status="已驳回", applicant="刘奕辰", created="2026-09-14",
         planned=None, actual=None, result=None,
         nodes=[("发起申请", "刘奕辰 · 研发工程师", "done", "2026-09-14 10:08", ""),
                ("研发负责人审批", "周明远 · 研发负责人", "rejected", "2026-09-15 14:30",
                 "替代型号未完成可靠性摸底测试，极限真空与振动数据缺失，暂不同意。补齐测试数据后重新申请。"),
                ("工艺/质量会签", "工艺组 + 质量部", "todo", "", ""),
                ("变更委员会核准", "技术委员会", "todo", "", ""),
                ("实施后验证确认", "申请人 + 质量部", "todo", "", "")]),
    dict(no="ECR-2026-0118", title="PLC 程序 V1.8.3 发布：完善互锁逻辑", machine="DEMO-001",
         type="软件升级",
         reason="修复腔体门互锁在异常断电场景下的时序缺陷（缺陷单 BUG-2026-0204），同步优化真空破空前互锁判断。",
         items=[], sw=dict(name="PLC 控制程序", before="V1.8.1", after="V1.8.3"),
         status="已实施", applicant="王梓豪", created="2026-08-28",
         planned="2026-09-05", actual="2026-09-06", result="互锁时序缺陷消除，50 次异常断电复测全部通过。",
         nodes=[("发起申请", "王梓豪 · 电控工程师", "done", "2026-08-28 16:11", ""),
                ("研发负责人审批", "周明远 · 研发负责人", "done", "2026-08-29 09:40", "安全相关变更，优先处理。"),
                ("测试验证会签", "测试组", "done", "2026-09-02 14:20", ""),
                ("实施后验证确认", "王梓豪", "done", "2026-09-15 11:30", "升级完成，断电场景 50 次复测全部通过。")]),
]

ROLES = [
    ("admin", "系统管理员", "系统配置、用户与角色、流程模板维护", 2, [2, 2, 2, 2, 2, 2, 2]),
    ("leader", "研发负责人", "机台建档、配置维护、变更审批（第一节点）", 4, [2, 2, 1, 2, 2, 2, 0]),
    ("engineer", "研发工程师", "查看机台与物料、发起变更申请、实施确认", 18, [1, 1, 2, 0, 1, 1, 0]),
    ("qa", "工艺/质量审批", "变更会签、实施结果复核", 5, [1, 1, 0, 2, 2, 1, 0]),
    ("viewer", "只读访客", "查看机台、配置与变更记录（脱敏）", 9, [1, 1, 0, 0, 0, 1, 0]),
]

FLOW_TEMPLATES = [
    ("std", "标准变更流程", "物料替换 / BOM 变更", True,
     ["发起申请", "研发负责人审批", "工艺/质量会签", "变更委员会核准", "实施后验证确认"]),
    ("sw", "软件版本发布流程", "软件升级 / PLC / 固件", True,
     ["发起申请", "研发负责人审批", "测试验证会签", "实施后验证确认"]),
    ("urgent", "紧急变更流程", "停线/安全类紧急变更", False,
     ["发起申请", "研发负责人审批", "变更委员会核准（事后备案）", "实施后验证确认"]),
]


def seed(db=None):
    own = db is None
    db = db or SessionLocal()
    try:
        if db.query(Machine).count() > 0:
            return False
        for mid, name, project, owner, status, loc, created, desc in MACHINES:
            db.add(Machine(id=mid, name=name, project=project, owner=owner,
                           status=status, location=loc, description=desc, created=created))
        for mid, groups in BOMS.items():
            for gname, items in groups:
                for pn, name, spec, vendor, qty, key, rev in items:
                    db.add(BomItem(machine_id=mid, group_name=gname, pn=pn, name=name,
                                   spec=spec, vendor=vendor, qty=qty, is_key=key, rev=rev))
        for mid, sws in SOFTWARE.items():
            for name, typ, ver, upd, owner, note in sws:
                db.add(SoftwareVersion(machine_id=mid, name=name, type=typ, version=ver,
                                       updated=upd, owner=owner, note=note))
        for pn, name, cat, spec, vendor, status, stock in MATERIALS:
            db.add(Material(pn=pn, name=name, cat=cat, spec=spec, vendor=vendor,
                            status=status, stock=stock))
        for c in CHANGES:
            ch = Change(no=c["no"], title=c["title"], machine_id=c["machine"], type=c["type"],
                        reason=c["reason"], payload={"items": c["items"], "sw": c["sw"]},
                        status=c["status"], applicant=c["applicant"], created=c["created"],
                        planned_date=c["planned"], actual_date=c["actual"], impl_result=c["result"])
            for i, (node, assignee, state, time_, comment) in enumerate(c["nodes"]):
                ch.nodes.append(ChangeNode(seq=i, node=node, assignee=assignee,
                                           state=state, time=time_, comment=comment))
            db.add(ch)
        for rid, name, desc, users, perms in ROLES:
            db.add(Role(id=rid, name=name, description=desc, users=users))
            for module, lv in zip(PERM_MODULES, perms):
                db.add(RolePerm(role_id=rid, module=module, level=lv))
        for fid, name, scope, enabled, nodes in FLOW_TEMPLATES:
            db.add(FlowTemplate(id=fid, name=name, scope=scope, enabled=enabled, nodes=nodes))
        db.commit()
        return True
    finally:
        if own:
            db.close()


if __name__ == "__main__":
    Base.metadata.create_all(engine)
    print("seeded" if seed() else "already seeded, skipped")
