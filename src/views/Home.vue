<template>
  <div class="home-wrap">
    <!-- 顶部：标题 + 搜索 -->
    <el-card class="hero" shadow="never">
      <div class="hero-row">
        <div class="hero-left">
          <div class="hero-title">考研数学知识图谱</div>
          <div class="hero-subtitle">
            一站式概念检索、关系探索与学习路径追踪（数据来自后端知识图谱服务）
          </div>

          <div class="hero-search">
            <el-input
              v-model="keyword"
              size="large"
              placeholder="输入概念/关键词，例如：夹逼定理、洛必达法则、二重积分"
              clearable
              @keydown.enter.exact.prevent="goSearch"
            >
              <template #prefix>
                <el-icon><Search /></el-icon>
              </template>
            </el-input>

            <el-button type="primary" size="large" :loading="loading.search" @click="goSearch">
              搜索
            </el-button>
            <el-button size="large" :disabled="loading.graph" @click="refreshAll">
              刷新数据
            </el-button>
          </div>

          <div class="hero-tags">
            <el-tag
              v-for="(t, i) in hotKeywords"
              :key="i"
              class="tag"
              effect="plain"
              @click="quickSearch(t)"
            >
              {{ t }}
            </el-tag>
          </div>
        </div>

        <div class="hero-right">
          <div class="stat-grid">
            <el-card class="stat" shadow="hover">
              <div class="stat-label">节点数</div>
              <div class="stat-value">{{ stats.nodes }}</div>
              <div class="stat-desc">概念/定义/公式等</div>
            </el-card>

            <el-card class="stat" shadow="hover">
              <div class="stat-label">关系数</div>
              <div class="stat-value">{{ stats.edges }}</div>
              <div class="stat-desc">包含、推导、依赖等</div>
            </el-card>

            <el-card class="stat" shadow="hover">
              <div class="stat-label">最近更新</div>
              <div class="stat-value small">{{ stats.updatedAt }}</div>
              <div class="stat-desc">后端返回或本地记录</div>
            </el-card>

            <el-card class="stat" shadow="hover">
              <div class="stat-label">服务状态</div>
              <div class="stat-value small" :class="statusClass">{{ serviceStatus }}</div>
              <div class="stat-desc">graph/search/trace</div>
            </el-card>
          </div>
        </div>
      </div>
    </el-card>

    <!-- 中部：图谱预览 + 快捷入口 -->
    <div class="mid-grid">
      <el-card class="panel" shadow="hover">
        <template #header>
          <div class="panel-header">
            <div class="panel-title">知识图谱动态预览</div>
            <div class="panel-actions">
              <el-switch
                v-model="graphAutoRotate"
                active-text="自动动效"
                inactive-text="静态"
                :disabled="loading.graph || !graphReady"
              />
              <el-button size="small" :disabled="loading.graph" @click="recenter">
                重新居中
              </el-button>
            </div>
          </div>
        </template>

        <div v-loading="loading.graph" class="graph-box">
          <div v-if="!graphReady" class="graph-empty">
            <div class="graph-empty-title">尚未加载图谱数据</div>
            <div class="graph-empty-desc">点击“刷新数据”或确保后端 /api/graph/init 可用</div>
            <el-button type="primary" @click="refreshAll">加载图谱</el-button>
          </div>
          <div v-else ref="chartRef" class="chart"></div>
        </div>

        <div class="graph-footer">
          <div class="hint">
            💡 点击节点可复制概念名并快速搜索；拖拽节点可探索局部结构
          </div>
        </div>
      </el-card>

      <el-card class="panel" shadow="hover">
        <template #header>
          <div class="panel-header">
            <div class="panel-title">快捷入口</div>
          </div>
        </template>

        <div class="quick-grid">
          <div class="quick-item" @click="go('graph')">
            <div class="quick-icon">🧠</div>
            <div class="quick-name">图谱概览</div>
            <div class="quick-desc">全局/局部关系可视化</div>
          </div>

          <div class="quick-item" @click="go('search')">
            <div class="quick-icon">🔎</div>
            <div class="quick-name">关键词检索</div>
            <div class="quick-desc">概念、定义、公式、资源</div>
          </div>

          <div class="quick-item" @click="go('trace')">
            <div class="quick-icon">🧭</div>
            <div class="quick-name">学习路径</div>
            <div class="quick-desc">Root → … → 目标概念</div>
          </div>

          <div class="quick-item" @click="go('chat')">
            <div class="quick-icon">💬</div>
            <div class="quick-name">智能问答</div>
            <div class="quick-desc">结合知识图谱辅助解释</div>
          </div>
        </div>

        <div class="recent">
          <div class="recent-title">最近搜索</div>
          <div v-if="recentKeywords.length === 0" class="recent-empty">暂无记录</div>
          <div v-else class="recent-list">
            <el-tag
              v-for="(k, i) in recentKeywords"
              :key="i"
              class="tag"
              effect="plain"
              @click="quickSearch(k)"
            >
              {{ k }}
            </el-tag>
          </div>
        </div>
      </el-card>
    </div>

    <!-- 底部：提示/错误 -->
    <el-alert
      v-if="errorMsg"
      type="warning"
      :closable="true"
      show-icon
      class="alert"
      @close="errorMsg = ''"
      :title="errorMsg"
    />
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onBeforeUnmount, watch, nextTick, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Search } from '@element-plus/icons-vue'

// ✅ 如果你项目已安装 echarts：npm i echarts
// 如果没装，先装；否则这里会报错
import * as echarts from 'echarts'

/**
 * 后端接口（按你项目实际调整）：
 * - GET  /api/graph/init  -> { nodes: [...], links: [...] } 或 { data: { nodes, links } }
 * - GET  /api/search?keyword=xxx
 * - GET  /api/trace?concept=xxx
 */
const API_BASE_URL = 'http://localhost:8080/api'

const router = useRouter()

const keyword = ref('')
const errorMsg = ref('')

const loading = reactive({
  graph: false,
  search: false
})

const serviceStatus = ref('未知')
const stats = reactive({
  nodes: 0,
  edges: 0,
  updatedAt: '—'
})

const hotKeywords = ref(['极限', '导数', '积分', '泰勒公式', '洛必达法则', '夹逼定理'])
const recentKeywords = ref([])

// localStorage：最近搜索
const RECENT_KEY = 'kg_recent_keywords_v1'
const MAX_RECENT = 12

function loadRecent() {
  try {
    const raw = localStorage.getItem(RECENT_KEY)
    const arr = raw ? JSON.parse(raw) : []
    if (Array.isArray(arr)) recentKeywords.value = arr
  } catch {
    recentKeywords.value = []
  }
}
function pushRecent(k) {
  const s = String(k || '').trim()
  if (!s) return
  const arr = recentKeywords.value.filter((x) => x !== s)
  arr.unshift(s)
  recentKeywords.value = arr.slice(0, MAX_RECENT)
  localStorage.setItem(RECENT_KEY, JSON.stringify(recentKeywords.value))
}

// ======= ECharts 图谱预览 =======
const chartRef = ref(null)
let chart = null

const graphReady = ref(false)
const graphAutoRotate = ref(true)

let graphData = { nodes: [], links: [] }

function normalizeGraphPayload(payload) {
  // 兼容：后端直接返回 {nodes, links} 或 {data:{nodes,links}}
  const data = payload?.data?.nodes ? payload.data : payload
  const nodes = Array.isArray(data?.nodes) ? data.nodes : []
  const links = Array.isArray(data?.links) ? data.links : Array.isArray(data?.edges) ? data.edges : []
  return { nodes, links }
}

async function fetchGraph() {
  loading.graph = true
  errorMsg.value = ''
  try {
    const res = await fetch(`${API_BASE_URL}/graph/init`, { method: 'GET' })
    if (!res.ok) throw new Error(`HTTP ${res.status}`)
    const json = await res.json()
    const { nodes, links } = normalizeGraphPayload(json)

    graphData = {
      // 限制预览规模，避免首页太卡（可按需调整）
      nodes: nodes.slice(0, 180).map((n, i) => ({
        id: n.id ?? n.name ?? String(i),
        name: n.name ?? n.title ?? n.id ?? `node-${i}`,
        category: n.category ?? 0,
        symbolSize: n.symbolSize ?? 12
      })),
      links: links.slice(0, 260).map((e) => ({
        source: e.source ?? e.from,
        target: e.target ?? e.to,
        value: e.value ?? 1
      }))
    }

    stats.nodes = nodes.length
    stats.edges = links.length
    stats.updatedAt = new Date().toLocaleString()
    serviceStatus.value = '在线'
    graphReady.value = graphData.nodes.length > 0

    await nextTick()
    initChart()
  } catch (e) {
    serviceStatus.value = '离线'
    graphReady.value = false
    errorMsg.value = `图谱加载失败：请检查后端 /api/graph/init 是否可用（${e?.message || e}）`
  } finally {
    loading.graph = false
  }
}

function initChart() {
  if (!chartRef.value) return
  if (!chart) chart = echarts.init(chartRef.value)

  const option = {
    tooltip: { trigger: 'item' },
    animationDurationUpdate: 800,
    series: [
      {
        type: 'graph',
        layout: 'force',
        roam: true,
        draggable: true,
        data: graphData.nodes,
        links: graphData.links,
        emphasis: { focus: 'adjacency' },
        label: { show: true, position: 'right' },
        force: {
          repulsion: 80,
          edgeLength: 70
        },
        lineStyle: { opacity: 0.5, width: 1 }
      }
    ]
  }

  chart.setOption(option, true)

  // 点击节点：复制 + 快速搜索
  chart.off('click')
  chart.on('click', (params) => {
    if (params?.dataType !== 'node') return
    const name = params?.data?.name
    if (!name) return
    navigator.clipboard?.writeText?.(name)
    ElMessage.success(`已复制：${name}`)
    quickSearch(name)
  })
}

function recenter() {
  if (!chart) return
  chart.dispatchAction({ type: 'restore' })
}

let autoTimer = null
function startAutoMotion() {
  stopAutoMotion()
  if (!chart) return

  // 简单动效：周期性轻微扰动（不改变颜色/样式，仅触发更新）
  autoTimer = setInterval(() => {
    if (!chart) return
    chart.dispatchAction({ type: 'graphRoam', dx: 1, dy: 0 })
  }, 1200)
}
function stopAutoMotion() {
  if (autoTimer) clearInterval(autoTimer)
  autoTimer = null
}

watch(
  graphAutoRotate,
  (v) => {
    if (!graphReady.value) return
    if (v) startAutoMotion()
    else stopAutoMotion()
  },
  { immediate: false }
)

function handleResize() {
  chart?.resize?.()
}

// ======= 路由跳转（按你的路由名/路径改）======
function go(where) {
  // 你可以改成 router.push({ name: 'xxx' })
  const map = {
    graph: '/graph',
    search: '/app/search',
    trace: '/app/trace',
    chat: '/app/chat'
  }
  router.push(map[where] || '/')
}

async function goSearch() {
  const k = keyword.value.trim()
  if (!k) return
  loading.search = true
  try {
    pushRecent(k)
    // 跳到你的搜索页（建议搜索页读取 query.keyword）
    router.push({ path: '/search', query: { keyword: k } })
  } finally {
    loading.search = false
  }
}
function quickSearch(k) {
  keyword.value = k
  goSearch()
}

async function refreshAll() {
  await fetchGraph()
  if (graphAutoRotate.value && graphReady.value) startAutoMotion()
}

const statusClass = computed(() => (serviceStatus.value === '在线' ? 'ok' : 'bad'))

onMounted(() => {
  loadRecent()
  fetchGraph()
  window.addEventListener('resize', handleResize)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
  stopAutoMotion()
  chart?.dispose?.()
  chart = null
})
</script>

<style scoped>
.home-wrap {
  padding: 16px;
}

/* 顶部 hero */
.hero {
  border-radius: 12px;
}
.hero-row {
  display: grid;
  grid-template-columns: 1.4fr 1fr;
  gap: 16px;
  align-items: start;
}
.hero-title {
  font-size: 22px;
  font-weight: 800;
  letter-spacing: 0.2px;
}
.hero-subtitle {
  margin-top: 6px;
  color: #666;
  line-height: 1.6;
}
.hero-search {
  margin-top: 14px;
  display: flex;
  gap: 10px;
  align-items: center;
}
.hero-tags {
  margin-top: 12px;
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
.tag {
  cursor: pointer;
}

/* 右侧统计 */
.stat-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}
.stat {
  border-radius: 12px;
}
.stat-label {
  font-size: 12px;
  color: #666;
}
.stat-value {
  margin-top: 6px;
  font-size: 22px;
  font-weight: 800;
}
.stat-value.small {
  font-size: 14px;
  font-weight: 700;
}
.stat-desc {
  margin-top: 6px;
  font-size: 12px;
  color: #888;
}
.ok {
  color: #11a36a;
}
.bad {
  color: #d93026;
}

/* 中部 */
.mid-grid {
  margin-top: 16px;
  display: grid;
  grid-template-columns: 1.4fr 1fr;
  gap: 16px;
}
.panel {
  border-radius: 12px;
}
.panel-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.panel-title {
  font-weight: 800;
}
.panel-actions {
  display: flex;
  align-items: center;
  gap: 10px;
}
.graph-box {
  height: 360px;
  border-radius: 10px;
  overflow: hidden;
  position: relative;
  background: #fafafa;
}
.chart {
  width: 100%;
  height: 100%;
}
.graph-empty {
  height: 100%;
  display: grid;
  place-content: center;
  text-align: center;
  gap: 10px;
}
.graph-empty-title {
  font-weight: 800;
  font-size: 14px;
}
.graph-empty-desc {
  color: #666;
  font-size: 12px;
}
.graph-footer .hint {
  margin-top: 10px;
  color: #888;
  font-size: 12px;
  line-height: 1.6;
}

/* 快捷入口 */
.quick-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}
.quick-item {
  border: 1px solid #eee;
  border-radius: 12px;
  padding: 12px;
  background: #fff;
  cursor: pointer;
  transition: transform 0.15s ease, box-shadow 0.15s ease;
}
.quick-item:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 16px rgba(0, 0, 0, 0.06);
}
.quick-icon {
  font-size: 20px;
}
.quick-name {
  margin-top: 6px;
  font-weight: 800;
}
.quick-desc {
  margin-top: 4px;
  color: #666;
  font-size: 12px;
  line-height: 1.5;
}

.recent {
  margin-top: 14px;
}
.recent-title {
  font-weight: 800;
  margin-bottom: 8px;
}
.recent-empty {
  color: #888;
  font-size: 12px;
}
.recent-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.alert {
  margin-top: 16px;
}

@media (max-width: 1000px) {
  .hero-row,
  .mid-grid {
    grid-template-columns: 1fr;
  }
  .graph-box {
    height: 320px;
  }
}
@media (max-width: 520px) {
  .hero-search {
    flex-direction: column;
    align-items: stretch;
  }
  .stat-grid {
    grid-template-columns: 1fr;
  }
  .quick-grid {
    grid-template-columns: 1fr;
  }
}
</style>
