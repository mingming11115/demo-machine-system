<template>
  <div v-if="c">
    <div class="detail-head">
      <div class="detail-head-top">
        <button class="btn btn-ghost btn-sm" @click="$router.push('/changes')">← 返回列表</button>
        <span class="mono" style="color:var(--ink-3)">{{ c.no }}</span>
        <div class="detail-title">{{ c.title }}</div>
        <Pill :text="c.status" kind="change" />
        <div style="margin-left:auto;display:flex;gap:10px">
          <template v-if="c.status === '审批中'">
            <button class="btn btn-danger-soft" @click="openComment('reject')">驳回</button>
            <button class="btn btn-primary" @click="approve">审批通过</button>
          </template>
          <button v-if="c.status === '待实施'" class="btn btn-primary" @click="openComment('implement')">确认实施完成</button>
          <button v-if="c.status === '草稿'" class="btn btn-primary" @click="submitDraft">提交审批</button>
        </div>
      </div>
      <div class="detail-meta">
        <div class="meta-item"><div class="k">变更类型</div><div class="v">{{ c.type }}</div></div>
        <div class="meta-item"><div class="k">关联机台</div><div class="v"><RouterLink :to="`/machine/${c.machine}`" class="mono">{{ c.machine }}</RouterLink></div></div>
        <div class="meta-item"><div class="k">申请人</div><div class="v">{{ c.applicant }}</div></div>
        <div class="meta-item"><div class="k">申请日期</div><div class="v mono">{{ c.created }}</div></div>
      </div>
    </div>

    <div class="dash-grid">
      <div>
        <div class="card card-pad mb16">
          <div class="section-title">变更原因</div>
          <p style="color:var(--ink-2);font-size:13.5px;max-width:75ch">{{ c.reason }}</p>
        </div>
        <div class="card card-pad mb16">
          <div class="section-title">变更内容（变更前 → 变更后）</div>
          <div v-if="c.sw" class="diff-grid">
            <div class="diff-col before"><div class="diff-col-head">变更前</div><div class="diff-col-body">
              <div class="diff-row"><span class="k">对象</span><span class="v">{{ c.sw.name }}</span></div>
              <div class="diff-row"><span class="k">版本</span><span class="v mono">{{ c.sw.before }}</span></div>
            </div></div>
            <div class="diff-col after"><div class="diff-col-head">变更后</div><div class="diff-col-body">
              <div class="diff-row"><span class="k">对象</span><span class="v">{{ c.sw.name }}</span></div>
              <div class="diff-row"><span class="k">版本</span><span class="v mono" style="color:var(--accent);font-weight:600">{{ c.sw.after }}</span></div>
            </div></div>
          </div>
          <div v-for="i in c.items" :key="i.pn" class="diff-grid mt16">
            <div class="diff-col before"><div class="diff-col-head">变更前</div><div class="diff-col-body">
              <div class="diff-row"><span class="k">料号</span><span class="v mono">{{ i.pn }}</span></div>
              <div class="diff-row"><span class="k">名称</span><span class="v">{{ i.name }}</span></div>
              <div class="diff-row"><span class="k">规格/版本</span><span class="v">{{ i.before }}</span></div>
            </div></div>
            <div class="diff-col after"><div class="diff-col-head">变更后</div><div class="diff-col-body">
              <div class="diff-row"><span class="k">料号</span><span class="v mono">{{ i.pn }}</span></div>
              <div class="diff-row"><span class="k">名称</span><span class="v">{{ i.name }}</span></div>
              <div class="diff-row"><span class="k">规格/版本</span><span class="v" style="color:var(--accent);font-weight:500">{{ i.after }}</span></div>
            </div></div>
          </div>
        </div>
        <div class="card card-pad">
          <div class="section-title">实施记录</div>
          <template v-if="c.implemented">
            <div class="kv-grid">
              <div><div style="font-size:12px;color:var(--ink-3)">计划实施日期</div><div style="font-weight:500" class="mono">{{ c.implemented.planned || "—" }}</div></div>
              <div><div style="font-size:12px;color:var(--ink-3)">实际实施日期</div><div style="font-weight:500" class="mono">{{ c.implemented.actual || "待实施" }}</div></div>
              <div><div style="font-size:12px;color:var(--ink-3)">是否实施</div><div style="font-weight:500">{{ c.implemented.actual ? "已实施" : "未实施" }}</div></div>
            </div>
            <div v-if="c.implemented.result" class="flow-comment mt16">实施结果：{{ c.implemented.result }}</div>
          </template>
          <div v-else class="empty" style="padding:20px">变更单尚未进入实施阶段</div>
        </div>
      </div>

      <div class="card card-pad">
        <div class="section-title">审批流程</div>
        <div class="flow-line">
          <div v-for="n in c.flow" :key="n.node" class="flow-node" :class="n.state">
            <div class="flow-dot">
              <svg v-if="n.state === 'done'" width="11" height="11" viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="2"><path d="M2 6.5L5 9.5L10 3"/></svg>
              <svg v-else-if="n.state === 'rejected'" width="10" height="10" viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 3l6 6M9 3l-6 6"/></svg>
            </div>
            <div style="min-width:0">
              <div class="flow-name">{{ n.node }}</div>
              <div class="flow-desc">{{ n.by }}</div>
              <div v-if="n.time" class="flow-time">{{ n.time }}</div>
              <div v-if="n.comment" class="flow-comment">{{ n.comment }}</div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <Modal v-if="commentAction" :title="commentAction === 'reject' ? '驳回变更单' : '确认实施完成'" @close="commentAction = null">
      <div class="field">
        <label>{{ commentAction === "reject" ? "请填写驳回原因（将反馈给申请人）" : "请填写实施结果与验证情况" }} <span class="req">*</span></label>
        <textarea v-model.trim="comment" class="textarea" placeholder="请输入…"></textarea>
      </div>
      <template #foot>
        <button class="btn btn-ghost" @click="commentAction = null">取消</button>
        <button class="btn btn-primary" @click="confirmComment">确认</button>
      </template>
    </Modal>
  </div>
  <div v-else class="empty">加载中…</div>
</template>

<script setup>
import { onMounted, ref, watch } from "vue";
import { useRoute } from "vue-router";
import { api } from "../api.js";
import { toast } from "../store.js";
import Pill from "../components/Pill.vue";
import Modal from "../components/Modal.vue";

const emit = defineEmits(["badge"]);
const route = useRoute();
const c = ref(null);
const commentAction = ref(null);
const comment = ref("");

async function load() {
  try { c.value = await api.get(`/changes/${route.params.no}`); }
  catch (e) { toast(e.message); }
}

async function approve() {
  try {
    await api.post(`/changes/${c.value.no}/approve`, {});
    toast("已审批通过，流转至下一节点"); emit("badge"); load();
  } catch (e) { toast(e.message); }
}

function openComment(action) { commentAction.value = action; comment.value = ""; }

async function confirmComment() {
  if (!comment.value) { toast("请填写内容"); return; }
  try {
    if (commentAction.value === "reject") {
      await api.post(`/changes/${c.value.no}/reject`, { comment: comment.value });
      toast("已驳回，变更单关闭");
    } else {
      await api.post(`/changes/${c.value.no}/implement`, { result: comment.value });
      toast("实施完成，机台配置已同步更新");
    }
    commentAction.value = null; emit("badge"); load();
  } catch (e) { toast(e.message); }
}

async function submitDraft() {
  try {
    await api.post(`/changes/${c.value.no}/submit`);
    toast("已提交，进入审批流程"); emit("badge"); load();
  } catch (e) { toast(e.message); }
}

watch(() => route.params.no, load);
onMounted(load);
</script>
