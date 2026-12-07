import { createApp } from "vue";
import { createRouter, createWebHashHistory } from "vue-router";
import App from "./App.vue";
import "./style.css";

const routes = [
  { path: "/", redirect: "/dashboard" },
  { path: "/dashboard", component: () => import("./views/Dashboard.vue"), meta: { nav: "dashboard", crumbs: ["工作台"] } },
  { path: "/machines", component: () => import("./views/Machines.vue"), meta: { nav: "machines", crumbs: ["DEMO机台"] } },
  { path: "/machine/:id", component: () => import("./views/MachineDetail.vue"), meta: { nav: "machines", crumbs: ["DEMO机台", "机台详情"] } },
  { path: "/changes", component: () => import("./views/Changes.vue"), meta: { nav: "changes", crumbs: ["变更管理"] } },
  { path: "/change/:no", component: () => import("./views/ChangeDetail.vue"), meta: { nav: "changes", crumbs: ["变更管理", "变更详情"] } },
  { path: "/materials", component: () => import("./views/Materials.vue"), meta: { nav: "materials", crumbs: ["研发物料库"] } },
  { path: "/settings/roles", component: () => import("./views/SettingsRoles.vue"), meta: { nav: "settings-roles", crumbs: ["系统设置", "角色与权限"] } },
  { path: "/settings/flows", component: () => import("./views/SettingsFlows.vue"), meta: { nav: "settings-flows", crumbs: ["系统设置", "审批流程设置"] } },
];

export const router = createRouter({ history: createWebHashHistory(), routes });

createApp(App).use(router).mount("#app");
