<script setup>
import { ref, watch, nextTick } from 'vue'

const props = defineProps({
  logs: {
    type: String,
    required: true
  }
})

const terminalRef = ref(null)

watch(() => props.logs, async () => {
  await nextTick()
  if (terminalRef.value) {
    terminalRef.value.scrollTop = terminalRef.value.scrollHeight
  }
})
</script>

<template>
  <div v-if="logs" class="retro-card terminal-card">
    <div class="terminal-header">
      <span>Agent Terminal</span>
    </div>
    <div class="terminal-window" ref="terminalRef">
      <pre>{{ logs }}</pre>
    </div>
  </div>
</template>

<style scoped>
.terminal-card {
  background-color: var(--text-dark);
  color: var(--accent-green);
  font-family: 'Courier New', Courier, monospace;
  padding: 0;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  height: 400px;
}

.terminal-header {
  background-color: #333;
  padding: 0.5rem 1rem;
  font-size: 0.9rem;
  color: #fff;
  border-bottom: 2px solid var(--border-color);
  display: flex;
  justify-content: space-between;
}

.terminal-window {
  padding: 1rem;
  overflow-y: auto;
  flex: 1;
}

pre {
  margin: 0;
  white-space: pre-wrap;
  word-wrap: break-word;
}
</style>
