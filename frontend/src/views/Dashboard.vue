<template>
  <div>
    <div class="page-head">
      <div>
        <div class="page-title">工作台</div>
        <div class="page-desc">DEMO 机台研发资产与变更活动的实时概览</div>
      </div>
      <div class="page-actions">
        <button class="btn btn-primary" @click="showChange = true">+ 发起研发变更</button>
      </div>
    </div>

    <div class="stat-grid" v-if="d">
      <div class="stat-card" @click="$router.push('/machines')">
        <div class="stat-label">在管 DEMO 机台</div>
        <div class="stat-num">{{ d.machine_total }}</div>
        <div class="stat-foot">联调中 {{ d.machine_by_status["联调中"] || 0 }} · 在研 {{ d.machine_by_status["在研"] || 0 }} · 试运行 {{ d.machine_by_status["试运行"] || 0 }}</div>
      </div>
      <div class="stat-card" @click="$router.push({ path: '/changes', query: { status: '审批中' } })">
        <div class="stat-label">待审批变更</div>
        <div class="stat-num accent">{{ d.pending_approval }}</div>
        <div class="stat-foot">需要研发负责人处理</div>
      </div>
      <div class="stat-card" @click="$router.push({ path: '/changes', query: { status: '待实施' } })">
        <div class="stat-label">待实施变更</div>
        <div class="stat-num">{{ d.pending_implement }}</div>
        <div class="stat-foot">已核准，等待现场实施</div>
      </div>
      <div class="stat-card" @click="$router.push('/materials')">
        <div class="stat-label">研发物料条目</div>
        <div class="stat-num">{{ d.material_total }}</div>
        <div class="stat-foot">关键件受控 · 与机台配置关联</div>
      </div>
    </div>

    <div class="dash-grid" v-if="d">
      <div class="card">
        <div class="card-head">
          <div class="card-title">最近变更动态</div>
          <div class="extra"><RouterLink class="btn btn-ghost btn-sm" to="/changes">查看全部</RouterLink></div>
        </div>
        <div class="mini-list">
          <div v-for="c in d.recent_changes" :key="c.no" class="mini-item" @click="$router.push(`/change/${c.no}`)">
            <div class="mini-main">
              <div class="mini-title">{{ c.title }}</div>
              <div class="mini-sub"><span class="mono">{{ c.no }}</span> · {{ c.machine }} · {{ c.type }} · {{ c.created }}</div>
            </div>
            <Pill :text="c.status" kind="change" />
          </div>
        </div>
      </div>
      <div class="card">
        <div class="card-head"><div class="card-title">我的待办</div></div>
        <div class="mini-list">
          <div v-if="!d.todo_approvals.length && !d.todo_implement.length" class="empty">暂无待办</div>
          <div v-for="c in d.todo_approvals" :key="c.no" class="mini-item" @click="$router.push(`/change/${c.no}`)">
            <div class="mini-main">
              <div class="mini-title">{{ c.title }}</div>
              <div class="mini-sub"><span class="mono">{{ c.no }}</span> · 申请人 {{ c.applicant }} · {{ c.created }}</div>
            </div>
            <span class="tag">待我审批</span>
          </div>
          <div v-for="c in d.todo_implement" :key="c.no" class="mini-item" @click="$router.push(`/change/${c.no}`)">
            <div class="mini-main">
              <div class="mini-title">{{ c.title }}</div>
              <div class="mini-sub"><span class="mono">{{ c.no }}</span> · 计划实施 {{ c.planned || "—" }}</div>
            </div>
            <span class="tag">待实施确认</span>
          </div>
        </div>
      </div>
    </div>

    <ChangeFormModal v-if="showChange" @close="showChange = false" @saved="load(); $emit('badge')" />
  </div>
</template>

<script setup>
import { onMounted, ref } from "vue";
import { api } from "../api.js";
import { toast } from "../store.js";
import Pill from "../components/Pill.vue";
import ChangeFormModal from "../components/ChangeFormModal.vue";

defineEmits(["badge"]);
const d = ref(null);
const showChange = ref(false);

async function load() {
  try { d.value = await api.get("/dashboard"); }
  catch (e) { toast(e.message); }
}
onMounted(load);
</script>
