<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { ArrowUpRight, Cpu, ExternalLink, MemoryStick, Network, Sparkles } from 'lucide-vue-next'
import { fetchPlatforms } from '../api'
import type { Platform } from '../types'

const platforms = ref<Platform[]>([])

onMounted(() => {
  fetchPlatforms().then((data) => {
    platforms.value = data
  })
})

function tierClass(tier: string): string {
  if (tier === 'Pro') return 'bg-brand-deep text-white'
  if (tier === 'Premium') return 'bg-[#e6e8fa] text-[#3f457f]'
  if (tier === 'Value') return 'bg-[#f5f5f4] text-[#6b7280]'
  return 'bg-[#f0f8e6] text-brand-deep'
}
</script>

<template>
  <section id="platform" class="border-t border-lime-200/50 py-[70px] sm:py-[88px]">
    <div class="mx-auto max-w-[1280px] px-6">
      <div class="mx-auto mb-12 max-w-[760px] text-center">
        <p class="text-[12px] font-bold uppercase tracking-[0.26em] text-brand-deep">The Platform</p>
        <h2 class="mt-3.5 text-[28px] font-bold leading-tight tracking-[-0.02em] sm:text-[40px]">
          Five SOMs. One AI-ready stack.
        </h2>
        <p class="mt-4 text-[16px] leading-[1.75] text-[#60705c]">
          MobiWire modules pair MediaTek Genio application processors with onboard NPU acceleration, industrial I/O
          and a long-life supply chain. Our flagship builds — <strong class="font-semibold text-brand-deep">Genio Pro 5100</strong>
          and <strong class="font-semibold text-brand-deep">Genio 720</strong> — bring edge GenAI from 9 TOPS up to 53 TOPS.
        </p>
      </div>

      <div class="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
        <article
          v-for="(platform, index) in platforms"
          :key="platform.id"
          class="group glass relative flex flex-col overflow-hidden rounded-[28px] p-7 transition-all duration-300 hover:-translate-y-1.5 hover:border-lime-200 hover:shadow-glow"
          :class="index < 2 ? 'ring-1 ring-brand-lime/40' : ''"
        >
          <div class="pointer-events-none absolute -right-[60px] -top-[60px] h-[150px] w-[150px] rounded-full bg-[radial-gradient(circle,#e6f6cd,transparent_70%)] transition-transform duration-500 group-hover:scale-[1.8]"></div>

          <div class="relative flex items-start justify-between gap-3">
            <div>
              <div class="flex flex-wrap items-center gap-2">
                <span class="rounded-full px-2.5 py-0.5 text-[10px] font-bold uppercase tracking-[0.1em]" :class="tierClass(platform.tier)">
                  {{ platform.tier }}
                </span>
                <span class="rounded-full bg-white/80 px-2.5 py-0.5 text-[10px] font-semibold text-[#7a8a74]">{{ platform.process_node }}</span>
              </div>
              <p class="mt-3 text-[11px] font-bold uppercase tracking-[0.18em] text-brand-green">{{ platform.soc }}</p>
              <h3 class="mt-1 text-[21px] font-bold leading-snug">{{ platform.name }}</h3>
            </div>
            <ArrowUpRight :size="22" class="shrink-0 text-[#9ccf63] transition-transform duration-300 group-hover:translate-x-0.5 group-hover:-translate-y-0.5" />
          </div>

          <p class="relative mt-3 text-[13px] leading-[1.7] text-[#60705c]">{{ platform.description }}</p>

          <div class="relative mt-5 flex items-baseline gap-2">
            <strong class="gradient-text text-[38px] font-bold leading-none">{{ platform.npu_tops }}</strong>
            <span class="text-[13px] text-[#7a8a74]">TOPS NPU</span>
          </div>

          <div class="relative mt-5 grid gap-2.5 border-t border-lime-100 pt-4 text-[12px] leading-relaxed text-[#4f5e4b]">
            <div class="flex items-start gap-2.5"><Cpu :size="15" class="mt-0.5 shrink-0 text-brand-green" /><span>{{ platform.cpu }}</span></div>
            <div class="flex items-start gap-2.5"><MemoryStick :size="15" class="mt-0.5 shrink-0 text-brand-green" /><span>{{ platform.memory }} · {{ platform.gpu }}</span></div>
            <div class="flex items-start gap-2.5"><Sparkles :size="15" class="mt-0.5 shrink-0 text-brand-green" /><span>{{ platform.ai_detail }}</span></div>
            <div class="flex items-start gap-2.5"><Network :size="15" class="mt-0.5 shrink-0 text-brand-green" /><span>{{ platform.camera }}</span></div>
            <div class="flex items-start gap-2.5"><Network :size="15" class="mt-0.5 shrink-0 text-brand-green" /><span>{{ platform.display }}</span></div>
          </div>

          <div class="relative mt-5 rounded-2xl bg-[#f0f8e6] px-4 py-2.5 text-[12px] font-semibold text-brand-deep">
            {{ platform.highlight }}
          </div>
          <p class="relative mt-3 text-[11px] leading-relaxed text-[#7a8a74]">
            <strong class="font-semibold text-[#46563f]">Applications:</strong> {{ platform.applications }}
          </p>
          <div class="relative mt-3 flex items-center justify-between gap-3 border-t border-lime-100 pt-3 text-[11px]">
            <span class="font-semibold text-brand-deep">{{ platform.longevity }}</span>
            <a :href="platform.source_url" target="_blank" rel="noopener noreferrer" class="inline-flex items-center gap-1 font-semibold text-brand-green transition-colors hover:text-brand-deep">
              Official specs <ExternalLink :size="12" />
            </a>
          </div>
          <span class="pointer-events-none absolute bottom-1 right-5 text-[72px] font-bold leading-none text-brand-lime/[0.08]">0{{ index + 1 }}</span>
        </article>
      </div>
    </div>
  </section>
</template>
