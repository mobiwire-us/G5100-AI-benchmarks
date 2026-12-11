export interface Platform {
  id: number
  name: string
  soc: string
  cpu: string
  gpu: string
  npu_tops: number
  memory: string
  interfaces: string
  description: string
  highlight: string
  tier: string
  process_node: string
  ai_detail: string
  camera: string
  display: string
  longevity: string
  applications: string
  source_url: string
}

export interface AIModel {
  id: number
  name: string
  task: string
  framework: string
  input_size: string
  precision: string
}

export interface Benchmark {
  id: number
  platform_id: number
  platform_name: string
  model_id: number
  model_name: string
  task: string
  fps: number
  latency_ms: number
  power_w: number
  memory_mb: number
  sample: boolean
  tested_at: string
}

export interface BenchmarkResponse {
  platforms: string[]
  tasks: string[]
  models: string[]
  sample: boolean
  total: number
  items: Benchmark[]
}

export interface Demo {
  id: number
  title: string
  task: string
  description: string
  platform_name: string
  model_name: string
  metric: string
  palette: string
}

export interface Resource {
  id: number
  title: string
  category: string
  version: string
  description: string
  file_size: string
  updated_at: string
  url: string
}
