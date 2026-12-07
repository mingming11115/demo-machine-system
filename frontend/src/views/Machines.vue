<template>
  <div>
    <div class="page-head">
      <div>
        <div class="page-title">DEMO 机台</div>
        <div class="page-desc">厂内研发原理机的建档、状态与配置入口</div>
      </div>
      <div class="page-actions">
        <button class="btn btn-primary" @click="openForm()">+ 新建机台档案</button>
      </div>
    </div>
    <div class="card">
      <div class="card-head" style="gap:10px">
        <input v-model="q" class="input" style="width:240px" placeholder="搜索编号 / 名称 / 负责人" aria-label="搜索机台" @input="load">
        <select v-model="status" class="select" aria-label="状态筛选" @change="load">
          <option v-for="s in ['全部','在研','联调中','试运行','已转产','停用']" :key="s">{{ s }}</option>
        </select>
        <div class="extra"><span style="font-size:12.5px;color:var(--ink-3)">共 {{ total }} 台</span></div>
      </div>
      <div class="tbl-wrap">
        <table class="tbl">
          <thead><tr><th>机台编号</th><th>机台名称</th><th>所属项目</th><th>负责人</th><th>位置</th><th>状态</th><th>建档日期</th></tr></thead>
          <tbody>
            <tr v-for="m in items" :key="m.id" class="clickable" @click="$router.push(`/machine/${m.id}`)">
              <td class="num strong">{{ m.id }}</td>
              <td class="strong">{{ m.name }}</td>
              <td>{{ m.project }}</td>
              <td>{{ m.owner }}</td>
              <td style="color:var(--ink-2)">{{ m.location }}</td>
              <td><Pill :text="m.status" kind="machine" /></td>
              <td class="num">{{ m.created }}</td>
            </tr>
            <tr v-if="!items.length"><td colspan="7"><div class="empty">没有符合条件的机台</div></td></tr>
          </tbody>
        </table>
      </div>
    </div>

    <Modal v-if="showForm" :title="editing ? '编辑机台基本信息' : '新建机台档案'" @close="showForm = false">
      <div class="form-grid">
        <div class="field"><label>机台编号 <span class="req">*</span></label>
          <input v-model.trim="form.id" class="input mono" :disabled="!!editing" placeholder="DEMO-007"></div>
        <div class="field"><label>机台名称 <span class="req">*</span></label>
          <input v-model.trim="form.name" class="input"></div>
        <div class="field"><label>所属项目 <span class="req">*</span></label>
          <input v-model.trim="form.project" class="input"></div>
        <div class="field"><label>负责人 <span class="req">*</span></label>
          <input v-model.trim="form.owner" class="input"></div>
        <div class="field"><label>所在位置</label>
          <input v-model.trim="form.location" class="input" placeholder="研发X区 · 房间号"></div>
        <div class="field"><label>状态</label>
          <select v-model="form.status" class="select">
            <option v-for="s in ['在研','联调中','试运行','已转产','停用']" :key="s">{{ s }}</option>
          </select></div>
        <div class="field full"><label>机台说明</label>
          <textarea v-model.trim="form.description" class="textarea"></textarea></div>
      </div>
      <template #foot>
        <button class="btn btn-ghost" @click="showForm = false">取消</button>
        <button class="btn btn-primary" @click="save">{{ editing ? "保存" : "创建档案" }}</button>
      </template>
    </Modal>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref, watch } from "vue";
import { useRoute } from "vue-router";
import { api } from "../api.js";
import { toast } from "../store.js";
import Pill from "../components/Pill.vue";
import Modal from "../components/Modal.vue";

const route = useRoute();
const items = ref([]);
const total = ref(0);
const q = ref(String(route.query.q || ""));
const status = ref("全部");
const showForm = ref(false);
const editing = ref(null);
const form = reactive({ id: "", name: "", project: "", owner: "", status: "在研", location: "", description: "" });

async function load() {
  try {
    const d = await api.get(`/machines?q=${encodeURIComponent(q.value)}&status=${encodeURIComponent(status.value)}`);
    items.value = d.items; total.value = d.total;
  } catch (e) { toast(e.message); }
}

function openForm(m) {
  editing.value = m || null;
  Object.assign(form, m
    ? { id: m.id, name: m.name, project: m.project, owner: m.owner, status: m.status, location: m.location, description: m.desc }
    : { id: "", name: "", project: "", owner: "", status: "在研", location: "", description: "" });
  showForm.value = true;
}

async function save() {
  if (!form.name || !form.project || !form.owner) { toast("请填写机台名称、所属项目与负责人"); return; }
  try {
    if (editing.value) {
      await api.put(`/machines/${form.id}`, { name: form.name, project: form.project, owner: form.owner, status: form.status, location: form.location, description: form.description });
      toast("机台信息已更新");
    } else {
      await api.post("/machines", { ...form });
      toast(`机台 ${form.id} 已建档`);
    }
    showForm.value = false;
    load();
  } catch (e) { toast(e.message); }
}

watch(() => route.query.q, v => { q.value = String(v || ""); load(); });
onMounted(load);

defineExpose({ openForm });  // 供机台详情复用编辑弹窗逻辑（通过路由返回本页时不使用）
</script>
