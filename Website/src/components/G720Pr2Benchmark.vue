<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import {
  Activity,
  ChartNoAxesCombined,
  CheckCircle2,
  Cpu,
  Database,
  FlaskConical,
  Info,
  Layers,
  Search,
  TriangleAlert,
} from 'lucide-vue-next'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { BarChart as EBarChart } from 'echarts/charts'
import { GridComponent, LegendComponent, TooltipComponent } from 'echarts/components'
import VChart from 'vue-echarts'
import {
  g720Pr2Deviations,
  g720Pr2Details,
  g720Pr2Notes,
  g720Pr2Overview,
  g720Pr2Sources,
} from '../data/g720Pr2'
import type { Pr2Metric } from '../data/g720Pr2'

use([CanvasRenderer, EBarChart, GridComponent, LegendComponent, TooltipComponent])

type Category = 'all' | 'llm' | 'vlm' | 'asr'
type ChartKey = 'decode' | 'prompt' | 'promptInclVision' | 'vit' | 'ttft'

const categories: { value: Category; label: string }[] = [
  { value: 'all', label: 'All models' },
  { value: 'llm', label: 'LLM' },
  { value: 'vlm', label: 'VLM' },
  { value: 'asr', label: 'ASR' },
]

const chartKeys: { value: ChartKey; label: string; hint: string }[] = [
  { value: 'decode', label: 'Decode (tok/s)', hint: 'A1 Decode mean across three measured runs.' },
  { value: 'prompt', label: 'Prompt Mode (tok/s)', hint: 'Raw runner prompt metric. VLM definitions differ; see source notes.' },
  { value: 'promptInclVision', label: 'Prompt incl. vision (tok/s)', hint: 'VLM-only; includes the vision step where reported.' },
  { value: 'vit', label: 'ViT / encoder (ms)', hint: 'A4 ViT for VLMs, B1 encoder for Whisper ASR.' },
  { value: 'ttft', label: 'TTFT runner (ms)', hint: 'Runner-reported time to first token.' },
]

const category = ref<Category>('all')
const query = ref('')
const chartKey = ref<ChartKey>('decode')
const selectedModel = ref(g720Pr2Overview[0]?.model ?? '')

const categoryLabel = (value: string) =>
  ({ llm: 'LLM', vlm: 'VLM', asr: 'ASR' } as Record<string, string>)[value] ?? value.toUpperCase()

const numeric = (value: string | undefined) => {
  if (!value || value === '—') return null
  const parsed = Number.parseFloat(value)
  return Number.isFinite(parsed) ? parsed : null
}

const signed = (value: string) => {
  const parsed = numeric(value)
  if (parsed === null) return '—'
  return `${parsed > 0 ? '+' : ''}${parsed.toFixed(2)}%`
}

const deltaClass = (value: string) => {
  const parsed = numeric(value)
  if (parsed === null) return 'text-[#9aa894]'
  if (parsed > 0) return 'text-[#2E7D32]'
  if (parsed < 0) return 'text-[#b45309]'
  return 'text-[#556450]'
}

const filtered = computed(() => {
  const needle = query.value.trim().toLowerCase()
  return g720Pr2Overview.filter(
    (row) =>
      (category.value === 'all' || row.category === category.value) &&
      (!needle || row.model.toLowerCase().includes(needle)),
  )
})

const selectedDetail = computed(() => g720Pr2Details.find((item) => item.model === selectedModel.value))
const selectedDeviation = computed(() => g720Pr2Deviations.find((item) => item.model === selectedModel.value))

watch(filtered, (rows) => {
  if (rows.length && !rows.some((row) => row.model === selectedModel.value)) {
    selectedModel.value = rows[0].model
  }
})

function selectModel(model: string) {
  selectedModel.value = model
  if (typeof document !== 'undefined') {
    document.getElementById('pr2-detail')?.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }
}

function matchesMetric(name: string, key: ChartKey) {
  if (key === 'decode') return name.startsWith('A1 Decode')
  if (key === 'prompt') return name === 'A3 Prompt Mode (tok/s)'
  if (key === 'promptInclVision') return name === 'A3 incl. vision (tok/s)'
  if (key === 'vit') return name.startsWith('A4 ViT') || name.startsWith('B1 encoder')
  return name.startsWith('A5 TTFT runner')
}

function metricValue(metric: Pr2Metric | undefined, field: 'current' | 'yiouPr2' | 'mtk') {
  return metric ? numeric(metric[field]) : null
}

const chartRows = computed(() =>
  filtered.value
    .map((row) => {
      const detail = g720Pr2Details.find((item) => item.model === row.model)
      const metric = detail?.metrics.find((item) => matchesMetric(item.metric, chartKey.value))
      return {
        model: row.model,
        current: metricValue(metric, 'current'),
        yiou: metricValue(metric, 'yiouPr2'),
        mtk: metricValue(metric, 'mtk'),
      }
    })
    .filter((row) => row.current !== null || row.yiou !== null || row.mtk !== null),
)

const chartMeta = computed(() => chartKeys.find((item) => item.value === chartKey.value) ?? chartKeys[0])

const chartSeries = computed(() => [
  { name: '本次实测', color: '#2E7D32', data: chartRows.value.map((row) => row.current) },
  { name: 'YIOU PR2', color: '#7ED321', data: chartRows.value.map((row) => row.yiou) },
  { name: 'MTK 发布', color: '#A5D06A', data: chartRows.value.map((row) => row.mtk) },
])

const chartOption = computed(() => ({
  tooltip: {
    trigger: 'axis',
    axisPointer: { type: 'shadow' },
    valueFormatter: (value: number | null) => (value === null ? '—' : value.toFixed(2)),
  },
  legend: {
    data: chartSeries.value.map((item) => item.name),
    bottom: 0,
    textStyle: { color: '#60705c', fontSize: 11 },
  },
  grid: { left: 58, right: 18, top: 18, bottom: 62 },
  xAxis: {
    type: 'category',
    data: chartRows.value.map((row) => row.model),
    axisLabel: { color: '#7a8a74', fontSize: 10, rotate: 28 },
    axisLine: { lineStyle: { color: '#e3efd8' } },
  },
  yAxis: {
    type: 'value',
    name: chartMeta.value.label,
    nameTextStyle: { color: '#9aa894', fontSize: 10 },
    axisLabel: { color: '#7a8a74', fontSize: 10 },
    splitLine: { lineStyle: { color: '#e8f2dd', type: 'dashed' } },
  },
  series: chartSeries.value.map((item) => ({
    name: item.name,
    type: 'bar',
    data: item.data,
    barMaxWidth: 22,
    itemStyle: { color: item.color, borderRadius: [5, 5, 0, 0] },
  })),
}))

const stats = computed(() => [
  { label: 'Models', value: String(g720Pr2Overview.length), hint: 'LLM · VLM · ASR' },
  { label: 'Image', value: 'PR2', hint: 'rity v26.1-pr2 · kernel 6.6.152' },
  {
    label: 'Consistency',
    value: `${g720Pr2Overview.filter((row) => row.consistent === 'YES').length}/${g720Pr2Overview.length}`,
    hint: 'three-run answer agreement',
  },
  { label: 'Deviations', value: String(g720Pr2Deviations.length), hint: 'documented, not silently replaced' },
])
</script>

<template>
  <section id="pr2-benchmark" class="border-t border-lime-100/70 bg-white/40 py-[70px] sm:py-[88px]">
    <div class="mx-auto max-w-[1280px] px-6">
      <div class="mb-8 flex flex-col gap-5 lg:flex-row lg:items-end lg:justify-between">
        <div class="max-w-[760px]">
          <p class="text-[12px] font-bold uppercase tracking-[0.26em] text-brand-deep">Genio 720 EVK · Measured Data</p>
          <h2 class="mt-3.5 text-[28px] font-bold leading-tight tracking-[-0.02em] sm:text-[40px]">
            G720 EVK PR2 Benchmark
          </h2>
          <p class="mt-4 text-[16px] leading-[1.75] text-[#60705c]">
            15 LLM / VLM / ASR models measured on <span class="font-semibold text-brand-deep">rity v26.1-pr2</span>,
            with one warm-up run and three measured runs. Compare the current results against YIOU PR2 and MTK
            published figures, including definition mismatches and deviation cases.
          </p>
        </div>
        <div class="inline-flex items-center gap-2 self-start rounded-full border border-lime-200 bg-[#f4fbeb] px-4 py-2 text-[12px] font-semibold text-brand-deep">
          <CheckCircle2 :size="16" class="text-brand-green" />
          Answers consistent across 3 runs
        </div>
      </div>

      <div class="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <div v-for="item in stats" :key="item.label" class="glass rounded-2xl p-5">
          <p class="text-[11px] font-bold uppercase tracking-[0.14em] text-[#8a9a83]">{{ item.label }}</p>
          <p class="mt-2 text-[28px] font-bold leading-none text-brand-deep">{{ item.value }}</p>
          <p class="mt-2 text-[12px] text-[#7a8a74]">{{ item.hint }}</p>
        </div>
      </div>

      <div class="glass mt-6 rounded-[28px] p-6 sm:p-7">
        <div class="flex flex-wrap items-center gap-2 text-sm font-semibold text-[#46563f]">
          <Database :size="17" class="text-brand-green" />
          Data sources & comparison caveats
        </div>
        <div class="mt-4 overflow-x-auto">
          <table class="w-full min-w-[760px] border-collapse text-[12px]">
            <thead>
              <tr class="text-left font-bold uppercase tracking-[0.08em] text-[#8a9a83]">
                <th class="px-3 py-2.5">Source</th>
                <th class="px-3 py-2.5">Image</th>
                <th class="px-3 py-2.5">Kernel</th>
                <th class="px-3 py-2.5">Description</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="source in g720Pr2Sources" :key="source.source" class="transition-colors hover:bg-[#f6fbf0]">
                <td class="border-t border-[#eef6e5] px-3 py-3 font-semibold text-brand-deep">{{ source.source }}</td>
                <td class="border-t border-[#eef6e5] px-3 py-3 font-mono text-[11px] text-[#556450]">{{ source.image }}</td>
                <td class="border-t border-[#eef6e5] px-3 py-3 font-mono text-[11px] text-[#556450]">{{ source.kernel }}</td>
                <td class="border-t border-[#eef6e5] px-3 py-3 leading-relaxed text-[#556450]">{{ source.note }}</td>
              </tr>
            </tbody>
          </table>
        </div>
        <div class="mt-5 grid gap-3 lg:grid-cols-3">
          <div
            v-for="(note, index) in g720Pr2Notes"
            :key="index"
            class="flex gap-2.5 rounded-xl border border-[#f3d9a4] bg-[#fff8e9] p-3.5 text-[12px] leading-[1.65] text-[#7a5a1e]"
          >
            <TriangleAlert :size="15" class="mt-0.5 shrink-0 text-[#c2871f]" />
            <span>{{ note }}</span>
          </div>
        </div>
      </div>

      <div class="glass mt-6 rounded-[30px] p-6 sm:p-7">
        <div class="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          <label class="block">
            <span class="mb-2 block text-[11px] font-bold uppercase tracking-[0.12em] text-[#7a8a74]">Category</span>
            <select
              v-model="category"
              aria-label="Filter PR2 results by category"
              class="w-full cursor-pointer rounded-xl border border-lime-100 bg-white px-3.5 py-3 text-sm font-medium text-[#33422f] outline-none transition focus:border-brand-lime focus:ring-2 focus:ring-brand-lime/20"
            >
              <option v-for="item in categories" :key="item.value" :value="item.value">{{ item.label }}</option>
            </select>
          </label>
          <label class="block">
            <span class="mb-2 block text-[11px] font-bold uppercase tracking-[0.12em] text-[#7a8a74]">Chart metric</span>
            <select
              v-model="chartKey"
              aria-label="Select PR2 chart metric"
              class="w-full cursor-pointer rounded-xl border border-lime-100 bg-white px-3.5 py-3 text-sm font-medium text-[#33422f] outline-none transition focus:border-brand-lime focus:ring-2 focus:ring-brand-lime/20"
            >
              <option v-for="item in chartKeys" :key="item.value" :value="item.value">{{ item.label }}</option>
            </select>
          </label>
          <label class="block">
            <span class="mb-2 block text-[11px] font-bold uppercase tracking-[0.12em] text-[#7a8a74]">Search model</span>
            <div class="relative">
              <Search :size="16" class="absolute left-3.5 top-1/2 -translate-y-1/2 text-[#9aa894]" />
              <input
                v-model="query"
                type="search"
                placeholder="e.g. qwen3.5"
                aria-label="Search PR2 models"
                class="w-full rounded-xl border border-lime-100 bg-white py-3 pl-10 pr-3.5 text-sm font-medium text-[#33422f] outline-none transition placeholder:text-[#a8b5a1] focus:border-brand-lime focus:ring-2 focus:ring-brand-lime/20"
              />
            </div>
          </label>
        </div>

        <div class="mt-6 grid gap-6 lg:grid-cols-[1.3fr_.7fr]">
          <div class="min-w-0 rounded-2xl border border-lime-100 bg-gradient-to-br from-white to-[#f4fbeb] p-4">
            <div class="flex flex-wrap items-center justify-between gap-2">
              <div class="inline-flex items-center gap-2 text-sm font-semibold text-[#46563f]">
                <ChartNoAxesCombined :size="16" class="text-brand-green" />
                {{ chartMeta.label }}
              </div>
              <span class="text-[11px] text-[#8a9a83]">{{ chartRows.length }} comparable models</span>
            </div>
            <p class="mt-1.5 text-[12px] leading-relaxed text-[#8a9a83]">{{ chartMeta.hint }}</p>
            <VChart v-if="chartRows.length" :option="chartOption" class="mt-3 h-[340px] w-full" autoresize />
            <div v-else class="flex h-[340px] items-center justify-center text-sm text-[#9aa894]">
              No comparable values for this filter and metric.
            </div>
          </div>

          <div class="min-w-0 rounded-2xl border border-lime-100">
            <div class="flex items-center justify-between border-b border-lime-100 bg-[#f4fbeb] px-4 py-3.5">
              <span class="inline-flex items-center gap-2 text-sm font-semibold text-[#46563f]">
                <Layers :size="16" class="text-brand-green" />
                Model detail
              </span>
              <span class="text-[11px] text-[#7a8a74]">{{ filtered.length }} models</span>
            </div>
            <div class="max-h-[414px] overflow-auto p-2">
              <button
                v-for="row in filtered"
                :key="row.model"
                type="button"
                class="mb-1 flex w-full items-center justify-between gap-3 rounded-xl px-3 py-2.5 text-left transition-colors"
                :class="row.model === selectedModel ? 'bg-brand-deep text-white' : 'hover:bg-[#f6fbf0] text-[#46563f]'"
                @click="selectedModel = row.model"
              >
                <span class="min-w-0">
                  <span class="block truncate text-[13px] font-semibold">{{ row.model }}</span>
                  <span
                    class="block text-[11px]"
                    :class="row.model === selectedModel ? 'text-white/70' : 'text-[#9aa894]'"
                  >
                    {{ categoryLabel(row.category) }} · {{ row.decode }} tok/s
                  </span>
                </span>
                <span
                  class="shrink-0 rounded-full px-2 py-1 text-[10px] font-bold"
                  :class="row.model === selectedModel ? 'bg-white/15 text-white' : 'bg-[#f0f8e6] text-brand-deep'"
                >
                  {{ row.promptMode }}
                </span>
              </button>
              <p v-if="!filtered.length" class="px-3 py-8 text-center text-sm text-[#9aa894]">No models match this filter.</p>
            </div>
          </div>
        </div>
      </div>

      <div class="glass mt-6 overflow-hidden rounded-[30px]">
        <div class="flex flex-wrap items-center justify-between gap-3 border-b border-lime-100 bg-[#f4fbeb] px-6 py-4">
          <div class="inline-flex items-center gap-2 text-sm font-semibold text-[#46563f]">
            <Activity :size="16" class="text-brand-green" />
            Cross-model overview
          </div>
          <span class="text-[11px] font-medium text-[#7a8a74]">
            delta_pct vs MTK published values · {{ filtered.length }} rows
          </span>
        </div>
        <div class="overflow-x-auto">
          <table class="w-full min-w-[980px] border-collapse text-[12px]">
            <thead class="bg-white/95">
              <tr class="text-left font-bold uppercase tracking-[0.06em] text-[#8a9a83]">
                <th class="px-4 py-3">Model</th>
                <th class="px-4 py-3">Type</th>
                <th class="px-4 py-3 text-right">Decode (tok/s)</th>
                <th class="px-4 py-3 text-right">Δ MTK</th>
                <th class="px-4 py-3 text-right">Prompt (tok/s)</th>
                <th class="px-4 py-3">Mode</th>
                <th class="px-4 py-3 text-right">Δ MTK</th>
                <th class="px-4 py-3 text-right">ViT (ms)</th>
                <th class="px-4 py-3 text-center">Answers</th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="row in filtered"
                :key="row.model"
                class="cursor-pointer transition-colors hover:bg-[#f6fbf0]"
                :class="row.model === selectedModel ? 'bg-[#f0f8e6]' : ''"
                @click="selectModel(row.model)"
              >
                <td class="border-t border-[#f0f7e8] px-4 py-3 font-bold text-brand-deep">{{ row.model }}</td>
                <td class="border-t border-[#f0f7e8] px-4 py-3">
                  <span class="rounded-full bg-[#eaf5dc] px-2.5 py-1 text-[10px] font-bold text-brand-deep">
                    {{ categoryLabel(row.category) }}
                  </span>
                </td>
                <td class="border-t border-[#f0f7e8] px-4 py-3 text-right font-bold text-[#33422f]">{{ row.decode }}</td>
                <td class="border-t border-[#f0f7e8] px-4 py-3 text-right font-semibold" :class="deltaClass(row.decodeDelta)">
                  {{ signed(row.decodeDelta) }}
                </td>
                <td class="border-t border-[#f0f7e8] px-4 py-3 text-right font-bold text-[#33422f]">{{ row.prompt }}</td>
                <td class="border-t border-[#f0f7e8] px-4 py-3 text-[#556450]">{{ row.promptMode }}</td>
                <td class="border-t border-[#f0f7e8] px-4 py-3 text-right font-semibold" :class="deltaClass(row.promptDelta)">
                  {{ signed(row.promptDelta) }}
                </td>
                <td class="border-t border-[#f0f7e8] px-4 py-3 text-right text-[#556450]">{{ row.vit }}</td>
                <td class="border-t border-[#f0f7e8] px-4 py-3 text-center">
                  <span v-if="row.consistent === 'YES'" class="inline-flex items-center gap-1 font-bold text-brand-deep">
                    <CheckCircle2 :size="13" /> YES
                  </span>
                  <span v-else class="text-[#9aa894]">{{ row.consistent }}</span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <div v-if="selectedDetail" id="pr2-detail" class="glass mt-6 rounded-[30px] p-6 sm:p-7">
        <div class="flex flex-col gap-4 lg:flex-row lg:items-start lg:justify-between">
          <div>
            <p class="text-[11px] font-bold uppercase tracking-[0.14em] text-[#8a9a83]">Selected model</p>
            <h3 class="mt-2 text-[24px] font-bold tracking-[-0.02em] text-brand-deep sm:text-[30px]">
              {{ selectedDetail.model }}
            </h3>
            <p class="mt-2 text-[13px] text-[#7a8a74]">
              {{ categoryLabel(selectedDetail.category) }} · {{ selectedDetail.status }} ·
              {{ selectedDetail.runner || 'runner not recorded' }}
            </p>
          </div>
          <div class="flex flex-wrap gap-2">
            <span class="rounded-full border border-lime-100 bg-white px-3 py-1.5 text-[11px] font-semibold text-[#556450]">
              max_tokens {{ selectedDetail.maxTokens || '—' }}
            </span>
            <span class="rounded-full border border-lime-100 bg-white px-3 py-1.5 text-[11px] font-semibold text-[#556450]">
              preformatter {{ selectedDetail.preformatter || '—' }}
            </span>
            <span v-if="selectedDetail.mtkPromptMode" class="rounded-full border border-[#f3d9a4] bg-[#fff8e9] px-3 py-1.5 text-[11px] font-semibold text-[#936314]">
              MTK mode {{ selectedDetail.mtkPromptMode }}
            </span>
            <span class="rounded-full border border-lime-100 bg-white px-3 py-1.5 text-[11px] font-semibold text-brand-deep">
              answers {{ selectedDetail.consistency }}
            </span>
          </div>
        </div>

        <div v-if="selectedDetail.deviation" class="mt-5 flex gap-2.5 rounded-xl border border-[#f3d9a4] bg-[#fff8e9] p-4 text-[12px] leading-[1.7] text-[#7a5a1e]">
          <Info :size="16" class="mt-0.5 shrink-0 text-[#c2871f]" />
          <span><span class="font-bold">Deviation:</span> {{ selectedDetail.deviation }}</span>
        </div>
        <div v-if="selectedDetail.knownIssue" class="mt-4 flex gap-2.5 rounded-xl border border-lime-100 bg-[#f4fbeb] p-4 text-[12px] leading-[1.7] text-[#556450]">
          <Cpu :size="16" class="mt-0.5 shrink-0 text-brand-green" />
          <span><span class="font-bold text-brand-deep">Known issue:</span> {{ selectedDetail.knownIssue }}</span>
        </div>

        <div class="mt-6 overflow-x-auto rounded-2xl border border-lime-100">
          <table class="w-full min-w-[860px] border-collapse text-[12px]">
            <thead class="bg-[#f4fbeb]">
              <tr class="text-left font-bold uppercase tracking-[0.06em] text-[#8a9a83]">
                <th class="px-3 py-3">Metric</th>
                <th class="px-3 py-3 text-right">Measured (mean)</th>
                <th class="px-3 py-3 text-right">min–max (n)</th>
                <th class="px-3 py-3 text-right">YIOU PR2</th>
                <th class="px-3 py-3 text-right">vs YIOU</th>
                <th class="px-3 py-3 text-right">MTK</th>
                <th class="px-3 py-3 text-right">vs MTK</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="metric in selectedDetail.metrics" :key="metric.metric" class="hover:bg-[#fafdf6]">
                <td class="border-t border-[#f0f7e8] px-3 py-2.5 font-semibold text-[#33422f]">{{ metric.metric }}</td>
                <td class="border-t border-[#f0f7e8] px-3 py-2.5 text-right font-bold text-brand-deep">{{ metric.current }}</td>
                <td class="border-t border-[#f0f7e8] px-3 py-2.5 text-right text-[#7a8a74]">{{ metric.range }}</td>
                <td class="border-t border-[#f0f7e8] px-3 py-2.5 text-right text-[#556450]">{{ metric.yiouPr2 }}</td>
                <td class="border-t border-[#f0f7e8] px-3 py-2.5 text-right font-semibold" :class="deltaClass(metric.vsYiou)">
                  {{ metric.vsYiou }}
                </td>
                <td class="border-t border-[#f0f7e8] px-3 py-2.5 text-right text-[#556450]">{{ metric.mtk }}</td>
                <td class="border-t border-[#f0f7e8] px-3 py-2.5 text-right font-semibold" :class="deltaClass(metric.vsMtk)">
                  {{ metric.vsMtk }}
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <details v-if="selectedDetail.referenceMetrics.length" class="mt-5 rounded-2xl border border-lime-100 bg-white/70">
          <summary class="cursor-pointer px-4 py-3 text-[13px] font-semibold text-[#46563f]">
            YIOU PR2 reference metrics ({{ selectedDetail.referenceMetrics.length }})
          </summary>
          <div class="grid gap-2 border-t border-lime-100 p-4 sm:grid-cols-2 lg:grid-cols-3">
            <div
              v-for="item in selectedDetail.referenceMetrics"
              :key="item.label"
              class="rounded-xl bg-[#f7fbf2] px-3 py-2.5"
            >
              <p class="text-[11px] leading-snug text-[#7a8a74]">{{ item.label }}</p>
              <p class="mt-1 text-[13px] font-bold text-brand-deep">{{ item.value }}</p>
            </div>
          </div>
        </details>

        <div v-if="selectedDeviation" class="mt-6 rounded-2xl border border-[#f3d9a4] bg-[#fffdf7] p-5">
          <div class="flex items-center gap-2 text-sm font-bold text-[#936314]">
            <FlaskConical :size="17" />
            Deviation case · {{ selectedDeviation.model }}
          </div>
          <div class="mt-4 grid gap-4 lg:grid-cols-3">
            <div>
              <p class="text-[11px] font-bold uppercase tracking-[0.1em] text-[#a37a2c]">Problem</p>
              <p class="mt-2 text-[12px] leading-[1.75] text-[#6f5a38]">{{ selectedDeviation.problem }}</p>
            </div>
            <div>
              <p class="text-[11px] font-bold uppercase tracking-[0.1em] text-[#a37a2c]">Solution</p>
              <p class="mt-2 text-[12px] leading-[1.75] text-[#6f5a38]">{{ selectedDeviation.solution }}</p>
            </div>
            <div>
              <p class="text-[11px] font-bold uppercase tracking-[0.1em] text-[#a37a2c]">Comparability</p>
              <p class="mt-2 text-[12px] leading-[1.75] text-[#6f5a38]">{{ selectedDeviation.comparability }}</p>
            </div>
          </div>
          <div class="mt-4 overflow-x-auto">
            <table class="w-full min-w-[520px] border-collapse text-[12px]">
              <thead>
                <tr class="text-left font-bold uppercase tracking-[0.06em] text-[#a37a2c]">
                  <th class="px-3 py-2">Variant</th>
                  <th class="px-3 py-2">Exit code</th>
                  <th class="px-3 py-2">Wall clock</th>
                  <th class="px-3 py-2">Answers</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="run in selectedDeviation.runs" :key="run.variant" class="border-t border-[#f3e6c9]">
                  <td class="px-3 py-2 font-mono text-[11px] text-[#5f4b2e]">{{ run.variant }}</td>
                  <td class="px-3 py-2 text-[#5f4b2e]">{{ run.exitCode }}</td>
                  <td class="px-3 py-2 text-[#5f4b2e]">{{ run.wallClock }}</td>
                  <td class="px-3 py-2 text-[#5f4b2e]">{{ run.answers }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>

      <div class="glass mt-6 rounded-[30px] p-6 sm:p-7">
        <div class="flex flex-wrap items-center justify-between gap-3">
          <div class="inline-flex items-center gap-2 text-sm font-semibold text-[#46563f]">
            <FlaskConical :size="16" class="text-brand-green" />
            Deviation appendix
          </div>
          <span class="text-[11px] text-[#7a8a74]">Click a case to inspect its full record above</span>
        </div>
        <div class="mt-4 grid gap-4 md:grid-cols-2">
          <button
            v-for="item in g720Pr2Deviations"
            :key="item.model"
            type="button"
            class="rounded-2xl border border-[#f3e6c9] bg-[#fffdf7] p-4 text-left transition-all hover:-translate-y-0.5 hover:border-[#e7c982] hover:shadow-soft"
            @click="selectModel(item.model)"
          >
            <div class="flex items-center justify-between gap-3">
              <span class="text-[14px] font-bold text-brand-deep">{{ item.model }}</span>
              <span class="rounded-full bg-[#fff2d5] px-2.5 py-1 text-[10px] font-bold text-[#936314]">
                {{ item.runs.length }} run{{ item.runs.length === 1 ? '' : 's' }}
              </span>
            </div>
            <p class="mt-2 text-[12px] leading-[1.7] text-[#7a6a4f]">{{ item.comparability }}</p>
          </button>
        </div>
      </div>
    </div>
  </section>
</template>
