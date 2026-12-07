<template>
  <div>
    <div class="page-head">
      <div>
        <div class="page-title">研发物料库</div>
        <div class="page-desc">研发用物料的统一台账，与机台配置（BOM）双向关联</div>
      </div>
      <div class="page-actions">
        <button class="btn btn-primary" @click="showForm = true">+ 新增物料</button>
      </div>
    </div>
    <div class="mat-layout">
      <div class="cat-tree">
        <div v-for="c in cats.items" :key="c" class="cat-item" :class="{ active: cat === c }" @click="cat = c; load()">
          {{ c }}<span class="cat-count">{{ cats.counts[c] ?? 0 }}</span>
        </div>
      </div>
      <div class="card">
        <div class="card-head" style="gap:10px">
          <input v-model="q" class="input" style="width:240px" placeholder="搜索料号 / 名称 / 规格" aria-label="搜索物料" @input="load">
          <div class="extra"><span style="font-size:12.5px;color:var(--ink-3)">共 {{ total }} 条</span></div>
        </div>
        <div class="tbl-wrap">
          <table class="tbl">
            <thead><tr><th>料号</th><th>物料名称</th><th>分类</th><th>规格型号</th><th>品牌/来源</th><th>库存</th><th>关联机台</th><th>状态</th></tr></thead>
            <tbody>
              <tr v-for="m in items" :key="m.pn" class="clickable" @click="openDetail(m.pn)">
                <td class="num strong">{{ m.pn }}</td>
                <td class="strong">{{ m.name }}</td>
                <td>{{ m.cat }}</td>
                <td style="color:var(--ink-2)">{{ m.spec }}</td>
                <td style="color:var(--ink-2)">{{ m.vendor }}</td>
                <td class="num">{{ m.stock }}</td>
                <td class="num">{{ m.machines }} 台</td>
                <td><Pill :text="m.status" kind="material" /></td>
              </tr>
              <tr v-if="!items.length"><td colspan="8"><div class="empty">没有符合条件的物料</div></td></tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <Drawer v-if="detail" @close="detail = null">
      <template #title>物料详情 · <span class="mono">{{ detail.pn }}</span></template>
      <div class="kv-grid">
        <div v-for="[k, v] in detailKv" :key="k">
          <div style="font-size:12px;color:var(--ink-3)">{{ k }}</div>
          <div style="font-size:13.5px;font-weight:500;margin-top:2px">{{ v }}</div>
        </div>
      </div>
      <div class="section-title mt20">装机机台（{{ detail.used_by.length }}）</div>
      <div v-if="detail.used_by.length" class="mini-list card">
        <div v-for="u in detail.used_by" :key="u.machine_id" class="mini-item" @click="detail = null; $router.push(`/machine/${u.machine_id}`)">
          <div class="mini-main">
            <div class="mini-title"><span class="mono">{{ u.machine_id }}</span></div>
            <div class="mini-sub">所属子系统：{{ u.group }}</div>
          </div>
        </div>
      </div>
      <div v-else class="empty" style="padding:20px">暂无装机机台</div>
      <div class="section-title mt20">相关变更（{{ detail.changes.length }}）</div>
      <div v-if="detail.changes.length" class="mini-list card">
        <div v-for="ch in detail.changes" :key="ch.no" class="mini-item" @click="detail = null; $router.push(`/change/${ch.no}`)">
          <div class="mini-main">
            <div class="mini-title">{{ ch.title }}</div>
            <div class="mini-sub"><span class="mono">{{ ch.no }}</span> · {{ ch.created }}</div>
          </div>
          <Pill :text="ch.status" kind="change" />
        </div>
      </div>
      <div v-else class="empty" style="padding:20px">暂无相关变更</div>
    </Drawer>

    <Modal v-if="showForm" title="新增研发物料" @close="showForm = false">
      <div class="form-grid">
        <div class="field"><label>料号 <span class="req">*</span></label><input v-model.trim="form.pn" class="input mono" placeholder="RD-X-XXXX"></div>
        <div class="field"><label>物料名称 <span class="req">*</span></label><input v-model.trim="form.name" class="input"></div>
        <div class="field"><label>分类</label>
          <select v-model="form.cat" class="select">
            <option v-for="c in cats.items.filter(x => x !== '全部')" :key="c">{{ c }}</option>
          </select></div>
        <div class="field"><label>品牌/来源</label><input v-model.trim="form.vendor" class="input" placeholder="品牌或「自研」"></div>
        <div class="field full"><label>规格型号</label><input v-model.trim="form.spec" class="input"></div>
        <div class="field"><label>初始库存</label><input v-model.number="form.stock" class="input mono" type="number" min="0"></div>
      </div>
      <template #foot>
        <button class="btn btn-ghost" @click="showForm = false">取消</button>
        <button class="btn btn-primary" @click="save">入库登记</button>
      </template>
    </Modal>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref, watch } from "vue";
import { useRoute } from "vue-router";
import { api } from "../api.js";
import { toast } from "../store.js";
import Pill from "../components/Pill.vue";
import Drawer from "../components/Drawer.vue";
import Modal from "../components/Modal.vue";

const route = useRoute();
const cats = ref({ items: ["全部"], counts: {} });
const cat = ref("全部");
const q = ref(String(route.query.q || ""));
const items = ref([]);
const total = ref(0);
const detail = ref(null);
const showForm = ref(false);
const form = reactive({ pn: "", name: "", cat: "真空件", vendor: "", spec: "", stock: 0 });

const detailKv = computed(() => detail.value ? [
  ["物料名称", detail.value.name], ["分类", detail.value.cat], ["规格型号", detail.value.spec],
  ["品牌/来源", detail.value.vendor], ["库存数量", detail.value.stock + " 件"], ["物料状态", detail.value.status],
] : []);

async function loadCats() { cats.value = await api.get("/materials/categories"); }
async function load() {
  try {
    const d = await api.get(`/materials?q=${encodeURIComponent(q.value)}&cat=${encodeURIComponent(cat.value)}`);
    items.value = d.items; total.value = d.total;
    loadCats();
  } catch (e) { toast(e.message); }
}
async function openDetail(pn) {
  try { detail.value = await api.get(`/materials/${pn}`); }
  catch (e) { toast(e.message); }
}
async function save() {
  if (!form.pn || !form.name) { toast("请填写料号与物料名称"); return; }
  try {
    await api.post("/materials", { ...form });
    showForm.value = false; toast(`物料 ${form.pn} 已入库登记`); load();
  } catch (e) { toast(e.message); }
}

watch(() => route.query.q, v => { q.value = String(v || ""); load(); });
onMounted(load);
</script>
