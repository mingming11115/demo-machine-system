import { reactive } from "vue";

/** 轻量全局状态：toast 消息 + 待审批角标（避免引入额外状态库）。 */
export const store = reactive({
  toasts: [],
  pendingApprovals: 0,
});

let seq = 0;
export function toast(msg) {
  const id = ++seq;
  store.toasts.push({ id, msg });
  setTimeout(() => {
    store.toasts = store.toasts.filter(t => t.id !== id);
  }, 2600);
}

/** 状态 → 样式类映射（与原型一致） */
export const MACHINE_STATUS = { 在研: "pill-info", 联调中: "pill-warn", 试运行: "pill-ok", 已转产: "pill-gray", 停用: "pill-gray" };
export const CHANGE_STATUS = { 草稿: "pill-gray", 审批中: "pill-warn", 待实施: "pill-info", 已实施: "pill-ok", 已驳回: "pill-danger" };
export const MAT_STATUS = { 在库: "pill-ok", 装机: "pill-info", 缺货: "pill-danger" };
