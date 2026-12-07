<template>
  <div>
    <div class="page-head">
      <div>
        <div class="page-title">审批流程设置</div>
        <div class="page-desc">为不同变更类型配置审批节点与流转规则</div>
      </div>
    </div>
    <div class="card mb16">
      <div class="tbl-wrap">
        <table class="tbl">
          <thead><tr><th>流程模板</th><th>适用变更类型</th><th>节点数</th><th>状态</th><th style="width:120px">操作</th></tr></thead>
          <tbody>
            <tr v-for="f in flows" :key="f.id" class="clickable"
                :style="f.id === activeId ? 'background:var(--accent-soft)' : ''" @click="activeId = f.id">
              <td class="strong">{{ f.name }}</td>
              <td style="color:var(--ink-2)">{{ f.scope }}</td>
              <td class="num">{{ f.nodes.length }}</td>
              <td><span class="pill" :class="f.enabled ? 'pill-ok' : 'pill-gray'">{{ f.enabled ? "启用中" : "停用" }}</span></td>
              <td><button class="btn btn-ghost btn-sm" @click.stop="toggle(f)">{{ f.enabled ? "停用" : "启用" }}</button></td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
    <div class="card" v-if="active">
      <div class="card-head">
        <div class="card-title">节点配置 · {{ active.name }}</div>
        <div class="extra"><button class="btn btn-ghost btn-sm" @click="showAdd = true">+ 添加节点</button></div>
      </div>
      <div class="flow-steps">
        <template v-for="(n, i) in active.nodes" :key="i">
          <div class="flow-step">
            <div v-if="i > 0" class="flow-arrow"></div>
            <div class="flow-step-box" :class="{ start: i === 0, end: i === active.nodes.length - 1 }">
              <span class="mono" style="color:var(--ink-3);font-size:11px">{{ String(i + 1).padStart(2, "0") }}</span>
              {{ n }}
              <button v-if="i > 0 && i < active.nodes.length - 1" class="modal-close" style="width:18px;height:18px"
                      :title="'删除节点'" :aria-label="`删除节点${n}`" @click="delNode(i)">
                <svg width="10" height="10" viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M3 3l6 6M9 3l-6 6"/></svg>
              </button>
            </div>
          </div>
        </template>
      </div>
      <div style="padding:0 20px 18px;font-size:12.5px;color:var(--ink-3)">
        适用：{{ active.scope }} · 当前{{ active.enabled ? "启用中，新变更单将按此流程流转" : "已停用，新变更单不可选用" }}
      </div>
    </div>

    <Modal v-if="showAdd" title="添加审批节点" @close="showAdd = false">
      <div class="field">
        <label>节点名称（如：安全委员会审批） <span class="req">*</span></label>
        <input v-model.trim="nodeName" class="input" placeholder="请输入…" @keydown.enter="addNode">
      </div>
      <template #foot>
        <button class="btn btn-ghost" @click="showAdd = false">取消</button>
        <button class="btn btn-primary" @click="addNode">确认</button>
      </template>
    </Modal>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from "vue";
import { api } from "../api.js";
import { toast } from "../store.js";
import Modal from "../components/Modal.vue";

const flows = ref([]);
const activeId = ref("std");
const showAdd = ref(false);
const nodeName = ref("");
const active = computed(() => flows.value.find(f => f.id === activeId.value));

async function load() {
  try { flows.value = (await api.get("/settings/flows")).items; }
  catch (e) { toast(e.message); }
}

async function toggle(f) {
  try {
    await api.post(`/settings/flows/${f.id}/toggle`, { enabled: !f.enabled });
    toast(`流程「${f.name}」已${f.enabled ? "停用" : "启用"}`);
    load();
  } catch (e) { toast(e.message); }
}

async function addNode() {
  if (!nodeName.value) { toast("请填写节点名称"); return; }
  try {
    await api.post(`/settings/flows/${activeId.value}/nodes`, { name: nodeName.value });
    showAdd.value = false; nodeName.value = "";
    toast("节点已添加"); load();
  } catch (e) { toast(e.message); }
}

async function delNode(i) {
  try {
    await api.del(`/settings/flows/${activeId.value}/nodes/${i}`);
    toast("节点已删除"); load();
  } catch (e) { toast(e.message); }
}

onMounted(load);
</script>
