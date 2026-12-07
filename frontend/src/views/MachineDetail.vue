<template>
  <div v-if="m">
    <div class="detail-head">
      <div class="detail-head-top">
        <button class="btn btn-ghost btn-sm" @click="$router.push('/machines')">← 返回列表</button>
        <span class="mono" style="color:var(--ink-3)">{{ m.id }}</span>
        <div class="detail-title">{{ m.name }}</div>
        <Pill :text="m.status" kind="machine" />
        <div style="margin-left:auto;display:flex;gap:10px">
          <button class="btn btn-ghost" @click="openEdit">编辑基本信息</button>
          <button class="btn btn-primary" @click="showChange = true">发起变更</button>
        </div>
      </div>
      <div class="detail-meta">
        <div class="meta-item"><div class="k">所属项目</div><div class="v">{{ m.project }}</div></div>
        <div class="meta-item"><div class="k">负责人</div><div class="v">{{ m.owner }}</div></div>
        <div class="meta-item"><div class="k">所在位置</div><div class="v">{{ m.location }}</div></div>
        <div class="meta-item"><div class="k">建档日期</div><div class="v mono">{{ m.created }}</div></div>
        <div class="meta-item"><div class="k">关键件</div><div class="v">{{ m.key_count }} 项受控</div></div>
        <div class="meta-item"><div class="k">累计变更</div><div class="v">{{ m.change_count }} 单</div></div>
      </div>
    </div>

    <div class="tabs" role="tablist">
      <button v-for="[k, n] in tabs" :key="k" class="tab" :class="{ active: tab === k }" role="tab" @click="tab = k">{{ n }}</button>
    </div>
    <div class="tab-body">
      <!-- 基本信息 -->
      <template v-if="tab === 'info'">
        <div class="section-title">机台说明</div>
        <p style="color:var(--ink-2);max-width:75ch">{{ m.desc }}</p>
        <div class="section-title mt20">基本信息</div>
        <div class="kv-grid">
          <div v-for="[k, v] in infoKv" :key="k">
            <div style="font-size:12px;color:var(--ink-3)">{{ k }}</div>
            <div style="font-size:13.5px;font-weight:500;margin-top:2px">{{ v }}</div>
          </div>
        </div>
      </template>

      <!-- 配置 -->
      <template v-if="tab === 'config' && config">
        <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:12px">
          <div class="section-title" style="margin:0">硬件 BOM（关键件受控）</div>
          <span style="font-size:12px;color:var(--ink-3)">配置基线 · 随变更单更新</span>
        </div>
        <div class="bom-tree">
          <div v-for="(g, gi) in config.bom" :key="g.group" class="bom-node" :class="{ open: openGroups.has(gi) }">
            <div class="bom-node-head" @click="toggleGroup(gi)">
              <svg class="bom-caret" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M6 4l4 4-4 4"/></svg>
              {{ g.group }}
              <span style="margin-left:auto;font-size:12px;color:var(--ink-3);font-weight:400">{{ g.items.length }} 项物料</span>
            </div>
            <div class="bom-children"><div class="tbl-wrap"><table class="tbl">
              <thead><tr><th>料号</th><th>物料名称</th><th>规格型号</th><th>品牌/来源</th><th>数量</th><th>版本</th></tr></thead>
              <tbody>
                <tr v-for="i in g.items" :key="i.pn">
                  <td class="num">
                    <a href="javascript:void(0)" @click="goMaterial(i.pn)">{{ i.pn }}</a>
                    <span v-if="i.key" class="key-flag">关键件</span>
                  </td>
                  <td class="strong">{{ i.name }}</td>
                  <td style="color:var(--ink-2)">{{ i.spec }}</td>
                  <td style="color:var(--ink-2)">{{ i.vendor }}</td>
                  <td class="num">{{ i.qty }}</td>
                  <td class="num">Rev.{{ i.rev }}</td>
                </tr>
              </tbody>
            </table></div></div>
          </div>
        </div>
        <div class="section-title mt20">软件 / PLC / 固件版本</div>
        <div class="ver-list">
          <div v-for="s in config.software" :key="s.name" class="ver-card">
            <div class="ver-card-top"><div class="ver-name">{{ s.name }}</div><span class="tag" style="margin-left:auto">{{ s.type }}</span></div>
            <div class="ver-no">{{ s.ver }}</div>
            <div class="ver-meta">更新 {{ s.updated }} · {{ s.owner }}<template v-if="s.note !== '—'"> · {{ s.note }}</template></div>
          </div>
        </div>
      </template>

      <!-- 变更记录 -->
      <template v-if="tab === 'changes'">
        <div class="tbl-wrap" v-if="changes.length"><table class="tbl">
          <thead><tr><th>变更单号</th><th>变更标题</th><th>类型</th><th>申请人</th><th>申请日期</th><th>状态</th></tr></thead>
          <tbody>
            <tr v-for="c in changes" :key="c.no" class="clickable" @click="$router.push(`/change/${c.no}`)">
              <td class="num strong">{{ c.no }}</td><td>{{ c.title }}</td><td>{{ c.type }}</td>
              <td>{{ c.applicant }}</td><td class="num">{{ c.created }}</td>
              <td><Pill :text="c.status" kind="change" /></td>
            </tr>
          </tbody>
        </table></div>
        <div v-else class="empty">该机台暂无变更记录</div>
      </template>
    </div>

    <ChangeFormModal v-if="showChange" :preset-machine="m.id" @close="showChange = false" @saved="load(); $emit('badge')" />

    <Modal v-if="showEdit" title="编辑机台基本信息" @close="showEdit = false">
      <div class="form-grid">
        <div class="field"><label>机台编号</label><input class="input mono" :value="m.id" disabled></div>
        <div class="field"><label>机台名称 <span class="req">*</span></label><input v-model.trim="edit.name" class="input"></div>
        <div class="field"><label>所属项目 <span class="req">*</span></label><input v-model.trim="edit.project" class="input"></div>
        <div class="field"><label>负责人 <span class="req">*</span></label><input v-model.trim="edit.owner" class="input"></div>
        <div class="field"><label>所在位置</label><input v-model.trim="edit.location" class="input"></div>
        <div class="field"><label>状态</label>
          <select v-model="edit.status" class="select">
            <option v-for="s in ['在研','联调中','试运行','已转产','停用']" :key="s">{{ s }}</option>
          </select></div>
        <div class="field full"><label>机台说明</label><textarea v-model.trim="edit.description" class="textarea"></textarea></div>
      </div>
      <template #foot>
        <button class="btn btn-ghost" @click="showEdit = false">取消</button>
        <button class="btn btn-primary" @click="saveEdit">保存</button>
      </template>
    </Modal>
  </div>
  <div v-else class="empty">加载中…</div>
</template>

<script setup>
import { computed, onMounted, reactive, ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import { api } from "../api.js";
import { toast } from "../store.js";
import Pill from "../components/Pill.vue";
import Modal from "../components/Modal.vue";
import ChangeFormModal from "../components/ChangeFormModal.vue";

defineEmits(["badge"]);
const route = useRoute();
const router = useRouter();
const m = ref(null);
const config = ref(null);
const changes = ref([]);
const tab = ref("info");
const openGroups = reactive(new Set([0]));
const showChange = ref(false);
const showEdit = ref(false);
const edit = reactive({ name: "", project: "", owner: "", status: "", location: "", description: "" });

const tabs = computed(() => [["info", "基本信息"], ["config", "配置（BOM / 软件版本）"], ["changes", `变更记录（${changes.value.length}）`]]);
const infoKv = computed(() => m.value ? [
  ["机台编号", m.value.id], ["机台名称", m.value.name], ["所属项目", m.value.project],
  ["负责人", m.value.owner], ["所在位置", m.value.location], ["当前状态", m.value.status],
  ["建档日期", m.value.created], ["管理归属", "研发管理（DEMO资产）"],
] : []);

function toggleGroup(i) { openGroups.has(i) ? openGroups.delete(i) : openGroups.add(i); }
function goMaterial(pn) { router.push({ path: "/materials", query: { q: pn } }); }

async function load() {
  const id = route.params.id;
  try {
    const [detail, cfg, ch] = await Promise.all([
      api.get(`/machines/${id}`), api.get(`/machines/${id}/config`), api.get(`/machines/${id}/changes`),
    ]);
    m.value = detail; config.value = cfg; changes.value = ch.items;
  } catch (e) { toast(e.message); }
}

function openEdit() {
  Object.assign(edit, { name: m.value.name, project: m.value.project, owner: m.value.owner, status: m.value.status, location: m.value.location, description: m.value.desc });
  showEdit.value = true;
}

async function saveEdit() {
  try {
    await api.put(`/machines/${m.value.id}`, { ...edit });
    showEdit.value = false; toast("机台信息已更新"); load();
  } catch (e) { toast(e.message); }
}

watch(() => route.params.id, () => { tab.value = "info"; load(); });
onMounted(load);
</script>
