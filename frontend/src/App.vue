<script setup>
import { ref, computed, nextTick } from 'vue'
import MarkdownIt from 'markdown-it'
import html2pdf from 'html2pdf.js'

const md = new MarkdownIt()

const ticker = ref('')
const date = ref(new Date().toISOString().split('T')[0])
const selectedAnalysts = ref(['market', 'social', 'news', 'fundamentals'])
const researchDepth = ref('medium')
const llmModel = ref('deepseek-v4-pro')
const loading = ref(false)
const error = ref(null)
const report = ref(null)
const logs = ref('')
const terminalRef = ref(null)

const agentStatus = ref({})
const messages = ref([])
const reportsCompleted = ref(0)
const reportsTotal = ref(0)
const stats = ref({})
const currentTaskId = ref(null)

const rawState = ref({})
const fullMarkdown = ref('')
const selectedAgent = ref(null)

const displayedReport = computed(() => {
  if (report.value && !selectedAgent.value) {
    return report.value
  }
  
  if (!selectedAgent.value) {
    return md.render(fullMarkdown.value || 'Generating report...')
  }
  
  const state = rawState.value || {}
  let agentMd = ''
  switch (selectedAgent.value) {
    case 'Market Analyst':
      agentMd = state.market_report || 'Waiting for Market Analyst...'
      break
    case 'Sentiment Analyst':
      agentMd = state.sentiment_report || 'Waiting for Sentiment Analyst...'
      break
    case 'News Analyst':
      agentMd = state.news_report || 'Waiting for News Analyst...'
      break
    case 'Fundamentals Analyst':
      agentMd = state.fundamentals_report || 'Waiting for Fundamentals Analyst...'
      break
    case 'Bull Researcher':
      agentMd = state.investment_debate_state?.bull_history || 'Waiting for Bull Researcher...'
      break
    case 'Bear Researcher':
      agentMd = state.investment_debate_state?.bear_history || 'Waiting for Bear Researcher...'
      break
    case 'Research Manager':
      agentMd = state.investment_debate_state?.judge_decision || 'Waiting for Research Manager...'
      break
    case 'Trader':
      agentMd = state.trader_investment_plan || 'Waiting for Trader...'
      break
    case 'Aggressive Analyst':
      agentMd = state.risk_debate_state?.aggressive_history || 'Waiting for Aggressive Analyst...'
      break
    case 'Conservative Analyst':
      agentMd = state.risk_debate_state?.conservative_history || 'Waiting for Conservative Analyst...'
      break
    case 'Neutral Analyst':
      agentMd = state.risk_debate_state?.neutral_history || 'Waiting for Neutral Analyst...'
      break
    case 'Portfolio Manager':
      agentMd = state.risk_debate_state?.judge_decision || 'Waiting for Portfolio Manager...'
      break
    default:
      agentMd = 'No specific report found.'
  }
  return md.render(`### ${selectedAgent.value}\n${agentMd}`)
})

const API_BASE_URL = 'http://localhost:8000'

const analyzeStock = async () => {
  if (!ticker.value || !ticker.value.trim()) {
    error.value = "Please enter a valid Stock Ticker."
    return
  }

  loading.value = true
  error.value = null
  report.value = null
  logs.value = ''
  agentStatus.value = {}
  messages.value = []
  rawState.value = {}
  fullMarkdown.value = ''
  selectedAgent.value = null
  stats.value = {}

  try {
    const response = await fetch(`${API_BASE_URL}/api/analyze`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        ticker: ticker.value,
        date: date.value,
        selected_analysts: selectedAnalysts.value,
        research_depth: researchDepth.value,
        llm_model: llmModel.value
      })
    })

    if (!response.ok) {
      throw new Error("Failed to start analysis")
    }

    const data = await response.json()
    currentTaskId.value = data.task_id
    pollStatus(data.task_id)
  } catch (err) {
    error.value = err.message
    loading.value = false
  }
}

const cancelAnalysis = async () => {
  if (currentTaskId.value) {
    try {
      await fetch(`${API_BASE_URL}/api/cancel/${currentTaskId.value}`, {
        method: 'POST'
      })
    } catch (err) {
      console.error("Failed to cancel task", err)
    }
  }
}

const downloadReport = () => {
  const content = fullMarkdown.value || report.value
  if (!content) return

  const element = document.createElement('div')
  element.innerHTML = md.render(content)
  element.style.fontFamily = "'Segoe UI', Tahoma, Geneva, Verdana, sans-serif"
  element.style.lineHeight = "1.6"
  element.style.color = "#333"
  element.style.padding = "20px"
  element.style.width = "800px" // Fix width to ensure proper text wrapping in PDF
  element.style.position = 'absolute'
  element.style.left = '-9999px'
  element.style.top = '0'
  
  const styleEl = document.createElement('style')
  styleEl.innerHTML = `
    h1, h2, h3 { border-bottom: 1px solid #eaecef; padding-bottom: 0.3em; margin-top: 1.5em; margin-bottom: 0.5em; }
    ul { padding-left: 2em; margin-bottom: 1em; }
    p { margin-bottom: 1em; }
  `
  element.appendChild(styleEl)
  
  document.body.appendChild(element)

  const opt = {
    margin:       0.5,
    filename:     `${ticker.value}_report_${date.value}.pdf`,
    image:        { type: 'jpeg', quality: 0.98 },
    html2canvas:  { scale: 2, useCORS: true },
    jsPDF:        { unit: 'in', format: 'letter', orientation: 'portrait' }
  };

  html2pdf().set(opt).from(element).save().then(() => {
    document.body.removeChild(element)
  })
}

const scrollToBottom = () => {
  nextTick(() => {
    if (terminalRef.value) {
      terminalRef.value.scrollTop = terminalRef.value.scrollHeight
    }
  })
}

const pollStatus = async (taskId) => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/status/${taskId}`)
    const data = await response.json()

    if (data.state) {
      agentStatus.value = data.state.agent_status || {}
      messages.value = data.state.messages || []
      rawState.value = data.state.raw_state || {}
      fullMarkdown.value = data.state.full_markdown || ''
      reportsCompleted.value = data.state.reports_completed || 0
      reportsTotal.value = data.state.reports_total || 0
    }
    if (data.stats) {
      stats.value = data.stats || {}
    }

    if (data.status === 'completed') {
      logs.value = data.logs || logs.value
      report.value = md.render(data.result)
      loading.value = false
    } else if (data.status === 'failed') {
      logs.value = data.logs || logs.value
      error.value = `Analysis failed: ${data.error}`
      loading.value = false
    } else {
      logs.value = data.logs || logs.value
      scrollToBottom()
      setTimeout(() => pollStatus(taskId), 1000)
    }
  } catch (err) {
    error.value = "Error checking status"
    loading.value = false
  }
}
</script>

<template>
  <main>
    <header class="header">
      <h1>TradingAgents AI</h1>
      <p class="subtitle">Your personal multi-agent financial research team.</p>
    </header>

    <div class="layout-container">
      <!-- LEFT PANEL -->
      <div class="left-panel">
        <div class="retro-card form-container">
          <div class="input-group">
            <label for="ticker">Stock Ticker (e.g. AAPL, BBCA.JK)</label>
            <input 
              id="ticker" 
              v-model="ticker" 
              type="text" 
              class="retro-input" 
              placeholder="AAPL" 
              :disabled="loading"
            />
          </div>
          
          <div class="input-group">
            <label for="date">Analysis Date</label>
            <input 
              id="date" 
              v-model="date" 
              type="date" 
              class="retro-input" 
              :disabled="loading"
            />
          </div>

          <div class="input-group">
            <label>Analysts Team</label>
            <div class="checkbox-group">
              <label><input type="checkbox" value="market" v-model="selectedAnalysts" :disabled="loading"> Market Analyst</label>
              <label><input type="checkbox" value="social" v-model="selectedAnalysts" :disabled="loading"> Sentiment Analyst</label>
              <label><input type="checkbox" value="news" v-model="selectedAnalysts" :disabled="loading"> News Analyst</label>
              <label><input type="checkbox" value="fundamentals" v-model="selectedAnalysts" :disabled="loading"> Fundamentals Analyst</label>
            </div>
          </div>

          <div class="input-group">
            <label>Research Depth</label>
            <select v-model="researchDepth" class="retro-input" :disabled="loading">
              <option value="shallow">Shallow - Quick research</option>
              <option value="medium">Medium - Middle ground</option>
              <option value="deep">Deep - Comprehensive research</option>
            </select>
          </div>

          <div class="input-group">
            <label>LLM Model</label>
            <select v-model="llmModel" class="retro-input" :disabled="loading">
              <option value="deepseek-v4-pro">DeepSeek V4 Pro</option>
              <option value="deepseek-v4-flash">DeepSeek V4 Flash</option>
            </select>
          </div>

          <div class="button-group">
            <button v-if="!loading" @click="analyzeStock" class="retro-button">
              Generate Report
            </button>
            <button v-else @click="cancelAnalysis" class="retro-button stop-button">
              Stop Analysis
            </button>
          </div>
        </div>

        <div v-if="error" class="retro-card error-card">
          <h3>Oops! Something went wrong.</h3>
          <p>{{ error }}</p>
        </div>

        <div v-if="loading" class="retro-card loading-card">
          <h3>Agents are debating...</h3>
          <div class="loading-dots">
            <span>.</span><span>.</span><span>.</span>
          </div>
          <p>This usually takes 1-3 minutes as our Fundamental, Technical, and Sentiment agents analyze the market.</p>
        </div>

        <div v-if="logs" class="retro-card terminal-card">
          <div class="terminal-header">
            <span>Agent Terminal</span>
          </div>
          <div class="terminal-window" ref="terminalRef">
            <pre>{{ logs }}</pre>
          </div>
        </div>
      </div>

      <!-- RIGHT PANEL -->
      <div class="right-panel">
        <div v-if="loading || fullMarkdown || Object.keys(agentStatus).length > 0" class="dashboard">
          <div class="dashboard-top">
            <div class="retro-card dashboard-card">
              <div class="card-header">Agent Progress</div>
              <div class="card-body progress-table-wrapper">
                <table class="data-table">
                  <thead><tr><th>Agent</th><th>Status</th></tr></thead>
                  <tbody>
                    <tr v-for="(status, agent) in agentStatus" :key="agent"
                        @click="selectedAgent = agent"
                        :class="{'selected-row': selectedAgent === agent, 'clickable-row': true}">
                      <td>{{ agent }}</td>
                      <td><span :class="['status-badge', status]">{{ status }}</span></td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>

            <div class="retro-card dashboard-card">
              <div class="card-header">Messages & Tools</div>
              <div class="card-body messages-table-wrapper">
                <table class="data-table">
                  <thead><tr><th>Time</th><th>Type</th><th>Content</th></tr></thead>
                  <tbody>
                    <tr v-for="(msg, i) in messages" :key="i">
                      <td style="white-space:nowrap">{{ msg.time }}</td>
                      <td><span :class="['type-badge', msg.type.toLowerCase()]">{{ msg.type }}</span></td>
                      <td class="msg-content">{{ msg.content }}</td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>
          </div>

          <div class="retro-card dashboard-card report-preview">
            <div class="card-header report-header">
              <span>{{ selectedAgent ? selectedAgent + ' Report' : 'Full Report' }}</span>
              <div class="report-actions">
                <button v-if="selectedAgent" @click="selectedAgent = null" class="retro-button small-btn">Show Full Report</button>
                <button v-if="fullMarkdown" @click="downloadReport" class="retro-button small-btn download-btn">Download PDF</button>
              </div>
            </div>
            <div class="card-body">
              <div class="markdown-body" v-html="displayedReport"></div>
            </div>
          </div>

          <div class="retro-card dashboard-footer">
            <span class="stat-item"><strong>Agents:</strong> {{ Object.values(agentStatus).filter(s => s === 'completed').length }}/{{ Object.keys(agentStatus).length }}</span>
            <span class="stat-item"><strong>LLM Calls:</strong> {{ stats.llm_calls || 0 }}</span>
            <span class="stat-item"><strong>Tool Calls:</strong> {{ stats.tool_calls || 0 }}</span>
            <span class="stat-item"><strong>Tokens In:</strong> {{ stats.tokens_in || 0 }}</span>
            <span class="stat-item"><strong>Tokens Out:</strong> {{ stats.tokens_out || 0 }}</span>
            <span class="stat-item"><strong>Reports:</strong> {{ reportsCompleted }}/{{ reportsTotal }}</span>
          </div>
        </div>

        <div v-else class="retro-card empty-state">
          <h3>No Report Yet</h3>
          <p>Enter a ticker on the left and click "Generate Report" to see the magic happen!</p>
        </div>
      </div>
    </div>
  </main>
</template>

<style scoped>
.header {
  text-align: center;
  margin-bottom: 2rem;
}

.form-container {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
  background-color: var(--accent); /* Make the form pop with yellow */
}

.input-group {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.input-group label {
  font-weight: 600;
  font-size: 1.1rem;
}

.button-group {
  display: flex;
  gap: 1rem;
}

.button-group button {
  flex: 1;
}

.stop-button {
  background-color: var(--primary);
  color: white;
}
.stop-button:hover {
  background-color: #d12e2e;
}

.checkbox-group {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  background: white;
  padding: 1rem;
  border: var(--border-width) solid var(--border-color);
  border-radius: 8px;
  box-shadow: 4px 4px 0px var(--shadow-color);
}

.checkbox-group label {
  font-weight: normal;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  cursor: pointer;
}

.checkbox-group input[type="checkbox"] {
  width: 1.2rem;
  height: 1.2rem;
  accent-color: var(--primary);
  cursor: pointer;
}

.error-card {
  background-color: var(--primary);
  color: white;
}

.loading-card {
  text-align: center;
  background-color: white;
}

.loading-card h3 {
  color: var(--primary);
}

.report-card {
  background-color: white;
}

.terminal-card {
  background-color: #2b2b2b;
  color: #00ff00;
  border-radius: 8px;
  overflow: hidden;
  padding: 0;
  border: 3px solid #000;
  text-align: left;
}

.terminal-header {
  background-color: #e0e0e0;
  color: #000;
  padding: 0.5rem 1rem;
  font-weight: bold;
  border-bottom: 3px solid #000;
}

.terminal-window {
  padding: 1rem;
  max-height: 300px;
  overflow-y: auto;
  font-family: monospace;
  font-size: 0.9rem;
}

.terminal-window pre {
  margin: 0;
  white-space: pre-wrap;
  word-wrap: break-word;
}

/* Layout Utilities */
.layout-container {
  display: flex;
  flex-direction: column;
  gap: 2rem;
}

@media (min-width: 900px) {
  .layout-container {
    flex-direction: row;
    align-items: flex-start;
  }
  
  .left-panel {
    flex: 1;
    min-width: 350px;
    max-width: 450px;
    position: sticky;
    top: 2rem;
  }
  
  .right-panel {
    flex: 2;
    min-width: 0; /* Prevents flex items from overflowing */
  }
}

.empty-state {
  text-align: center;
  background-color: var(--secondary);
  color: #fff;
  padding: 4rem 2rem;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  min-height: 400px;
}

.empty-state h3 {
  color: #fff;
  margin-top: 0;
  font-size: 2rem;
}

/* Dashboard Styles */
.dashboard {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.dashboard-top {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
  height: 35vh; /* Keep it similar to original 35% ratio */
  min-height: 250px;
  flex: none;
}

@media (min-width: 1200px) {
  .dashboard-top {
    flex-direction: row;
  }
  .dashboard-card {
    flex: 1;
    min-width: 0;
  }
}

.dashboard-card {
  padding: 0;
  display: flex;
  flex-direction: column;
  background-color: white;
}

.report-preview {
  flex: none;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  height: 65vh;
  min-height: 600px;
}

.report-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.report-actions {
  display: flex;
  gap: 0.5rem;
}

.small-btn {
  padding: 0.25rem 0.5rem;
  font-size: 0.8rem;
}

.download-btn {
  background-color: #28a745;
}
.download-btn:hover {
  background-color: #218838;
}

.card-header {
  background-color: var(--primary);
  color: white;
  padding: 0.75rem 1rem;
  font-weight: bold;
  border-bottom: var(--border-width) solid var(--border-color);
  flex-shrink: 0;
}

.card-body {
  padding: 1rem;
  overflow-y: auto;
  flex: 1;
}

/* Visually appealing markdown typography */
.markdown-body {
  font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
  line-height: 1.6;
  color: #333;
}
.markdown-body h1, .markdown-body h2, .markdown-body h3 {
  border-bottom: 1px solid #eaecef;
  padding-bottom: 0.3em;
  margin-top: 1.5em;
  margin-bottom: 0.5em;
}
.markdown-body ul {
  padding-left: 2em;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
  font-family: monospace;
  font-size: 0.9rem;
}

.data-table th, .data-table td {
  padding: 0.5rem;
  border-bottom: 1px solid #eee;
  text-align: left;
}

.clickable-row {
  cursor: pointer;
  transition: background-color 0.2s;
}
.clickable-row:hover {
  background-color: #f1f1f1;
}
.selected-row {
  background-color: #e0f7fa !important;
}

.data-table th {
  background-color: #f8f8f8;
  font-weight: bold;
}

.msg-content {
  word-break: break-all;
}

.status-badge {
  padding: 0.25rem 0.5rem;
  border-radius: 4px;
  font-size: 0.8rem;
  font-weight: bold;
  text-transform: uppercase;
}
.status-badge.pending { background: #eee; color: #666; }
.status-badge.in_progress { background: #ffe066; color: #b08d00; }
.status-badge.completed { background: #69db7c; color: #1a7b2e; }

.type-badge {
  padding: 0.25rem 0.5rem;
  border-radius: 4px;
  font-size: 0.8rem;
  font-weight: bold;
  text-transform: uppercase;
}
.type-badge.system { background: #333; color: #fff; }
.type-badge.tool, .type-badge.data { background: #4dabf7; color: #004b8f; }
.type-badge.agent { background: #cc5de8; color: #6e1c87; }
.type-badge.user { background: #ffa94d; color: #b86200; }

.dashboard-footer {
  display: flex;
  flex-wrap: wrap;
  gap: 1rem;
  justify-content: space-between;
  background-color: #2b2b2b;
  color: #00ff00;
  font-family: monospace;
  padding: 1rem;
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}
.stat-item strong {
  color: white;
}
</style>
