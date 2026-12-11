<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { Archive, CalendarDays, Code2, Download, FileText } from 'lucide-vue-next'
import { fetchResources } from '../api'
import type { Resource } from '../types'

const resources = ref<Resource[]>([])
const active = ref('All')

onMounted(() => {
  fetchResources().then((data) => {
    resources.value = data
  })
})

const categories = computed(() => ['All', ...new Set(resources.value.map((item) => item.category))])
const visible = computed(() =>
  active.value === 'All' ? resources.value : resources.value.filter((item) => item.category === active.value),
)

function iconFor(category: string) {
  if (category === 'BSP') return Archive
  if (category === 'SDK') return Code2
  return FileText
}
</script>

<template>
  <section id="resources" class="bg-gradient-to-b from-transparent via-[#f0f8e6]/55 to-transparent py-[70px] sm:py-[88px]">
    <div class="mx-auto max-w-[1280px] px-6">
      <div class="mb-10 flex flex-col gap-6 lg:flex-row lg:items-end lg:justify-between">
        <div class="max-w-[680px]">
          <p class="text-[12px] font-bold uppercase tracking-[0.26em] text-brand-deep">Developer Resources</p>
          <h2 class="mt-3.5 text-[28px] font-bold leading-tight tracking-[-0.02em] sm:text-[40px]">Everything you need to ship.</h2>
          <p class="mt-4 text-[16px] leading-[1.75] text-[#60705c]">
            Board support packages, AI tooling and reference documents — organized so you can get from first boot
            to production deployment quickly.
          </p>
        </div>
        <div class="flex flex-wrap gap-2">
          <button
            v-for="category in categories"
            :key="category"
            class="rounded-full border px-4 py-2 text-[12px] font-semibold transition-all duration-200"
            :class="active === category
              ? 'border-brand-deep bg-brand-deep text-white shadow-glow'
              : 'border-lime-200 bg-white/75 text-[#60705c] hover:border-brand-lime hover:text-brand-deep'"
            @click="active = category"
          >
            {{ category }}
          </button>
        </div>
      </div>

      <div class="grid gap-4">
        <article
          v-for="item in visible"
          :key="item.id"
          class="glass flex flex-col gap-4 rounded-[22px] p-5 transition-all duration-300 hover:-translate-y-0.5 hover:border-lime-200 hover:shadow-glow sm:flex-row sm:items-center"
        >
          <div class="flex h-[54px] w-[54px] shrink-0 items-center justify-center rounded-2xl bg-gradient-to-br from-[#e6f6cd] to-[#d1fae5] text-brand-deep">
            <component :is="iconFor(item.category)" :size="24" />
          </div>
          <div class="min-w-0 flex-1">
            <div class="flex flex-wrap items-center gap-2">
              <h3 class="text-[15px] font-bold">{{ item.title }}</h3>
              <span class="rounded-md bg-[#f0f8e6] px-2 py-0.5 text-[10px] font-bold uppercase text-brand-deep">{{ item.version }}</span>
            </div>
            <p class="mt-2 text-[12px] leading-[1.65] text-[#60705c]">{{ item.description }}</p>
            <div class="mt-3 flex flex-wrap gap-4 text-[11px] text-[#7a8a74]">
              <span>{{ item.file_size }}</span>
              <span class="inline-flex items-center gap-1.5"><CalendarDays :size="12" /> {{ item.updated_at }}</span>
            </div>
          </div>
          <a
            :href="item.url"
            target="_blank"
            rel="noopener noreferrer"
            class="inline-flex shrink-0 items-center justify-center gap-2 self-start rounded-full border border-lime-200 bg-white px-4 py-2 text-[12px] font-semibold text-brand-deep transition-all duration-200 hover:border-brand-deep hover:bg-brand-deep hover:text-white sm:self-center"
            :aria-label="`Download ${item.title}`"
          >
            <Download :size="14" />
            Download
          </a>
        </article>
      </div>

      <div class="mt-8 rounded-[22px] border border-dashed border-[#b7dc85] bg-white/50 p-6 text-center">
        <p class="text-[15px] font-bold">Need a custom BSP or model port?</p>
        <p class="mt-1.5 text-[12px] text-[#60705c]">Our engineering team can tailor the software stack to your SOM design and deployment target.</p>
        <a href="mailto:ai@mobiwire.com" class="mt-4 inline-flex rounded-full bg-brand-deep px-5 py-2 text-[13px] font-semibold text-white shadow-glow transition-all duration-300 hover:-translate-y-0.5 hover:bg-[#1f5d22]">
          Contact Engineering
        </a>
      </div>
    </div>
  </section>
</template>
