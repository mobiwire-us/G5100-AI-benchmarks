<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { Boxes, Play, Scan, ScanLine, Sparkles } from 'lucide-vue-next'
import { fetchDemos } from '../api'
import type { Demo } from '../types'

const demos = ref<Demo[]>([])
const icons = [ScanLine, Boxes, Sparkles, Scan]

onMounted(() => {
  fetchDemos().then((data) => {
    demos.value = data
  })
})
</script>

<template>
  <section id="demo" class="py-[70px] sm:py-[88px]">
    <div class="mx-auto max-w-[1280px] px-6">
      <div class="mx-auto mb-12 max-w-[760px] text-center">
        <p class="text-[12px] font-bold uppercase tracking-[0.26em] text-brand-deep">Demo Gallery</p>
        <h2 class="mt-3.5 text-[28px] font-bold leading-tight tracking-[-0.02em] sm:text-[40px]">See what the NPU can do.</h2>
        <p class="mt-4 text-[16px] leading-[1.75] text-[#60705c]">
          Reference applications running directly on MobiWire Genio SOMs — from perception pipelines to
          industrial inspection.
        </p>
      </div>

      <div class="grid gap-6 md:grid-cols-2">
        <article
          v-for="(demo, index) in demos"
          :key="demo.id"
          class="group glass overflow-hidden rounded-[28px] transition-all duration-300 hover:-translate-y-1.5 hover:shadow-glow"
        >
          <div class="relative h-[190px] overflow-hidden bg-gradient-to-br" :class="demo.palette">
            <div class="demo-grid-lines absolute inset-0 opacity-30"></div>
            <span class="absolute left-[34px] top-[30px] h-[96px] w-[68px] rounded-lg border-2 border-white/85 bg-white/20"></span>
            <span class="absolute right-[48px] top-[56px] h-[66px] w-[96px] rounded-lg border-2 border-white/85 bg-white/20"></span>
            <span class="absolute bottom-[28px] left-[100px] h-[58px] w-[58px] rounded-full border-2 border-white/85 bg-white/20"></span>
            <component :is="icons[index % icons.length]" :size="40" class="absolute bottom-5 right-6 text-white/75" />

            <div class="absolute inset-0 flex items-center justify-center bg-[#1b4d1f]/0 transition-colors duration-300 group-hover:bg-[#1b4d1f]/20">
              <span class="flex h-14 w-14 scale-90 items-center justify-center rounded-full bg-white/90 text-brand-deep opacity-0 transition-all duration-300 group-hover:scale-100 group-hover:opacity-100">
                <Play :size="24" />
              </span>
            </div>

            <span class="absolute left-[18px] top-[18px] rounded-full bg-white/85 px-3 py-1 text-[10px] font-bold uppercase tracking-[0.12em] text-brand-deep backdrop-blur-md">
              {{ demo.task }}
            </span>
          </div>

          <div class="p-6">
            <div class="flex items-start justify-between gap-3">
              <h3 class="text-[17px] font-bold">{{ demo.title }}</h3>
              <span class="whitespace-nowrap rounded-lg bg-[#f0f8e6] px-2.5 py-1 text-[11px] font-bold text-brand-deep">{{ demo.model_name }}</span>
            </div>
            <p class="mt-3 text-[13px] leading-[1.7] text-[#60705c]">{{ demo.description }}</p>
            <div class="mt-5 flex flex-wrap justify-between gap-2 border-t border-lime-100 pt-4 text-[12px] text-[#7a8a74]">
              <span>Runs on <strong class="font-semibold text-[#46563f]">{{ demo.platform_name }}</strong></span>
              <span class="font-bold text-brand-deep">{{ demo.metric }}</span>
            </div>
          </div>
        </article>
      </div>
    </div>
  </section>
</template>
