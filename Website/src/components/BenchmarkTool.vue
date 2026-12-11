<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { Activity, ChartNoAxesCombined, Info, Zap } from 'lucide-vue-next'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { BarChart as EBarChart } from 'echarts/charts'
import { GridComponent, LegendComponent, TooltipComponent } from 'echarts/components'
import VChart from 'vue-echarts'
import { fetchBenchmarks } from '../api'
import type { Benchmark } from '../types'

use([CanvasRenderer, EBarChart, GridComponent, LegendComponent, TooltipComponent])

type Metric = 'fps' | 'latency_ms' | 'power_w' | 'memory_mb'

const metricLabels: Record<Metric, string> = {
  fps: 'Throughput (FPS)',
  latency_ms: 'Latency (ms)',
  power_w: 'Power (W)',
  memory_mb: 'Memory (MB)',
}

const colors = ['#7ED321', '#4CAF50', '#2E7D32', '#A5D06A', '#66BB6A']

const rows = ref<Benchmark[]>([])
const platform = ref('all')
const task = ref('all')
const model = ref('all')
const metric = ref<Metric>('fps')
const loaded = ref(false)

onMounted(() => {
  fetchBenchmarks().then((response) => {
    rows.value = response.items
    loaded.value = true
  })
})

const platforms = computed(() => [...new Set(rows.value.map((item) => item.platform_name))])
const tasks = computed(() => [...new Set(rows.value.map((item) => item.task))])
const models = computed(() => [...new Set(rows.value.map((item) => item.model_name))])

const filtered = computed(() =>
  rows.value.filter(
    (item) =>
      (platform.value === 'all' || item.platform_name === platform.value) &&
      (task.value === 'all' || item.task === task.value) &&
      (model.value === 'all' || item.model_name === model.value),
  ),
)

const chartModels = computed(() => [...new Set(filtered.value.map((item) => item.model_name))])

const chartSeries = computed(() =>
  platforms.value
    .filter((name) => platform.value === 'all' || name === platform.value)
    .map((name, index) => ({
      name: name.replace(' SOM', ''),
      color: colors[index % colors.length],
      data: chartModels.value.map((modelName) => {
        const match = filtered.value.find((item) => item.platform_name === name && item.model_name === modelName)
        return match ? Number(match[metric.value].toFixed(1)) : 0
      }),
    })),
)

const option = computed(() => ({
  tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
  legend: {
    data: chartSeries.value.map((item) => item.name),
    bottom: 0,
    textStyle: { color: '#60705c', fontSize: 11 },
  },
  grid: { left: 56, right: 16, top: 20, bottom: 56 },
  xAxis: {
    type: 'category',
    data: chartModels.value,
    axisLabel: { color: '#7a8a74', fontSize: 10 },
    axisLine: { lineStyle: { color: '#e3efd8' } },
  },
  yAxis: {
    type: 'value',
    name: metricLabels[metric.value],
    nameTextStyle: { color: '#9aa894', fontSize: 10 },
    axisLabel: { color: '#7a8a74', fontSize: 10 },
    splitLine: { lineStyle: { color: '#e8f2dd', type: 'dashed' } },
  },
  series: chartSeries.value.map((item) => ({
    name: item.name,
    type: 'bar',
    data: item.data,
    barMaxWidth: 28,
    itemStyle: { color: item.color, borderRadius: [5, 5, 0, 0] },
  })),
}))
</script>

<template>
  <section id="benchmark" class="bg-gradient-to-b from-transparent via-[#f0f8e6]/60 to-transparent py-[70px] sm:py-[88px]">
    <div class="mx-auto max-w-[1280px] px-6">
      <div class="mb-10 flex flex-col gap-6 lg:flex-row lg:items-end lg:justify-between">
        <div class="max-w-[680px]">
          <p class="text-[12px] font-bold uppercase tracking-[0.26em] text-brand-deep">Benchmark Studio</p>
          <h2 class="mt-3.5 text-[28px] font-bold leading-tight tracking-[-0.02em] sm:text-[40px]">
            Compare performance, side by side.
          </h2>
          <p class="mt-4 text-[16px] leading-[1.75] text-[#60705c]">
            Filter by module, task and model to see how each Genio SOM handles real inference workloads.
          </p>
        </div>
        <div class="inline-flex items-center gap-2 self-start rounded-full border border-[#f3d9a4] bg-[#fff8e9] px-4 py-2 text-[12px] font-semibold text-[#936314]">
          <Info :size="16" />
          Sample Data — replace with your measurements
        </div>
      </div>

      <div class="glass rounded-[30px] p-6 sm:p-7">
        <div class="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <label class="block">
            <span class="mb-2 block text-[11px] font-bold uppercase tracking-[0.12em] text-[#7a8a74]">Module</span>
            <select v-model="platform" aria-label="Filter by module" class="w-full cursor-pointer rounded-xl border border-lime-100 bg-white px-3.5 py-3 text-sm font-medium text-[#33422f] outline-none transition focus:border-brand-lime focus:ring-2 focus:ring-brand-lime/20">
              <option value="all">All Genio SOMs</option>
              <option v-for="name in platforms" :key="name" :value="name">{{ name }}</option>
            </select>
          </label>
          <label class="block">
            <span class="mb-2 block text-[11px] font-bold uppercase tracking-[0.12em] text-[#7a8a74]">Task</span>
            <select v-model="task" aria-label="Filter by task" class="w-full cursor-pointer rounded-xl border border-lime-100 bg-white px-3.5 py-3 text-sm font-medium text-[#33422f] outline-none transition focus:border-brand-lime focus:ring-2 focus:ring-brand-lime/20">
              <option value="all">All Tasks</option>
              <option v-for="name in tasks" :key="name" :value="name">{{ name }}</option>
            </select>
          </label>
          <label class="block">
            <span class="mb-2 block text-[11px] font-bold uppercase tracking-[0.12em] text-[#7a8a74]">Model</span>
            <select v-model="model" aria-label="Filter by model" class="w-full cursor-pointer rounded-xl border border-lime-100 bg-white px-3.5 py-3 text-sm font-medium text-[#33422f] outline-none transition focus:border-brand-lime focus:ring-2 focus:ring-brand-lime/20">
              <option value="all">All Models</option>
              <option v-for="name in models" :key="name" :value="name">{{ name }}</option>
            </select>
          </label>
          <label class="block">
            <span class="mb-2 block text-[11px] font-bold uppercase tracking-[0.12em] text-[#7a8a74]">Metric</span>
            <select v-model="metric" aria-label="Select metric" class="w-full cursor-pointer rounded-xl border border-lime-100 bg-white px-3.5 py-3 text-sm font-medium text-[#33422f] outline-none transition focus:border-brand-lime focus:ring-2 focus:ring-brand-lime/20">
              <option value="fps">Throughput (FPS)</option>
              <option value="latency_ms">Latency (ms)</option>
              <option value="power_w">Power (W)</option>
              <option value="memory_mb">Memory (MB)</option>
            </select>
          </label>
        </div>

        <div class="mt-7 grid gap-6 lg:grid-cols-[1.15fr_.85fr]">
          <div class="min-w-0 rounded-2xl border border-lime-100 bg-gradient-to-br from-white to-[#f4fbeb] p-4">
            <div class="inline-flex items-center gap-2 text-sm font-semibold text-[#46563f]">
              <ChartNoAxesCombined :size="16" class="text-brand-green" />
              {{ metricLabels[metric] }} by model
            </div>
            <VChart v-if="loaded && filtered.length" :option="option" class="mt-3 h-[320px] w-full" autoresize />
            <div v-else class="flex h-[320px] items-center justify-center text-sm text-[#9aa894]">Loading benchmark data…</div>
          </div>

          <div class="min-w-0 overflow-hidden rounded-2xl border border-lime-100">
            <div class="flex items-center justify-between border-b border-lime-100 bg-[#f4fbeb] px-4 py-3.5">
              <span class="inline-flex items-center gap-2 text-sm font-semibold text-[#46563f]">
                <Activity :size="16" class="text-brand-green" />
                Raw results
              </span>
              <span class="text-[11px] text-[#7a8a74]">{{ filtered.length }} rows</span>
            </div>
            <div class="max-h-[340px] overflow-auto">
              <table class="w-full border-collapse text-[12px]">
                <thead class="sticky top-0 z-[2] bg-white/95">
                  <tr class="text-left font-semibold text-[#7a8a74]">
                    <th class="px-3 py-2.5">Module</th>
                    <th class="px-3 py-2.5">Model</th>
                    <th class="px-3 py-2.5 text-right">FPS</th>
                    <th class="px-3 py-2.5 text-right">ms</th>
                    <th class="px-3 py-2.5 text-right">W</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="item in filtered" :key="item.id" class="transition-colors hover:bg-[#f6fbf0]">
                    <td class="border-t border-[#f0f7e8] px-3 py-2.5 font-semibold text-[#33422f]">{{ item.platform_name.replace(' SOM', '') }}</td>
                    <td class="border-t border-[#f0f7e8] px-3 py-2.5 text-[#556450]">{{ item.model_name }}</td>
                    <td class="border-t border-[#f0f7e8] px-3 py-2.5 text-right font-bold text-brand-deep">{{ item.fps.toFixed(1) }}</td>
                    <td class="border-t border-[#f0f7e8] px-3 py-2.5 text-right text-[#556450]">{{ item.latency_ms.toFixed(1) }}</td>
                    <td class="border-t border-[#f0f7e8] px-3 py-2.5 text-right text-[#556450]">{{ item.power_w.toFixed(1) }}</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>

        <div class="mt-6 flex flex-wrap gap-x-6 gap-y-2 border-t border-lime-100 pt-5 text-[12px] text-[#7a8a74]">
          <span class="inline-flex items-center gap-1.5"><Zap :size="14" class="text-brand-green" /> INT8 quantized · TFLite runtime</span>
          <span>Measured on 2026-11-25</span>
          <span>All figures are illustrative sample values.</span>
        </div>
      </div>
    </div>
  </section>
</template>
