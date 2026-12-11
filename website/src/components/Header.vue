<script setup lang="ts">
import { ref } from 'vue'
import { RouterLink, useRouter } from 'vue-router'
import { Menu, X } from 'lucide-vue-next'
import logo from '../assets/logo.jpg'

const router = useRouter()
const open = ref(false)

const sectionLinks = [
  { id: 'platform', label: 'Platform' },
  { id: 'ecosystem', label: 'Ecosystem' },
  { id: 'benchmark', label: 'Benchmark' },
  { id: 'demo', label: 'Demo' },
  { id: 'resources', label: 'Resources' },
]

function goToSection(id: string) {
  open.value = false
  const navigate = router.currentRoute.value.path === '/' ? Promise.resolve() : router.push('/')
  navigate.then(() => {
    requestAnimationFrame(() => {
      document.getElementById(id)?.scrollIntoView({ behavior: 'smooth', block: 'start' })
    })
  })
}
</script>

<template>
  <header class="fixed inset-x-0 top-0 z-50 border-b border-lime-200/70 bg-white/80 backdrop-blur-xl">
    <div class="mx-auto flex h-20 max-w-[1280px] items-center justify-between gap-5 px-6">
      <RouterLink to="/" class="flex items-center gap-3" aria-label="MobiWire home" @click="open = false">
        <img :src="logo" alt="MobiWire" class="h-11 w-auto object-contain transition-transform duration-300 hover:scale-105" />
        <span class="hidden border-l border-lime-200 pl-4 text-[11px] font-bold uppercase tracking-[0.18em] text-brand-deep sm:block">
          Genio AI Portal
        </span>
      </RouterLink>

      <nav class="hidden items-center gap-1 md:flex" aria-label="Main navigation">
        <button
          v-for="link in sectionLinks"
          :key="link.id"
          type="button"
          class="rounded-full px-4 py-2 text-sm font-medium text-[#546452] transition-colors hover:bg-[#f0f8e6] hover:text-brand-deep"
          @click="goToSection(link.id)"
        >
          {{ link.label }}
        </button>
        <RouterLink
          to="/benchmark/pr2"
          class="rounded-full px-4 py-2 text-sm font-medium text-[#546452] transition-colors hover:bg-[#f0f8e6] hover:text-brand-deep"
          active-class="bg-[#f0f8e6] text-brand-deep"
        >
          GenAI Result
        </RouterLink>
      </nav>

      <button
        type="button"
        class="hidden rounded-full bg-brand-deep px-5 py-2 text-[13px] font-semibold text-white shadow-glow transition-all duration-300 hover:-translate-y-0.5 hover:bg-[#1f5d22] md:inline-flex"
        @click="goToSection('resources')"
      >
        Get Started
      </button>

      <button
        type="button"
        class="inline-flex h-10 w-10 items-center justify-center rounded-full border border-lime-200 bg-white text-brand-deep transition-colors hover:bg-[#f0f8e6] md:hidden"
        :aria-expanded="open"
        aria-label="Toggle navigation"
        @click="open = !open"
      >
        <X v-if="open" :size="20" />
        <Menu v-else :size="20" />
      </button>
    </div>

    <nav v-if="open" class="flex flex-col border-t border-lime-100 bg-white/95 px-6 pb-5 pt-3 md:hidden" aria-label="Mobile navigation">
      <button
        v-for="link in sectionLinks"
        :key="link.id"
        type="button"
        class="rounded-xl px-4 py-3 text-left text-sm font-medium text-[#46563f] transition-colors hover:bg-[#f0f8e6]"
        @click="goToSection(link.id)"
      >
        {{ link.label }}
      </button>
      <RouterLink
        to="/benchmark/pr2"
        class="rounded-xl px-4 py-3 text-sm font-medium text-[#46563f] transition-colors hover:bg-[#f0f8e6]"
        active-class="bg-[#f0f8e6] text-brand-deep"
        @click="open = false"
      >
        GenAI Result
      </RouterLink>
    </nav>
  </header>
</template>
