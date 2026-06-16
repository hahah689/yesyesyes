<template>
  <div>
    <div class="ai-tabs">
      <div :class="['ai-tab',{active:tab==='chat'}]" @click="tab='chat'">💬 智能问答</div>
      <div :class="['ai-tab',{active:tab==='insight'}]" @click="tab='insight'">📊 每日洞察</div>
    </div>

    <!-- Chat -->
    <div v-if="tab==='chat'">
      <div ref="msgBox" class="msg-box">
        <div v-if="msgs.length===0" class="welcome">
          <p style="font-size:48px;margin:0 0 8px">🤖</p>
          <p style="font-size:18px;font-weight:700;margin:0 0 4px;color:#1E293B">AI 经营助手</p>
          <p style="font-size:13px;color:#94A3B8;margin:0 0 20px">点击下方问题快速提问，或输入任意经营问题</p>
          <div class="quick-asks">
            <div v-for="q in quickQuestions" :key="q" class="quick-ask-chip" @click="doSend(q)">{{ q }}</div>
          </div>
        </div>
        <div v-for="(m,i) in msgs" :key="i" class="msg-block">
          <div class="msg-label user">你</div>
          <div class="msg-bubble q">{{ m.q }}</div>
          <div class="msg-label ai">🤖</div>
          <div class="msg-bubble a">
            <div v-if="m.r.type==='metric'" class="card metric">
              <b>{{ m.r.title }}</b>
              <div class="big">{{ m.r.value }}</div>
              <small>{{ m.r.summary }}</small>
            </div>
            <div v-else-if="m.r.type==='compare'" class="card compare">
              <b>{{ m.r.title }}</b>
              <p>本周 ¥{{ fmt(m.r.this_week) }} | 上周 ¥{{ fmt(m.r.last_week) }}</p>
              <p :style="{color:m.r.this_week>=m.r.last_week?'#10B981':'#F43F5E'}">{{ m.r.value }}</p>
              <small>{{ m.r.summary }}</small>
            </div>
            <div v-else-if="m.r.type==='ranking'" class="card ranking">
              <b>{{ m.r.title }}</b>
              <div v-for="(it,j) in m.r.items" :key="j" class="rank-row">
                <span class="rnum">{{ j+1 }}</span>
                <span class="rname">{{ it.name }}</span>
                <span class="rval">{{ it.value }}</span>
              </div>
            </div>
            <div v-else-if="m.r.type==='suggestions'" class="card sug">
              <b>{{ m.r.title }}</b>
              <p v-for="(s,j) in m.r.items" :key="j" style="margin:4px 0">{{ s }}</p>
            </div>
            <div v-else-if="m.r.type==='insight'" class="card insight">
              <b>{{ m.r.title }}</b>
              <p v-for="(s,j) in m.r.items" :key="j" style="margin:2px 0;font-size:14px">{{ s }}</p>
            </div>
            <div v-else class="card markdown" v-html="renderMarkdown(m.r.summary)"></div>
          </div>
        </div>
        <div v-if="loading" style="color:#94A3B8;padding:8px 12px">分析中...</div>
      </div>

      <div class="input-row">
        <el-input
          v-model="input"
          placeholder="输入问题后按回车发送"
          @keyup.enter.native="doSend"
          style="flex:1"
        />
        <el-button type="primary" @click="doSend" :loading="loading">发送</el-button>
      </div>
    </div>

    <!-- Insight -->
    <div v-if="tab==='insight'" class="insight-page">
      <div class="insight-header">
        <div>
          <h2 class="insight-title">📊 每日经营洞察</h2>
          <p class="insight-subtitle">AI 智能分析，一份数据看清今日经营全貌</p>
        </div>
        <el-button type="primary" size="large" @click="doInsight" :loading="loadingInsight">
          <el-icon style="margin-right:4px"><Refresh /></el-icon>刷新报告
        </el-button>
      </div>

      <!-- KPI cards -->
      <div class="insight-kpis">
        <div class="ikpi" style="--accent:#6366F1">
          <div class="ikpi-icon">💰</div>
          <div class="ikpi-body">
            <div class="ikpi-label">今日销售额</div>
            <div class="ikpi-val">¥{{ fmt(kpi.sales) }}</div>
          </div>
        </div>
        <div class="ikpi" style="--accent:#10B981">
          <div class="ikpi-icon">📦</div>
          <div class="ikpi-body">
            <div class="ikpi-label">今日订单数</div>
            <div class="ikpi-val">{{ kpi.orders }} 笔</div>
          </div>
        </div>
        <div class="ikpi" style="--accent:#F59E0B">
          <div class="ikpi-icon">💵</div>
          <div class="ikpi-body">
            <div class="ikpi-label">今日客单价</div>
            <div class="ikpi-val">¥{{ fmt(kpi.avgPrice) }}</div>
          </div>
        </div>
      </div>

      <!-- LLM summary: full markdown display -->
      <div v-if="insightResult?.summary" class="insight-summary-card">
        <div class="insight-summary-body" v-html="renderMarkdown(insightResult.summary)"></div>
      </div>

      <!-- Fallback: old rule-based items -->
      <div v-else-if="insightResult?.items?.length > 0" class="insight-footer">
        <div class="insight-raw">
          <div class="insight-raw-title">📋 详细数据</div>
          <p v-for="(s,j) in insightResult.items" :key="j" class="insight-raw-line">{{ s }}</p>
        </div>
      </div>

      <div v-if="!insightResult && !loadingInsight" class="insight-empty">
        <el-icon size="64" color="#CBD5E1"><DataAnalysis /></el-icon>
        <p>点击上方「刷新报告」生成今日经营洞察</p>
      </div>

      <div v-if="loadingInsight" class="insight-loading">
        <el-icon class="is-loading" size="32"><Loading /></el-icon>
        <p>AI 正在分析今日数据...</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick, watch } from 'vue'
import apiClient from '@/utils/api'
import { Refresh, Loading, DataAnalysis } from '@element-plus/icons-vue'

const tab = ref('chat')
const input = ref('')
const msgs = ref([])
const loading = ref(false)
const loadingInsight = ref(false)
const insightResult = ref(null)
const msgBox = ref(null)
const kpi = ref({ sales: 0, orders: 0, avgPrice: 0 })

async function fetchKpi() {
  try {
    const kpiRes = await apiClient.get('/dashboard/kpi', { params: { period: 'today' } })
    const sales = kpiRes?.gmv || 0
    const orders = kpiRes?.order_count || 0
    kpi.value.sales = sales
    kpi.value.orders = orders
    kpi.value.avgPrice = orders > 0 ? sales / orders : 0
  } catch { /* silently ignore */ }
}

// ── Insight: auto-load ──
watch(tab, (val) => {
  if (val === 'insight') {
    fetchKpi()
    if (!insightResult.value) doInsight()
  }
})

const quickQuestions = [
  '今天iPhone的销售额',
  '今天销售额',
  '本周热销商品排行',
  '本月和上月销售额对比',
  '客单价是多少',
  '本周转化率',
  '流失风险用户有多少',
  '给我一些经营建议',
]

function fmt(n) { return (n||0).toLocaleString('zh-CN',{minimumFractionDigits:2}) }

function renderMarkdown(md) {
  if (!md) return ''
  let html = md
    // Escape HTML first
    .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
  // Headings
  html = html.replace(/^#### (.+)$/gm, '<h4>$1</h4>')
  html = html.replace(/^### (.+)$/gm, '<h3>$1</h3>')
  html = html.replace(/^## (.+)$/gm, '<h2>$1</h2>')
  html = html.replace(/^# (.+)$/gm, '<h1>$1</h1>')
  // Bold
  html = html.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
  // Italic
  html = html.replace(/\*(.+?)\*/g, '<em>$1</em>')
  // Inline code
  html = html.replace(/`([^`]+?)`/g, '<code>$1</code>')
  // Separator
  html = html.replace(/^---$/gm, '<hr/>')
  // Tables: convert | a | b | → <table>
  html = html.replace(/^\|(.+)\|$/gm, (line) => {
    const cells = line.split('|').filter(c => c.trim()).map(c => c.trim())
    // Skip separator rows
    if (cells.every(c => /^[-:]+$/.test(c))) return '<tr class="md-sep" style="display:none"></tr>'
    const tag = line.indexOf('---') === -1 ? 'td' : 'th'
    return '<tr>' + cells.map(c => `<${tag}>${c}</${tag}>`).join('') + '</tr>'
  })
  // Group consecutive <tr> into <table>
  html = html.replace(/(<tr>[\s\S]*?<\/tr>)+/g, '<table class="md-table">$&</table>')
  // Bullet lists
  html = html.replace(/^[\s]*[-*] (.+)$/gm, '<li>$1</li>')
  html = html.replace(/(<li>[\s\S]*?<\/li>)+/g, '<ul>$&</ul>')
  // Numbered lists
  html = html.replace(/^[\s]*\d+\. (.+)$/gm, '<li>$1</li>')
  // Paragraphs
  html = html.replace(/\n\n+/g, '</p><p>')
  html = html.replace(/\n/g, '<br/>')
  return '<p>' + html + '</p>'
}

async function doSend(q) {
  const question = (typeof q === 'string' && q.trim()) ? q.trim() : input.value.trim()
  if (!question || loading.value) return
  if (typeof q !== 'string') input.value = ''
  loading.value = true
  msgs.value.push({ q: question, r: null })
  scrollDown()
  try {
    const res = await apiClient.get('/ai/chat', { params: { q: question }, timeout: 120000 })
    msgs.value[msgs.value.length - 1].r = res
  } catch {
    msgs.value[msgs.value.length - 1].r = { type:'text', summary:'查询超时或失败，请重试（AI 推理需要一定时间）' }
  }
  loading.value = false
  scrollDown()
}

async function doInsight() {
  loadingInsight.value = true
  try {
    const res = await apiClient.get('/ai/chat', { params: { q: '每日经营报告' }, timeout: 120000 })
    insightResult.value = res
  } catch {} finally { loadingInsight.value = false }
}

function scrollDown() {
  nextTick(() => {
    if (msgBox.value) msgBox.value.scrollTop = msgBox.value.scrollHeight
  })
}
</script>

<style scoped>
.ai-tabs{display:flex;gap:6px;background:#fff;border-radius:12px;padding:5px;margin-bottom:16px;border:1px solid #E2E8F0}
.ai-tab{flex:1;text-align:center;padding:10px 8px;border-radius:8px;cursor:pointer;font-weight:600;font-size:14px;color:#64748B;transition:all 0.2s}
.ai-tab:hover{background:#F1F5F9}
.ai-tab.active{background:linear-gradient(135deg,#6366F1,#4F46E5);color:#fff}
.msg-box{max-height:480px;overflow-y:auto;padding:8px 0}
.welcome{text-align:center;padding:24px 0 12px}
.quick-asks{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;max-width:480px;margin:0 auto}
.quick-ask-chip{display:inline-block;padding:8px 16px;background:#F1F5F9;border:1px solid #E2E8F0;border-radius:20px;font-size:13px;color:#475569;cursor:pointer;transition:all 0.2s;white-space:nowrap}
.quick-ask-chip:hover{background:linear-gradient(135deg,#EEF2FF,#E0E7FF);border-color:#818CF8;color:#4F46E5;transform:translateY(-1px);box-shadow:0 2px 8px rgba(99,102,241,0.15)}

/* ── Insight Page ── */
.insight-page{padding:4px 0}
.insight-header{display:flex;justify-content:space-between;align-items:center;padding:20px 24px;background:#fff;border-radius:16px;border:1px solid #E2E8F0;margin-bottom:20px}
.insight-title{font-size:20px;font-weight:700;color:#1E293B;margin:0}
.insight-subtitle{font-size:13px;color:#94A3B8;margin:4px 0 0}

/* KPI cards */
.insight-kpis{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-bottom:20px}
.ikpi{display:flex;align-items:center;gap:14px;background:#fff;border:1px solid #E2E8F0;border-radius:14px;padding:18px 22px;border-left:4px solid var(--accent);transition:all 0.2s}
.ikpi:hover{transform:translateY(-2px);box-shadow:0 4px 16px rgba(0,0,0,0.04)}
.ikpi-icon{font-size:30px;line-height:1}
.ikpi-body{flex:1}
.ikpi-label{font-size:12px;color:#94A3B8;margin-bottom:2px}
.ikpi-val{font-size:20px;font-weight:800;color:#1E293B}

.insight-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:14px;margin-bottom:20px}
.insight-card{display:flex;align-items:center;gap:14px;background:#fff;border:1px solid #E2E8F0;border-radius:14px;padding:18px 20px;transition:all 0.2s;border-left:4px solid var(--accent)}
.insight-card:hover{transform:translateY(-2px);box-shadow:0 8px 24px rgba(0,0,0,0.05)}
.insight-card-icon{font-size:32px;line-height:1}
.insight-card-body{flex:1;min-width:0}
.insight-card-label{font-size:12px;color:#94A3B8;margin-bottom:4px;font-weight:500}
.insight-card-value{font-size:16px;font-weight:700;color:#1E293B;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}

.insight-footer{margin-top:20px}
.insight-raw{background:#fff;border:1px solid #E2E8F0;border-radius:14px;padding:20px 24px}
.insight-raw-title{font-size:14px;font-weight:700;color:#475569;margin-bottom:12px;padding-bottom:10px;border-bottom:1px solid #F1F5F9}
.insight-raw-line{font-size:14px;color:#64748B;margin:6px 0;line-height:1.6}

.insight-summary-card{background:#fff;border:1px solid #E2E8F0;border-radius:16px;padding:28px 32px;margin-bottom:20px}
.insight-summary-body{font-size:14px;color:#334155;line-height:1.8}
.insight-summary-body :deep(h1){font-size:20px;font-weight:700;color:#1E293B;margin:0 0 12px}
.insight-summary-body :deep(h2){font-size:18px;font-weight:700;color:#1E293B;margin:12px 0 8px;padding-bottom:6px;border-bottom:1px solid #F1F5F9}
.insight-summary-body :deep(h3){font-size:15px;font-weight:600;color:#475569;margin:10px 0 4px}
.insight-summary-body :deep(h4){font-size:14px;font-weight:600;color:#64748B;margin:8px 0 2px}
.insight-summary-body :deep(strong){color:#1E293B;font-weight:700}
.insight-summary-body :deep(code){background:#F1F5F9;color:#6366F1;padding:2px 6px;border-radius:4px;font-size:13px;font-family:monospace}
.insight-summary-body :deep(p){margin:0 0 8px}
.insight-summary-body :deep(hr){border:none;border-top:1px solid #E2E8F0;margin:12px 0}
.insight-summary-body :deep(ul),.insight-summary-body :deep(ol){margin:4px 0 8px;padding-left:20px}
.insight-summary-body :deep(li){margin:2px 0}
.insight-summary-body :deep(table.md-table){width:100%;border-collapse:collapse;margin:10px 0;font-size:13px}
.insight-summary-body :deep(table.md-table td),.insight-summary-body :deep(table.md-table th){padding:8px 12px;border:1px solid #E2E8F0;text-align:left}
.insight-summary-body :deep(table.md-table th){background:#F8FAFC;font-weight:600;color:#475569}
.insight-summary-body :deep(table.md-table tr:nth-child(even) td){background:#FAFBFC}

.insight-empty,.insight-loading{text-align:center;padding:60px 0;color:#94A3B8}
.insight-empty p,.insight-loading p{font-size:14px;margin-top:12px}
.insight-loading .is-loading{animation:rotating 1.5s linear infinite}
@keyframes rotating{from{transform:rotate(0deg)}to{transform:rotate(360deg)}}
.msg-block{margin-bottom:14px}
.msg-label{font-size:12px;color:#94A3B8;margin-bottom:2px;padding-left:4px}
.msg-label.ai{margin-top:6px}
.msg-bubble{padding:10px 14px;border-radius:10px;font-size:14px;line-height:1.6;max-width:85%}
.msg-bubble.q{background:#EEF2FF;color:#1E293B;display:inline-block}
.msg-bubble.a{background:#fff;border:1px solid #E2E8F0;color:#334155}
.card{background:#fff;border:1px solid #E2E8F0;border-radius:8px;padding:14px 16px}
.card.metric{border-left:3px solid #6366F1}
.card.compare{border-left:3px solid #F59E0B}
.card.ranking{border-left:3px solid #10B981}
.card.sug{border-left:3px solid #F43F5E}
.card.insight{border-left:3px solid #8B5CF6}
.card b{display:block;font-size:11px;color:#94A3B8;text-transform:uppercase;margin-bottom:6px}
.card .big{font-size:26px;font-weight:800;color:#1E293B;margin:4px 0}
.card small{font-size:12px;color:#94A3B8;display:block;margin-top:6px}

/* Markdown card content */
.card.markdown{font-size:14px;line-height:1.8;color:#334155}
.card.markdown :deep(h1){font-size:20px;font-weight:700;color:#1E293B;margin:0 0 12px}
.card.markdown :deep(h2){font-size:18px;font-weight:700;color:#1E293B;margin:12px 0 8px;padding-bottom:6px;border-bottom:1px solid #F1F5F9}
.card.markdown :deep(h3){font-size:15px;font-weight:600;color:#475569;margin:10px 0 4px}
.card.markdown :deep(h4){font-size:14px;font-weight:600;color:#64748B;margin:8px 0 2px}
.card.markdown :deep(strong){color:#1E293B;font-weight:700}
.card.markdown :deep(em){color:#6366F1;font-style:italic}
.card.markdown :deep(code){background:#F1F5F9;color:#6366F1;padding:2px 6px;border-radius:4px;font-size:13px;font-family:monospace}
.card.markdown :deep(p){margin:0 0 8px}
.card.markdown :deep(hr){border:none;border-top:1px solid #E2E8F0;margin:12px 0}
.card.markdown :deep(ul),.card.markdown :deep(ol){margin:4px 0 8px;padding-left:20px}
.card.markdown :deep(li){margin:2px 0}
.card.markdown :deep(table.md-table){width:100%;border-collapse:collapse;margin:10px 0;font-size:13px}
.card.markdown :deep(table.md-table td),.card.markdown :deep(table.md-table th){padding:8px 12px;border:1px solid #E2E8F0;text-align:left}
.card.markdown :deep(table.md-table th){background:#F8FAFC;font-weight:600;color:#475569}
.card.markdown :deep(table.md-table tr:nth-child(even) td){background:#FAFBFC}
.rank-row{display:flex;gap:8px;align-items:center;padding:3px 0;border-bottom:1px solid #f0f0f0;font-size:13px}
.rnum{width:18px;height:18px;background:#EEF2FF;color:#6366F1;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:10px;font-weight:700;flex-shrink:0}
.rname{flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.rval{font-weight:700;color:#6366F1}
.input-row{display:flex;gap:10px;margin-top:14px;align-items:center}
</style>
