<template>
  <div class="app">
    <aside class="sidebar">
      <div class="brand">
        <div class="brand-name">DEMO机台管理系统</div>
        <div class="brand-sub">半导体装备AI研究院 · V1.0</div>
      </div>
      <nav class="nav">
        <div class="nav-group">总览</div>
        <RouterLink class="nav-item" :class="{ active: nav === 'dashboard' }" to="/dashboard">
          <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.4"><rect x="1.5" y="1.5" width="5.5" height="5.5" rx="1"/><rect x="9" y="1.5" width="5.5" height="5.5" rx="1"/><rect x="1.5" y="9" width="5.5" height="5.5" rx="1"/><rect x="9" y="9" width="5.5" height="5.5" rx="1"/></svg>
          工作台
        </RouterLink>
        <div class="nav-group">研发资产管理</div>
        <RouterLink class="nav-item" :class="{ active: nav === 'machines' }" to="/machines">
          <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.4"><rect x="2" y="2" width="12" height="9" rx="1.2"/><path d="M5.5 14h5M8 11v3"/></svg>
          DEMO机台
        </RouterLink>
        <RouterLink class="nav-item" :class="{ active: nav === 'changes' }" to="/changes">
          <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.4"><path d="M13.5 8a5.5 5.5 0 1 1-1.6-3.9M13.5 2v3h-3"/></svg>
          变更管理
          <span v-if="store.pendingApprovals > 0" class="nav-badge">{{ store.pendingApprovals }}</span>
        </RouterLink>
        <RouterLink class="nav-item" :class="{ active: nav === 'materials' }" to="/materials">
          <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.4"><path d="M8 1.8l6 3.2v6L8 14.2 2 11V5l6-3.2z"/><path d="M2 5l6 3.2L14 5M8 8.2v6"/></svg>
          研发物料库
        </RouterLink>
        <div class="nav-group">系统配置</div>
        <RouterLink class="nav-item" :class="{ active: nav === 'settings-roles' }" to="/settings/roles">
          <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.4"><circle cx="8" cy="5.2" r="2.6"/><path d="M2.8 13.8c.6-2.6 2.7-4 5.2-4s4.6 1.4 5.2 4"/></svg>
          角色与权限
        </RouterLink>
        <RouterLink class="nav-item" :class="{ active: nav === 'settings-flows' }" to="/settings/flows">
          <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.4"><circle cx="3" cy="8" r="1.8"/><circle cx="8" cy="3.5" r="1.8"/><circle cx="8" cy="12.5" r="1.8"/><circle cx="13" cy="8" r="1.8"/><path d="M4.6 7l1.8-2M4.6 9l1.8 2M9.8 3.9L11.4 7M9.8 12.1l1.6-3.1"/></svg>
          审批流程设置
        </RouterLink>
      </nav>
      <div class="sidebar-foot">
        <div class="avatar">周</div>
        <div class="user-meta">
          <div class="user-name">周明远</div>
          <div class="user-role">研发负责人</div>
        </div>
      </div>
    </aside>

    <div class="main">
      <header class="topbar">
        <div class="crumbs">
          <template v-for="(c, i) in crumbs" :key="i">
            <span v-if="i > 0"> / </span><b v-if="i === crumbs.length - 1">{{ c }}</b><template v-else>{{ c }}</template>
          </template>
        </div>
        <div class="topbar-right">
          <div class="search-box">
            <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.4"><circle cx="7" cy="7" r="4.5"/><path d="M10.5 10.5L14 14"/></svg>
            <input v-model="q" type="search" placeholder="搜索机台 / 料号 / 变更单号"
                   aria-label="全局搜索" @keydown.enter="globalSearch">
          </div>
        </div>
      </header>
      <main class="view">
        <RouterView v-slot="{ Component }">
          <component :is="Component" @badge="refreshBadge" />
        </RouterView>
      </main>
    </div>

    <div class="toast-root">
      <div v-for="t in store.toasts" :key="t.id" class="toast">{{ t.msg }}</div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import { api } from "./api.js";
import { store } from "./store.js";

const route = useRoute();
const router = useRouter();
const q = ref("");

const nav = computed(() => route.meta.nav || "dashboard");
const crumbs = computed(() => route.meta.crumbs || ["工作台"]);

async function refreshBadge() {
  try {
    const d = await api.get("/dashboard");
    store.pendingApprovals = d.pending_approval;
  } catch { /* 后端未启动时静默 */ }
}

function globalSearch() {
  const v = q.value.trim();
  if (!v) return;
  if (/^ECR/i.test(v)) router.push({ path: "/changes", query: { q: v } });
  else if (/^RD-/i.test(v)) router.push({ path: "/materials", query: { q: v } });
  else router.push({ path: "/machines", query: { q: v } });
  q.value = "";
}

onMounted(refreshBadge);
</script>
