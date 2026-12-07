<template>
  <div>
    <div class="page-head">
      <div>
        <div class="page-title">角色与权限</div>
        <div class="page-desc">按角色控制功能模块的查看、操作与审批权限</div>
      </div>
    </div>
    <div class="role-grid">
      <div v-for="r in roles" :key="r.id" class="role-card" :class="{ active: activeRole === r.id }"
           tabindex="0" role="button" :aria-pressed="activeRole === r.id"
           @click="activeRole = r.id" @keydown.enter.space.prevent="activeRole = r.id">
        <div class="role-name">{{ r.name }}</div>
        <div class="role-desc">{{ r.desc }}</div>
        <div class="role-users">{{ r.users }} 名成员</div>
      </div>
    </div>
    <div class="card">
      <div class="card-head">
        <div class="card-title">权限矩阵</div>
        <div class="extra" style="font-size:12px;color:var(--ink-3)">点击单元格循环切换：无权限 → 只读 → 可编辑/操作</div>
      </div>
      <div class="tbl-wrap">
        <table class="tbl">
          <thead>
            <tr><th>功能模块</th>
              <th v-for="r in roles" :key="r.id" style="text-align:center" :style="r.id === activeRole ? 'color:var(--accent)' : ''">{{ r.name }}</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(mod, mi) in modules" :key="mod">
              <td class="strong">{{ mod }}</td>
              <td v-for="r in roles" :key="r.id" style="text-align:center">
                <button class="perm-cell" :class="{ on: r.perms[mi] > 0 }"
                        :title="`${r.name} · ${mod}：${PERM_LABEL[r.perms[mi]]}`"
                        :aria-label="`${r.name} ${mod} ${PERM_LABEL[r.perms[mi]]}`"
                        @click="cycle(r, mi)">
                  <svg v-if="r.perms[mi] === 2" viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="2"><path d="M2 6.5L5 9.5L10 3"/></svg>
                  <svg v-else-if="r.perms[mi] === 1" viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.6"><circle cx="6" cy="6" r="2.6"/></svg>
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted, ref } from "vue";
import { api } from "../api.js";
import { toast } from "../store.js";

const PERM_LABEL = ["无权限", "只读", "可编辑/操作"];
const roles = ref([]);
const modules = ref([]);
const activeRole = ref("leader");

async function load() {
  try {
    const d = await api.get("/settings/roles");
    roles.value = d.roles; modules.value = d.modules;
  } catch (e) { toast(e.message); }
}

async function cycle(role, mi) {
  const level = (role.perms[mi] + 1) % 3;
  try {
    await api.put("/settings/perms", { role_id: role.id, module: modules.value[mi], level });
    role.perms[mi] = level;
    toast("权限已更新");
  } catch (e) { toast(e.message); }
}

onMounted(load);
</script>
