<template>
  <Modal title="发起研发变更" wide @close="$emit('close')">
    <div class="form-grid">
      <div class="field">
        <label>关联机台 <span class="req">*</span></label>
        <select v-model="form.machine_id" class="select">
          <option v-for="m in machines" :key="m.id" :value="m.id">{{ m.id }} · {{ m.name }}</option>
        </select>
      </div>
      <div class="field">
        <label>变更类型 <span class="req">*</span></label>
        <select v-model="form.type" class="select">
          <option>物料替换</option><option>软件升级</option>
          <option>BOM 结构变更</option><option>文档参数变更</option>
        </select>
      </div>
      <div class="field full">
        <label>变更标题 <span class="req">*</span></label>
        <input v-model.trim="form.title" class="input" placeholder="一句话说明变更内容">
      </div>
      <div class="field full">
        <template v-if="form.type === '软件升级'">
          <label>变更对象（软件 / PLC / 固件） <span class="req">*</span></label>
          <select v-model="swKey" class="select">
            <option v-for="s in software" :key="s.name" :value="s.name + '|' + s.ver">
              {{ s.name }}（当前 {{ s.ver }}）
            </option>
          </select>
          <div v-if="!software.length" class="hint">该机台暂无软件配置记录</div>
        </template>
        <template v-else>
          <label>变更物料（来自研发物料库） <span class="req">*</span></label>
          <select v-model="matKey" class="select">
            <option v-for="m in materials" :key="m.pn" :value="m.pn + '|' + m.name + '|' + m.spec">
              {{ m.pn }} · {{ m.name }}（{{ m.spec }}）
            </option>
          </select>
          <div class="hint">选项与研发物料库实时联动；关键件变更将强制走完整审批流</div>
        </template>
      </div>
      <div class="field full">
        <label>变更原因与影响说明 <span class="req">*</span></label>
        <textarea v-model.trim="form.reason" class="textarea"
                  placeholder="说明变更背景、依据（测试报告/缺陷单号）及对工艺的影响评估"></textarea>
      </div>
      <div class="field full">
        <label>{{ form.type === '软件升级' ? '变更后版本号' : '变更后规格/型号' }} <span class="req">*</span></label>
        <input v-model.trim="after" class="input mono" :placeholder="form.type === '软件升级' ? '如 V2.5.0' : '如 Comet Cito Plus 1330 / Rev.A'">
      </div>
      <div class="field full">
        <label>审批流程（按变更类型自动匹配）</label>
        <div class="flow-preview">
          <template v-if="flowTpl"><b>{{ flowTpl.name }}</b>：{{ flowTpl.nodes.join(" → ") }}</template>
          <template v-else>加载中…</template>
        </div>
      </div>
    </div>
    <template #foot>
      <button class="btn btn-ghost" @click="$emit('close')">取消</button>
      <button class="btn btn-ghost" @click="save(false)">存为草稿</button>
      <button class="btn btn-primary" @click="save(true)">提交审批</button>
    </template>
  </Modal>
</template>

<script setup>
import { computed, onMounted, reactive, ref, watch } from "vue";
import { useRouter } from "vue-router";
import { api } from "../api.js";
import { toast } from "../store.js";
import Modal from "./Modal.vue";

const props = defineProps({ presetMachine: String });
const emit = defineEmits(["close", "saved"]);
const router = useRouter();

const machines = ref([]);
const materials = ref([]);
const config = ref({ bom: [], software: [] });
const flows = ref([]);
const form = reactive({ machine_id: props.presetMachine || "", type: "物料替换", title: "", reason: "" });
const swKey = ref("");
const matKey = ref("");
const after = ref("");

const software = computed(() => config.value.software);
const flowTpl = computed(() => flows.value.find(f => f.id === (form.type === "软件升级" ? "sw" : "std")));

watch(() => form.machine_id, async (id) => {
  if (!id) return;
  config.value = await api.get(`/machines/${id}/config`);
  if (software.value.length) swKey.value = software.value[0].name + "|" + software.value[0].ver;
});

onMounted(async () => {
  const [m, mats, f] = await Promise.all([
    api.get("/machines"), api.get("/materials"), api.get("/settings/flows"),
  ]);
  machines.value = m.items.filter(x => x.status !== "停用");
  materials.value = mats.items.filter(x => x.cat !== "软件授权");
  flows.value = f.items;
  if (!form.machine_id && machines.value.length) form.machine_id = machines.value[0].id;
  if (materials.value.length) matKey.value = materials.value[0].pn + "|" + materials.value[0].name + "|" + materials.value[0].spec;
});

async function save(submit) {
  if (!form.title || !form.reason || !after.value) { toast("请完整填写标题、变更对象与原因"); return; }
  const body = {
    title: form.title, machine_id: form.machine_id, type: form.type,
    reason: form.reason, submit,
    items: [], sw: null,
  };
  if (form.type === "软件升级") {
    const [name, before] = swKey.value.split("|");
    body.sw = { name, before, after: after.value };
  } else {
    const [pn, name, spec] = matKey.value.split("|");
    body.items = [{ pn, name, before: spec, after: after.value }];
  }
  try {
    const c = await api.post("/changes", body);
    emit("close"); emit("saved");
    toast(submit ? `变更单 ${c.no} 已提交，进入审批流程` : "变更单已存为草稿");
    router.push(`/change/${c.no}`);
  } catch (e) { toast(e.message); }
}
</script>
