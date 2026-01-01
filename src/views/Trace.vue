<template>
  <div class="trace-container">
    <!-- 左侧控制面板 -->
    <div class="left-sidebar">
      <!-- 标题栏 -->
      <div class="sidebar-header">
        <h2>图谱控制</h2>
      </div>

      <!-- 控制内容 -->
      <div class="sidebar-content">
        <!-- 学科 / 章节 / 小节（你可以用下拉框替换，这里先用输入框，后端会按字段过滤） -->
        <div class="control-group">
          <label>学科（subject）</label>
          <input v-model="selectedSubject" type="text" placeholder="例如：高等数学" @input="handleMetaChange" />
        </div>

        <div class="control-group">
          <label>章节（chapter）</label>
          <input v-model="selectedChapter" type="text" placeholder="例如：一元函数积分学" @input="handleMetaChange" />
        </div>

        <div class="control-group">
          <label>小节（section）</label>
          <input v-model="selectedSection" type="text" placeholder="例如：不定积分的概念与性质" @input="handleMetaChange" />
        </div>

        <!-- 选择层级（仅前端显示过滤，不影响后端查询） -->
        <div class="control-group">
          <label>选择层级</label>
          <select v-model="selectedLevel" @change="handleLevelChange">
            <option value="">全部层级</option>
            <option value="concept">知识点</option>
            <option value="subject">学科</option>
            <option value="chapter">章节</option>
            <option value="section">小节</option>
          </select>
        </div>

        <!-- 选择知识点（keyword） -->
        <div class="control-group">
          <label>选择知识点</label>
          <input
            v-model="searchKeyword"
            type="text"
            placeholder="搜索知识点/节点..."
            @input="handleSearch"
            @keyup.enter="traceBySearchKeyword"
          />
        </div>

        <!-- 展示方向 -->
        <div class="control-group">
          <label>展示方向</label>
          <div class="radio-group">
            <label class="radio-item">
              <input type="radio" value="up" v-model="displayDirection" @change="handleDirectionChange" />
              <span>向上展示</span>
            </label>
            <label class="radio-item">
              <input type="radio" value="down" v-model="displayDirection" @change="handleDirectionChange" />
              <span>向下展示</span>
            </label>
            <label class="radio-item">
              <input type="radio" value="both" v-model="displayDirection" @change="handleDirectionChange" />
              <span>双向展示</span>
            </label>
          </div>
        </div>

        <!-- 展示层数 -->
        <div class="control-group">
          <label>展示层数: {{ displayLayers }}</label>
          <input v-model.number="displayLayers" type="range" min="1" max="5" @change="handleLayersChange" />
          <div class="slider-labels">
            <span>1</span>
            <span>5</span>
          </div>
        </div>

        <!-- 快捷操作 -->
        <div class="control-group">
          <label>快捷操作</label>
          <div class="button-group">
            <button @click="showAll" class="btn btn-primary">显示全部</button>
            <button @click="resetView" class="btn btn-secondary">重置</button>
            <button @click="initialView" class="btn btn-tertiary">初始视图</button>
          </div>
        </div>

        <!-- 统计信息 -->
        <div class="control-group stats">
          <div class="stat-item">
            <span class="label">当前节点数</span>
            <span class="value">{{ currentNodeCount }}</span>
          </div>
          <div class="stat-item">
            <span class="label">总节点数</span>
            <span class="value">{{ totalNodeCount }}</span>
          </div>
        </div>
      </div>
    </div>

    <!-- 右侧主区域 -->
    <div class="right-main">
      <!-- 顶部悬浮栏 -->
      <div class="top-bar">
        <span class="center-node-name">{{ centerNodeName }} - 关联图谱</span>
      </div>

      <!-- 右上角工具栏 -->
      <div class="toolbar">
        <button @click="zoomIn" title="放大" class="tool-btn">
          <span>🔍+</span>
        </button>
        <button @click="zoomOut" title="缩小" class="tool-btn">
          <span>🔍-</span>
        </button>
        <button @click="toggleFullscreen" title="全屏" class="tool-btn">
          <span>⛶</span>
        </button>
      </div>

      <!-- ECharts 图表容器 -->
      <div ref="chartContainer" class="chart-container"></div>

      <!-- 加载状态 -->
      <div v-if="isLoading" class="loading-overlay">
        <div class="spinner"></div>
        <p>正在加载图谱数据...</p>
      </div>

      <!-- 错误提示 -->
      <div v-if="errorMsg" class="error-banner">
        <span>⚠️ {{ errorMsg }}</span>
      </div>

      <!-- 右下角图例 -->
      <div class="legend">
        <div class="legend-item">
          <span class="legend-dot concept"></span>
          <span>知识点</span>
        </div>
        <div class="legend-item">
          <span class="legend-dot subject"></span>
          <span>学科/章节</span>
        </div>
        <div class="legend-item">
          <span class="legend-dot section"></span>
          <span>小节</span>
        </div>
      </div>
    </div>

    <!-- 节点详情弹窗 -->
    <div v-if="showModal" class="modal-overlay" @click="closeModal">
      <div class="modal-content" @click.stop>
        <!-- 标题栏 -->
        <div class="modal-header">
          <h3 class="modal-title">相关资源：{{ currentNode.name }}</h3>
          <button class="modal-close" @click="closeModal">✕</button>
        </div>

        <!-- 内容区 -->
        <div class="modal-body">
          <div class="modal-section">
            <p class="section-desc">{{ currentNode.desc }}</p>
          </div>

          <div class="modal-section" v-if="currentNode.formula">
            <h4 class="section-title">核心公式</h4>
            <div class="formula-box">
              <code>{{ currentNode.formula }}</code>
            </div>
          </div>

          <div class="modal-section" v-if="currentNode.articleLink">
            <h4 class="section-title">📚 知识链接</h4>
            <div class="link-item">
              <a :href="currentNode.articleLink" target="_blank" rel="noopener noreferrer" class="link-text">
                📖 图文教程 <span class="link-icon">↗</span>
              </a>
            </div>
          </div>

          <div class="modal-section" v-if="currentNode.videoLink">
            <h4 class="section-title">🎥 视频资源</h4>
            <div class="link-item">
              <a :href="currentNode.videoLink" target="_blank" rel="noopener noreferrer" class="link-text video-link">
                <span class="video-icon">▶</span> 教学视频 <span class="link-icon">↗</span>
              </a>
            </div>
          </div>
        </div>

        <div class="modal-footer">
          <button @click="closeModal" class="btn-close">关闭</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import * as echarts from 'echarts'

/**
 * ✅ 重要：本版本前端调用新接口：
 *   GET /api/graph?subject=&chapter=&section=&keyword=&layers=&direction=&includeHierarchy=true
 *
 * 你需要后端新增 /api/graph（我上一条消息给了完整 TraceController/TraceService/TraceResponse 的替换版）
 */

// ============ API 配置 ============
const API_BASE_URL = 'http://localhost:8080/api'

// ✅ 取 token（如果你的接口需要 Bearer token）
function getAuthHeader() {
  const token = localStorage.getItem('token')
  return token ? { Authorization: `Bearer ${token}` } : {}
}

// ============ 数据转换 ============
function transformGraphResponse(apiResponse) {
  if (!apiResponse || !Array.isArray(apiResponse.nodes) || !Array.isArray(apiResponse.links)) {
    return { nodes: [], links: [] }
  }

  const nodes = apiResponse.nodes.map((n, idx) => ({
    id: String(n.id ?? `node-${idx}`),
    name: String(n.name ?? n.id ?? `node-${idx}`),

    // 后端可能给 label=Concept/Subject/Chapter/Section
    label: String(n.label ?? ''),
    // type 是你数据里可能有的属性（Concept/Section），也保留
    type: n.type || '',

    // 详情字段
    desc: n.desc || '暂无描述',
    formula: n.formula || '',
    articleLink: n.articleLink || '',
    videoLink: n.videoLink || '',

    // 层级字段（用于 tooltip 展示）
    subject: n.subject || '',
    chapter: n.chapter || '',
    section: n.section || ''
  }))

  const links = apiResponse.links.map((l) => ({
    source: String(l.source),
    target: String(l.target),
    type: l.type || ''
  }))

  return { nodes, links }
}

// ============ 组装查询参数 ============
function buildGraphQueryParams() {
  const params = new URLSearchParams()

  const subject = String(selectedSubject.value || '').trim()
  const chapter = String(selectedChapter.value || '').trim()
  const section = String(selectedSection.value || '').trim()
  const keyword = String(searchKeyword.value || '').trim()

  if (subject) params.set('subject', subject)
  if (chapter) params.set('chapter', chapter)
  if (section) params.set('section', section)
  if (keyword) params.set('keyword', keyword)

  params.set('direction', displayDirection.value || 'both')
  params.set('layers', String(displayLayers.value || 3))
  params.set('includeHierarchy', 'true')

  return params
}

// ============ 从后端获取 graph 数据 ============
async function fetchGraphData() {
  const params = buildGraphQueryParams()
  const url = `${API_BASE_URL}/graph?${params.toString()}`
  const response = await fetch(url, {
    method: 'GET',
    headers: { ...getAuthHeader() }
  })
  if (!response.ok) throw new Error(`API Error: ${response.status}`)
  const data = await response.json()
  return transformGraphResponse(data)
}

// ============ 响应式数据 ============
const chartContainer = ref(null)
let chart = null

const allData = ref({ nodes: [], links: [] })
const isLoading = ref(true)
const errorMsg = ref('')

// 左侧筛选项
const selectedSubject = ref('')
const selectedChapter = ref('')
const selectedSection = ref('')

const selectedLevel = ref('') // 仅前端过滤显示
const searchKeyword = ref('')

const displayDirection = ref('both')
const displayLayers = ref(3)
const centerNodeName = ref('图谱')

// 缩放
const currentZoom = ref(1)

// 统计
const currentNodeCount = ref(0)
const totalNodeCount = ref(0)

// 弹窗
const showModal = ref(false)
const currentNode = ref({
  id: '',
  name: '',
  desc: '',
  formula: '',
  articleLink: '',
  videoLink: ''
})

// ============ 前端显示过滤（层级/关键词“显示过滤”） ============
function getFilteredData() {
  let nodes = [...allData.value.nodes]
  let links = [...allData.value.links]

  // 1) 层级过滤（基于 label/type）
  if (selectedLevel.value) {
    const want = selectedLevel.value.toLowerCase()

    const keepIds = new Set(
      nodes
        .filter((n) => {
          const label = String(n.label || '').toLowerCase()
          const type = String(n.type || '').toLowerCase()
          // 兼容：Concept/Subject/Chapter/Section 或 type=Concept/Section
          if (want === 'concept') return label === 'concept' || type === 'concept'
          if (want === 'subject') return label === 'subject' || label === 'chapter'
          if (want === 'chapter') return label === 'chapter'
          if (want === 'section') return label === 'section' || type === 'section'
          return true
        })
        .map((n) => n.id)
    )

    nodes = nodes.filter((n) => keepIds.has(n.id))
    links = links.filter((l) => keepIds.has(l.source) && keepIds.has(l.target))
  }

  // 2) 关键词过滤（只是“显示过滤”，不影响后端查询）
  //    若要“更准”，请用回车触发 traceBySearchKeyword()，走后端扩展图
  if (searchKeyword.value) {
    const kw = searchKeyword.value.toLowerCase()
    const matchedIds = nodes
      .filter((n) => String(n.name || '').toLowerCase().includes(kw))
      .map((n) => n.id)

    if (matchedIds.length > 0) {
      const expanded = new Set(matchedIds)

      for (let i = 0; i < displayLayers.value; i++) {
        const next = new Set(expanded)

        if (displayDirection.value !== 'up') {
          links.forEach((link) => {
            if (expanded.has(link.source)) next.add(link.target)
          })
        }
        if (displayDirection.value !== 'down') {
          links.forEach((link) => {
            if (expanded.has(link.target)) next.add(link.source)
          })
        }

        if (next.size === expanded.size) break
        expanded.clear()
        next.forEach((x) => expanded.add(x))
      }

      const ids = expanded
      nodes = nodes.filter((n) => ids.has(n.id))
      links = links.filter((l) => ids.has(l.source) && ids.has(l.target))
    }
  }

  currentNodeCount.value = nodes.length
  return { nodes, links }
}

// ============ 颜色/大小 ============
function getNodeStyle(n) {
  const label = String(n.label || '').toLowerCase()
  const type = String(n.type || '').toLowerCase()

  // 章节链（subject/chapter/section）
  if (label === 'subject' || label === 'chapter') return { color: '#3498DB', size: 34 }
  if (label === 'section' || type === 'section') return { color: '#5DADE2', size: 28 }

  // 概念节点
  return { color: '#E74C3C', size: 32 }
}

// ============ ECharts 配置 ============
function getChartOption(nodes, links) {
  const echartsNodes = nodes.map((node) => {
    const s = getNodeStyle(node)
    return {
      id: node.id,
      name: node.name,
      value: node.id,
      symbolSize: s.size,
      itemStyle: { color: s.color }
    }
  })

  const echartsLinks = links.map((link) => ({
    source: link.source,
    target: link.target,
    lineStyle: { type: 'solid', width: 2, color: '#999' }
  }))

  return {
    backgroundColor: '#f5f5f5',
    tooltip: {
      trigger: 'item',
      backgroundColor: 'rgba(0,0,0,0.8)',
      textStyle: { color: '#fff' },
      formatter: function (params) {
        if (params.dataType !== 'node') return ''
        const node = nodes.find((n) => n.id === params.data?.id)
        if (!node) return params.name
        const parts = []
        if (node.subject) parts.push(`学科：${node.subject}`)
        if (node.chapter) parts.push(`章节：${node.chapter}`)
        if (node.section) parts.push(`小节：${node.section}`)
        const meta = parts.length ? `<br/>${parts.join('<br/>')}` : ''
        return `${params.name}<br/>类型：${String(node.label || node.type || '')}${meta}`
      }
    },
    series: [
      {
        type: 'graph',
        layout: 'force',
        roam: true,
        zoom: currentZoom.value,
        animation: true,
        label: {
          show: true,
          position: 'inside',
          fontSize: 12,
          color: '#000',
          overflow: 'truncate',
          lineOverflow: 'truncate'
        },
        edgeSymbol: ['none', 'arrow'],
        edgeSymbolSize: [0, 14],
        force: {
          repulsion: 160,
          gravity: 0.12,
          edgeLength: 110,
          friction: 0.6
        },
        data: echartsNodes,
        links: echartsLinks,
        lineStyle: { color: '#999', curveness: 0.25, width: 2 },
        emphasis: {
          lineStyle: { width: 4, color: '#FF6B6B' },
          itemStyle: { borderColor: '#000', borderWidth: 2 },
          label: { color: '#000', fontSize: 14, fontWeight: 'bold' }
        }
      }
    ]
  }
}

// ============ 更新图表 ============
function updateChart() {
  if (!chart) return
  const { nodes, links } = getFilteredData()
  chart.setOption(getChartOption(nodes, links), true)
}

// ============ 弹窗逻辑 ============
function openNodeModal(nodeId) {
  const node = allData.value.nodes.find((n) => n.id === nodeId)
  if (!node) return
  currentNode.value = {
    id: node.id,
    name: node.name,
    desc: node.desc || '暂无描述',
    formula: node.formula || '',
    articleLink: node.articleLink || '',
    videoLink: node.videoLink || ''
  }
  showModal.value = true
}
function closeModal() {
  showModal.value = false
}

// ============ 事件处理 ============
function handleLevelChange() {
  updateChart()
}
function handleSearch() {
  updateChart()
}
function handleDirectionChange() {
  // 方向变化：建议走后端重查（方向会影响后端扩展）
  reloadFromBackend()
}
function handleLayersChange() {
  // 层数变化：建议走后端重查
  reloadFromBackend()
}
function handleMetaChange() {
  // subject/chapter/section 变化：走后端重查
  reloadFromBackend()
}

function showAll() {
  selectedLevel.value = ''
  searchKeyword.value = ''
  selectedSubject.value = ''
  selectedChapter.value = ''
  selectedSection.value = ''
  displayDirection.value = 'both'
  displayLayers.value = 5
  centerNodeName.value = '全部'
  currentZoom.value = 1
  reloadFromBackend()
}

function resetView() {
  if (!chart) return
  currentZoom.value = 1
  chart.dispatchAction({ type: 'restore' })
  chart.setOption({ series: [{ zoom: currentZoom.value }] }, false)
}

async function initialView() {
  // 你可以改成你最常用的学科/章节/小节默认值
  selectedSubject.value = '高等数学'
  selectedChapter.value = ''
  selectedSection.value = ''
  selectedLevel.value = ''
  searchKeyword.value = '惯性定理'
  displayDirection.value = 'both'
  displayLayers.value = 2
  centerNodeName.value = '惯性定理'
  currentZoom.value = 1
  await reloadFromBackend()
}

// ✅ 放大/缩小
function zoomIn() {
  if (!chart) return
  currentZoom.value = Math.min(currentZoom.value * 1.2, 6)
  chart.setOption({ series: [{ zoom: currentZoom.value }] }, false)
}
function zoomOut() {
  if (!chart) return
  currentZoom.value = Math.max(currentZoom.value / 1.2, 0.2)
  chart.setOption({ series: [{ zoom: currentZoom.value }] }, false)
}

function toggleFullscreen() {
  const elem = chartContainer.value
  if (!document.fullscreenElement) {
    elem.requestFullscreen?.() || elem.webkitRequestFullscreen?.()
  } else {
    document.exitFullscreen?.()
  }
}

// ✅ 回车：用 keyword 触发一次后端查询扩展图
async function traceBySearchKeyword() {
  const kw = String(searchKeyword.value || '').trim()
  if (!kw) return
  centerNodeName.value = kw
  currentZoom.value = 1
  await reloadFromBackend()
}

// ✅ 从后端重载数据并刷新图表
async function reloadFromBackend() {
  try {
    isLoading.value = true
    errorMsg.value = ''

    const data = await fetchGraphData()
    if (!data.nodes.length) {
      allData.value = { nodes: [], links: [] }
      totalNodeCount.value = 0
      currentNodeCount.value = 0
      errorMsg.value = '后端返回为空：请确认筛选条件能命中节点/关系'
      updateChart()
      return
    }

    allData.value = data
    totalNodeCount.value = allData.value.nodes.length
    updateChart()
  } catch (e) {
    console.error(e)
    errorMsg.value = '请求失败：请检查后端是否启动 /api/graph 是否已实现 / 是否需要登录 token'
  } finally {
    isLoading.value = false
  }
}

// ============ 生命周期 ============
onMounted(async () => {
  chart = echarts.init(chartContainer.value)

  // 初次加载：给一个默认视图（你可自行改）
  await initialView()

  const handleResize = () => {
    if (chart) chart.resize()
  }
  window.addEventListener('resize', handleResize)

  chart.on('click', async (params) => {
    if (params.dataType === 'node') {
      // 点击节点：弹窗
      openNodeModal(params.data?.id)

      // 同时把名字填进输入框（方便回车追踪）
      searchKeyword.value = params.name
      centerNodeName.value = params.name
    }
  })

  onUnmounted(() => {
    window.removeEventListener('resize', handleResize)
    if (chart) chart.dispose()
  })
})
</script>

<style scoped>
/* 下面样式在你原 Trace.vue 基础上尽量保持一致 */
.trace-container {
  display: flex;
  height: 100vh;
  background: #fff;
  overflow: hidden;
}

/* ============ 左侧面板 ============ */
.left-sidebar {
  width: 300px;
  background: #fff;
  box-shadow: 2px 0 8px rgba(0, 0, 0, 0.1);
  display: flex;
  flex-direction: column;
  overflow-y: auto;
  z-index: 10;
}

.sidebar-header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 20px;
  text-align: center;
  font-size: 18px;
  font-weight: bold;
  flex-shrink: 0;
}

.sidebar-header h2 {
  margin: 0;
  font-size: 18px;
}

.sidebar-content {
  padding: 20px;
  flex: 1;
  overflow-y: auto;
}

.control-group {
  margin-bottom: 20px;
}

.control-group label {
  display: block;
  font-weight: 600;
  font-size: 14px;
  color: #333;
  margin-bottom: 8px;
}

.control-group select,
.control-group input[type='text'],
.control-group input[type='range'] {
  width: 100%;
  padding: 8px 10px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 14px;
  font-family: inherit;
}

.control-group select:focus,
.control-group input[type='text']:focus {
  outline: none;
  border-color: #667eea;
  box-shadow: 0 0 0 2px rgba(102, 126, 234, 0.1);
}

.control-group input[type='range'] {
  padding: 4px;
  cursor: pointer;
  height: 6px;
}

.slider-labels {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  color: #999;
  margin-top: 4px;
}

/* 单选按钮组 */
.radio-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.radio-item {
  display: flex;
  align-items: center;
  cursor: pointer;
  font-size: 14px;
}

.radio-item input[type='radio'] {
  margin-right: 8px;
  cursor: pointer;
}

/* 快捷操作按钮 */
.button-group {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
}

.btn {
  padding: 8px 12px;
  border: none;
  border-radius: 4px;
  font-size: 13px;
  cursor: pointer;
  font-weight: 500;
  transition: all 0.3s ease;
}

.btn-primary {
  background: #667eea;
  color: white;
  grid-column: 1 / -1;
}

.btn-primary:hover {
  background: #5568d3;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
}

.btn-secondary,
.btn-tertiary {
  background: #f0f0f0;
  color: #333;
}

.btn-secondary:hover,
.btn-tertiary:hover {
  background: #e0e0e0;
}

/* 统计信息 */
.stats {
  border-top: 1px solid #eee;
  padding-top: 16px;
  margin-top: 16px;
}

.stat-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 0;
  font-size: 14px;
}

.stat-item .label {
  color: #666;
}

.stat-item .value {
  font-weight: bold;
  color: #667eea;
  font-size: 16px;
}

/* ============ 右侧主区域 ============ */
.right-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  position: relative;
  background: #f5f5f5;
}

.top-bar {
  background: rgba(255, 255, 255, 0.95);
  padding: 12px 20px;
  border-bottom: 1px solid #eee;
  font-size: 16px;
  font-weight: 600;
  color: #333;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
}

.center-node-name {
  color: #667eea;
}

.chart-container {
  flex: 1;
  position: relative;
}

/* 工具栏 */
.toolbar {
  position: absolute;
  top: 50px;
  right: 20px;
  display: flex;
  gap: 8px;
  z-index: 100;
}

.tool-btn {
  width: 36px;
  height: 36px;
  border-radius: 4px;
  background: white;
  border: 1px solid #ddd;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
  transition: all 0.3s ease;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.tool-btn:hover {
  background: #667eea;
  color: white;
  border-color: #667eea;
  transform: translateY(-2px);
}

/* 图例 */
.legend {
  position: absolute;
  bottom: 20px;
  right: 20px;
  background: rgba(255, 255, 255, 0.95);
  border-radius: 6px;
  padding: 12px 16px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  z-index: 100;
}

.legend-item {
  display: flex;
  align-items: center;
  margin: 6px 0;
  font-size: 13px;
  color: #666;
}

.legend-dot {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  margin-right: 8px;
  flex-shrink: 0;
}

.legend-dot.concept {
  background: #e74c3c;
}
.legend-dot.subject {
  background: #3498db;
}
.legend-dot.section {
  background: #5dade2;
}

/* ============ 加载状态 ============ */
.loading-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(255, 255, 255, 0.9);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  z-index: 500;
  gap: 16px;
}

.spinner {
  width: 40px;
  height: 40px;
  border: 4px solid #f3f3f3;
  border-top: 4px solid #667eea;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.loading-overlay p {
  color: #666;
  font-size: 14px;
}

/* 错误提示 */
.error-banner {
  position: absolute;
  top: 60px;
  right: 20px;
  background: #fff3cd;
  border: 1px solid #ffc107;
  color: #856404;
  padding: 12px 16px;
  border-radius: 4px;
  font-size: 13px;
  z-index: 200;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

/* ============ 弹窗 ============ */
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0,0,0,0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 999;
}

.modal-content {
  width: 520px;
  max-width: calc(100vw - 40px);
  background: #fff;
  border-radius: 10px;
  overflow: hidden;
  box-shadow: 0 8px 30px rgba(0,0,0,0.25);
}

.modal-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 14px 16px;
  border-bottom: 1px solid #eee;
}

.modal-title {
  margin: 0;
  font-size: 16px;
  font-weight: 700;
  color: #333;
}

.modal-close {
  background: transparent;
  border: none;
  cursor: pointer;
  font-size: 18px;
  line-height: 1;
}

.modal-body {
  padding: 14px 16px;
}

.modal-section {
  margin-bottom: 14px;
}

.section-title {
  margin: 0 0 8px 0;
  font-size: 14px;
  color: #333;
}

.section-desc {
  margin: 0;
  color: #555;
  line-height: 1.6;
}

.formula-box {
  background: #f7f7f7;
  border: 1px solid #eee;
  padding: 10px;
  border-radius: 6px;
  overflow: auto;
}

.link-item a {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  color: #667eea;
  text-decoration: none;
  font-weight: 600;
}

.link-item a:hover {
  text-decoration: underline;
}

.modal-footer {
  padding: 12px 16px;
  border-top: 1px solid #eee;
  display: flex;
  justify-content: flex-end;
}

.btn-close {
  background: #667eea;
  color: #fff;
  border: none;
  padding: 8px 14px;
  border-radius: 6px;
  cursor: pointer;
}
.btn-close:hover {
  background: #5568d3;
}
</style>
