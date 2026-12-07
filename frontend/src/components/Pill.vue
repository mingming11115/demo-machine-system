<template>
  <span class="pill" :class="cls">{{ text }}</span>
</template>

<script setup>
import { computed } from "vue";
import { MACHINE_STATUS, CHANGE_STATUS, MAT_STATUS } from "../store.js";

const props = defineProps({ text: { type: String, required: true }, kind: { type: String, default: "change" } });
const maps = { machine: MACHINE_STATUS, change: CHANGE_STATUS, material: MAT_STATUS };
const cls = computed(() => (maps[props.kind] || {})[props.text] || "pill-gray");
</script>
