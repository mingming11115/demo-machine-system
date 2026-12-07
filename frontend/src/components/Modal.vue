<template>
  <div class="overlay" @mousedown.self="$emit('close')">
    <div class="modal" role="dialog" aria-modal="true" :style="wide ? 'max-width:760px' : ''">
      <div class="modal-head">
        <div class="modal-title">{{ title }}</div>
        <button class="modal-close" aria-label="关闭" @click="$emit('close')">
          <svg width="14" height="14" viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M3 3l6 6M9 3l-6 6"/></svg>
        </button>
      </div>
      <div class="modal-body"><slot /></div>
      <div class="modal-foot"><slot name="foot" /></div>
    </div>
  </div>
</template>

<script setup>
import { onMounted, onUnmounted } from "vue";

defineProps({ title: String, wide: Boolean });
const emit = defineEmits(["close"]);
const onKey = (e) => { if (e.key === "Escape") emit("close"); };
onMounted(() => document.addEventListener("keydown", onKey));
onUnmounted(() => document.removeEventListener("keydown", onKey));
</script>
