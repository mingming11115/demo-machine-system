<template>
  <div>
    <div class="page-head">
      <div>
        <div class="page-title">研发变更管理</div>
        <div class="page-desc">物料与软件版本变更的申请、审批与实施闭环</div>
      </div>
      <div class="page-actions">
        <button class="btn btn-primary" @click="showChange = true">+ 发起研发变更</button>
      </div>
    </div>
    <div class="card">
      <div class="card-head" style="gap:10px;flex-wrap:wrap">
        <div class="seg">
          <button v-for="s in statuses" :key="s" class="seg-btn" :class="{ active: status === s }" @click="status = s; load()">{{ s }}</button>
        </div>
        <input v-model="q" class="input" style="width:220px" placeholder="搜索单号 / 标题 / 机台" aria-label="搜索变更单" @input="load">
        <div class="extra"><span style="font-size:12.5px;color:var(--ink-3)">共 {{ total }} 单</span></div>
      </div>
      <div class="tbl-wrap">
        <table class="tbl">
          <thead><tr><th>变更单号</th><th>变更标题</th><th>类型</th><th>关联机台</th><th>申请人</th><th>申请日期</th><th>当前节点</th><th>状态</th></tr></thead>
          <tbody>
            <tr v-for="c in items" :key="c.no" class="clickable" @click="$router.push(`/change/${c.no}`)">
              <td class="num strong">{{ c.no }}</td>
              <td style="max-width:320px"><span class="strong" style="display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">{{ c.title }}</span></td>
              <td>{{ c.type }}</td>
              <td class="num">{{ c.machine }}</td>
              <td>{{ c.applicant }}</td>
              <td class="num">{{ c.created }}</td>
              <td style="color:var(--ink-2)">{{ c.current_node || "—" }}</td>
              <td><Pill :text="c.status" kind="change" /></td>
            </tr>
            <tr v-if="!items.length"><td colspan="8"><div class="empty">没有符合条件的变更单</div></td></tr>
          </tbody>
        </table>
      </div>
    </div>

    <ChangeFormModal v-if="showChange" @close="showChange = false" @saved="load(); $emit('badge')" />
  </div>
</template>

<script setup>
import { onMounted, ref, watch } from "vue";
import { useRoute } from "vue-router";
import { api } from "../api.js";
import { toast } from "../store.js";
import Pill from "../components/Pill.vue";
import ChangeFormModal from "../components/ChangeFormModal.vue";

defineEmits(["badge"]);
const route = useRoute();
const statuses = ["全部", "草稿", "审批中", "待实施", "已实施", "已驳回"];
const status = ref(String(route.query.status || "全部"));
const q = ref(String(route.query.q || ""));
const items = ref([]);
const total = ref(0);
const showChange = ref(false);

async function load() {
  try {
    const d = await api.get(`/changes?q=${encodeURIComponent(q.value)}&status=${encodeURIComponent(status.value)}`);
    items.value = d.items; total.value = d.total;
  } catch (e) { toast(e.message); }
}

watch(() => [route.query.q, route.query.status], () => {
  q.value = String(route.query.q || "");
  status.value = String(route.query.status || "全部");
  load();
});
onMounted(load);
</script>
