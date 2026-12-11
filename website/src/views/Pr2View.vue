<script setup lang="ts">
import { useRouter } from 'vue-router'
import { ArrowLeft, ChevronRight, Home } from 'lucide-vue-next'
import G720Pr2Benchmark from '../components/G720Pr2Benchmark.vue'

const router = useRouter()

function goHomeSection(id = 'benchmark') {
  const navigate = router.currentRoute.value.path === '/' ? Promise.resolve() : router.push('/')
  navigate.then(() => {
    requestAnimationFrame(() => {
      document.getElementById(id)?.scrollIntoView({ behavior: 'smooth', block: 'start' })
    })
  })
}
</script>

<template>
  <div class="bg-brand-mist">
    <div class="mx-auto max-w-[1280px] px-6 pt-8">
      <nav aria-label="Breadcrumb" class="flex flex-wrap items-center gap-2 text-[12px] font-medium text-[#8a9a83]">
        <button type="button" class="inline-flex items-center gap-1.5 transition-colors hover:text-brand-deep" @click="router.push('/')">
          <Home :size="13" />
          Home
        </button>
        <ChevronRight :size="13" />
        <button type="button" class="transition-colors hover:text-brand-deep" @click="goHomeSection('benchmark')">
          Benchmark
        </button>
        <ChevronRight :size="13" />
        <span class="font-semibold text-brand-deep">PR2 Results</span>
      </nav>

      <button
        type="button"
        class="mt-5 inline-flex items-center gap-2 rounded-full border border-lime-200 bg-white px-4 py-2 text-[12px] font-semibold text-brand-deep shadow-sm transition-all hover:-translate-y-0.5 hover:border-brand-lime hover:shadow-soft"
        @click="goHomeSection('benchmark')"
      >
        <ArrowLeft :size="15" />
        Back to Benchmark Studio
      </button>
    </div>

    <G720Pr2Benchmark />
  </div>
</template>
